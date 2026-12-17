"""Private, offline whisper.cpp adapter. Timestamps are relative to supplied WAV."""
from __future__ import annotations
import argparse
import json
import math
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import wave

def require_ascii(path, name):
    if not str(path).isascii():
        raise ValueError(f"Whisper {name} path must contain only ASCII characters: {path}.")


def whisper_workspace(target, wav_path, scratch_root):
    if str(target).isascii() and str(wav_path).isascii():
        return tempfile.TemporaryDirectory(prefix='whisper-', dir=target)
    if scratch_root is None:
        require_ascii(wav_path, "wav")
        require_ascii(target, "output")
    for candidate in (scratch_root, None):
        try:
            directory = Path(candidate or tempfile.gettempdir()).resolve(strict=True)
            if str(directory).isascii() and directory.is_dir():
                return tempfile.TemporaryDirectory(prefix='whisper-', dir=directory)
        except (OSError, RuntimeError):
            continue
    raise RuntimeError("No writable ASCII workspace for Whisper. Use an ASCII output directory or repair the Skill's writable runtime directory.")


def transcribe(wav_path, executable, model_path, *, output_dir=None, language='auto', threads=4, timeout=120, vad_model=None, beam_size=5, scratch_root=None):
    wav_path, executable, model_path = [Path(p).resolve() for p in (wav_path, executable, model_path)]
    require_ascii(executable, "executable")
    require_ascii(model_path, "model")
    if scratch_root is None:
        require_ascii(wav_path, "wav")
    wav_path, executable, model_path = [p.resolve(strict=True) for p in (wav_path, executable, model_path)]
    with wave.open(str(wav_path), 'rb') as wav:
        if (wav.getnchannels(), wav.getsampwidth(), wav.getframerate()) != (1, 2, 16000):
            raise ValueError('speech input must be mono 16 kHz PCM16 WAV')
        duration = wav.getnframes()/wav.getframerate()
    if not duration or duration > 300:
        raise ValueError('speech input must contain 0 < duration <= 300 seconds')
    if not 1 <= int(threads) <= 64:
        raise ValueError('threads must be between 1 and 64')
    if not 1 <= int(beam_size) <= 10:
        raise ValueError('beam_size must be between 1 and 10')
    target = Path(output_dir).resolve() if output_dir else wav_path.parent/'speech'
    target.mkdir(parents=True, exist_ok=True)
    # A fresh prefix avoids treating an older transcript as a successful new run.
    with whisper_workspace(target, wav_path, scratch_root) as temp_dir:
        workspace = Path(temp_dir).resolve()
        require_ascii(workspace, "output")
        whisper_input = wav_path
        if not str(wav_path).isascii():
            whisper_input = workspace / 'input.wav'
            shutil.copyfile(wav_path, whisper_input)
        require_ascii(whisper_input, "wav")
        prefix = workspace / 'transcript'
        args = [str(executable), '-m', str(model_path), '-f', str(whisper_input),
                '-l', language, '-t', str(threads), '-ng', '-ojf', '-of', str(prefix),
                '-nf', '-bo', '1', '-bs', str(beam_size)]
        if vad_model:
            args += ['--vad', '-vm', str(Path(vad_model).resolve(strict=True))]
        started = time.perf_counter()
        result = subprocess.run(args, capture_output=True, timeout=timeout,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
        elapsed = time.perf_counter()-started
        log = result.stderr.decode('utf-8', errors='replace')
        (target/'whisper.stderr.log').write_text(log, encoding='utf-8')
        raw_path = prefix.with_suffix('.json')
        if result.returncode or not raw_path.is_file():
            raise RuntimeError(f'whisper.cpp failed ({result.returncode}): {log[-2000:]}')
        raw = json.loads(raw_path.read_text(encoding='utf-8-sig'))
    raw_out = target/'transcript.raw.json'
    raw_out.write_text(json.dumps(raw, ensure_ascii=False, indent=2), encoding='utf-8')
    # The pinned CLI reports VAD intervals in ORIGINAL WAV time. Keep them as
    # evidence; they refine silence-spanning ASR boundaries, not word alignment.
    activity = [{'start':float(a), 'end':float(b)} for a,b in re.findall(
        r'VAD segment \d+: start = ([\d.]+), end = ([\d.]+)',log)] if vad_model else []
    segments = []
    for entry in raw.get('transcription', []):
        start = entry['offsets']['from']/1000
        end = entry['offsets']['to']/1000
        if not all(math.isfinite(v) for v in (start,end)) or start < 0 or end < start:
            raise ValueError(f'invalid ASR timestamps: {start}, {end}, duration={duration}')
        text = entry.get('text','').strip()
        if not text:
            continue
        tokens = [x for x in entry.get('tokens',[]) if isinstance(x.get('p'), (float,int)) and not x.get('text','').startswith('[_')]
        token_probs = [x['p'] for x in tokens]
        uncertain = [{'text':x['text'], 'model_probability':x['p']} for x in tokens if x['p'] < 0.5]
        flags = ['timestamp_clipped_to_input'] if end > duration or start > duration else []
        support = [{'start':max(start,a['start']), 'end':min(end,a['end'],duration)} for a in activity
                   if min(end,a['end'],duration)-max(start,a['start']) > 0.05]
        refined_start,refined_end = min(start,duration),min(end,duration)
        if support:
            refined_start,refined_end = support[0]['start'],support[-1]['end']
            if abs(refined_start-start)>0.02 or abs(refined_end-end)>0.02:
                flags.append('asr_boundary_refined_with_vad')
        elif vad_model:
            flags.append('vad_interval_unavailable_for_segment')
        if uncertain:
            flags.append('contains_low_probability_tokens')
        segments.append({'start':refined_start, 'end':refined_end, 'text':text, 'text_raw':text,
                         'asr_raw_start':start, 'asr_raw_end':end,
                         'speech_activity_support':support, 'uncertain_tokens':uncertain,
                         'speaker_id':None, 'review_status':'unreviewed',
                         'metrics': {'mean_token_probability': sum(token_probs)/len(token_probs) if token_probs else None},
                         'flags':flags})
    payload = {'status':'ok' if segments else 'no_transcript', 'engine':'whisper.cpp',
               'engine_revision':'b5454 (v1.9.5)', 'model':model_path.name,
               'language':raw.get('result',{}).get('language',language) if segments else None,
               'time_basis':'input_wav_zero', 'duration_seconds':duration,
               'elapsed_seconds':round(elapsed,4), 'segments':segments, 'speech_activity_intervals':activity,
               'raw_result':str(raw_out), 'log':str(target/'whisper.stderr.log'),
               'notes':['ASR text is unreviewed. Token probabilities are not transcript correctness probabilities.',
                        'Empty transcription alone does not prove the absence of speech.',
                        'Segment timestamps are ASR estimates refined by VAD activity bounds when available; they are not exact word alignment.',
                        'Low token probability (<0.5) is only a heuristic review flag, not a calibrated error detector.']}
    (target/'transcript.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
    return payload

if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('wav')
    parser.add_argument('--executable',required=True)
    parser.add_argument('--model',required=True)
    parser.add_argument('--out',required=True)
    parser.add_argument('--language',default='auto')
    parser.add_argument('--threads',type=int,default=4)
    parser.add_argument('--vad-model')
    parser.add_argument('--beam-size',type=int,default=5)
    opts=parser.parse_args()
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        print(json.dumps(transcribe(opts.wav,opts.executable,opts.model,output_dir=opts.out,
                        language=opts.language,threads=opts.threads,vad_model=opts.vad_model,beam_size=opts.beam_size),ensure_ascii=False))
    except Exception as exc:
        print(json.dumps({'status': 'error', 'error': str(exc)}, ensure_ascii=False))
        raise SystemExit(1)
