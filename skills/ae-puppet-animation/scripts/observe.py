"""Prepare bounded AE frame/property capture for agent analysis.
prepare writes files only. Dispatch the returned v2 job separately.
verify requires Pillow, checks actual PNGs and writes CSV + hashes. No viewer.
"""
import argparse
import csv
import hashlib
import json
import math
import time
from pathlib import Path
from prepare_job import ascii_js, prepare


def validate(config):
    if type(config.get('comp_id')) is not int or config['comp_id'] <= 0:
        raise ValueError('comp_id must be a positive integer')
    frames=config.get('frames',[])
    if not frames or len(frames)>600 or any(type(f) is not int or f<0 for f in frames) or frames!=sorted(set(frames)):
        raise ValueError('frames must be 1..600 unique ascending nonnegative integers')
    if type(config.get('downsample',2)) is not int or not 1<=config.get('downsample',2)<=16:
        raise ValueError('downsample must be an integer 1..16')
    tracks=config.get('tracks',[])
    if not tracks or len(tracks)>128: raise ValueError('Specify 1..128 numeric tracks')
    ids=set()
    for t in tracks:
        if not isinstance(t.get('id'),str) or not t['id'] or t['id'] in ids: raise ValueError('Track IDs must be unique strings')
        ids.add(t['id'])
        if type(t.get('layer_id')) is not int or t['layer_id']<=0: raise ValueError('Use layer IDs, not indexes')
        if any(type(x) is not int or x<=0 for x in t.get('route',[])): raise ValueError('Route contains invalid precomp layer IDs')
        if not t.get('path') or len(t['path'])>30: raise ValueError('Specify a bounded property path')
        for token in t['path']:
            if isinstance(token,str) and token: continue
            if type(token) is int and token>0: continue
            if isinstance(token,dict) and type(token.get('index')) is int and token['index']>0 and isinstance(token.get('match_name'),str): continue
            raise ValueError('Property tokens must be names, indexes, or {index,match_name}')
        t.setdefault('label',t['id'])
    config.setdefault('downsample',2)
    return config


def prepare_capture(config_path,project,output,jobs_root):
    cfg=validate(json.loads(Path(config_path).read_text(encoding='utf-8-sig')))
    out=Path(output).absolute()
    if out.exists(): raise ValueError('Use a new output folder; captures are never overwritten')
    out.mkdir(parents=True);(out/'frames').mkdir();cfg['output']=str(out)
    (out/'config.json').write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding='utf-8')
    template=Path(__file__).with_name('observation.jsx').read_text(encoding='utf-8')
    payload=out/'capture.jsx';payload.write_text(ascii_js(template.replace('@@CONFIG@@',json.dumps(cfg,ensure_ascii=True))),encoding='ascii')
    return prepare(str(payload),project,jobs_root)


def verify(folder,allow_partial=False,wait_seconds=0):
    from PIL import Image
    root=Path(folder).resolve();data=json.loads((root/'observation.json').read_text(encoding='utf-8-sig'))
    if data.get('status') not in ('complete','capture_requested') and not allow_partial: raise ValueError('Capture incomplete; inspect errors or explicitly use --allow-partial')
    cfg=validate(data['config']);rows=data['samples'];tracks=data['tracks']
    if not rows: raise ValueError('No captured samples')
    complete_frames = [r['frame'] for r in rows]==cfg['frames']
    if not allow_partial and not complete_frames: raise ValueError('Frame set differs from request')
    if any(r['frame'] not in cfg['frames'] for r in rows): raise ValueError('Unrequested frame')
    if [t['id'] for t in tracks]!=[t['id'] for t in cfg['tracks']]: raise ValueError('Track set differs from request')
    hashes={};dimensions=set();flat=[];seen=set();sample_errors=False
    def numeric(v):
        scalar=lambda x: type(x) in (int,float) and math.isfinite(x)
        return scalar(v) or (isinstance(v,list) and len(v)>0 and all(scalar(x) for x in v))
    deadline=time.monotonic()+wait_seconds
    for row in rows:
        f=row['frame']
        if f in seen: raise ValueError('Duplicate frame')
        seen.add(f)
        if not math.isclose(row['time_seconds'],f*data['comp']['frame_duration'],abs_tol=1e-8): raise ValueError('Frame/time mismatch')
        p=(root/row['image']).resolve();p.relative_to(root)
        if p.suffix.lower()!='.png': raise ValueError('Expected PNG')
        while True:
            try:
                with Image.open(p) as im: im.verify()
                with Image.open(p) as im: im.load();dimensions.add(im.size)
                break
            except OSError:
                if time.monotonic()>=deadline: raise
                time.sleep(.25)
        hashes[row['image']]=hashlib.sha256(p.read_bytes()).hexdigest()
        if set(row['tracks'])!={t['id'] for t in tracks}: raise ValueError('Sample track set mismatch')
        for t in tracks:
            v=row['tracks'][t['id']]
            if 'error' in v:
                sample_errors=True
                if not allow_partial: raise ValueError(v['error'])
            elif not numeric(v.get('value')): raise ValueError('Invalid numeric sample')
            flat.append([f,row['time_seconds'],t['id'],v.get('source_time_seconds'),json.dumps(v.get('value')),v.get('enabled_in_time_range'),v.get('error','')])
    if len(dimensions)!=1: raise ValueError('Inconsistent frame sizes')
    expected=(math.ceil(data['comp']['width']/cfg['downsample']),math.ceil(data['comp']['height']/cfg['downsample']))
    if next(iter(dimensions))!=expected: raise ValueError('Rendered size differs from requested resolution')
    partial = not complete_frames or sample_errors or bool(data.get('errors')) or data.get('status') not in ('complete','capture_requested')
    if partial and not allow_partial: raise ValueError('Capture contains errors')
    with (root/'samples.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['frame','comp_seconds','track','source_seconds','value','enabled_in_time_range','error']);w.writerows(flat)
    proof={'schema_version':1,'job_id':data['job_id'],'frames':len(rows),'tracks':len(tracks),'dimensions':list(next(iter(dimensions))),
        'requested_frames':len(cfg['frames']),'status':'partial' if partial else 'files_verified',
        'png_decode':'passed','frame_time_track_alignment':'partial' if partial else 'passed','observation_sha256':hashlib.sha256((root/'observation.json').read_bytes()).hexdigest(),
        'images':hashes,'visual_acceptance':False}
    (root/'verification.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
    return proof


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='cmd',required=True)
    a=s.add_parser('prepare');a.add_argument('--config',required=True);a.add_argument('--project',required=True);a.add_argument('--output',required=True);a.add_argument('--jobs-root',required=True)
    b=s.add_parser('verify');b.add_argument('folder');b.add_argument('--allow-partial',action='store_true');b.add_argument('--wait-seconds',type=int,choices=range(0,61),default=0)
    args=p.parse_args()
    try:
        if args.cmd=='prepare': print(json.dumps({'manifest':str(prepare_capture(args.config,args.project,args.output,args.jobs_root))}))
        else:
            result=verify(args.folder,args.allow_partial,args.wait_seconds);result.pop('images');print(json.dumps(result,ensure_ascii=False))
    except (ValueError,OSError,KeyError) as e: p.exit(2,str(e)+'\n')
