# Third-party components

The distribution contains base dependency archives plus the CPU speech engine and its two models. Only required base components are expanded; suitable existing environments are reused. No PyTorch or source-separation model is installed.

## Base dependencies

- CPython 3.14.9, Windows x64 embeddable distribution: [official archive directory](https://www.python.org/ftp/python/3.14.9/). Python Software Foundation license and included third-party notices remain inside the original ZIP and installed Python directory. The upstream Sigstore bundle is retained. The builder checks the archive digest against that bundle; this is not a claim of full Sigstore identity verification.
- Pillow 12.3.0, Windows x64 wheels for standard CPython 3.10–3.14: [official PyPI release](https://pypi.org/project/pillow/12.3.0/). MIT-CMU and bundled-library notices remain in the original wheels and extracted dist-info directories. Only the matching wheel is installed.
- FFmpeg 9.0.2, Gyan essentials Windows x64 build: [Gyan build source](https://www.gyan.dev/ffmpeg/builds/), linked from the [FFmpeg download page](https://ffmpeg.org/download.html). This is a Gyan build, not an FFmpeg-project-produced Windows binary. The original ZIP retains GPLv3 license, README, build and external-library information. Selected binaries and notices are copied for private fallback use. [FFmpeg source revision](https://github.com/FFmpeg/FFmpeg/commit/946fcce07b); see the upstream README for library versions and source references.

## Local speech resources

- whisper.cpp CPU runtime, v1.9.5 / upstream binary release b5454: [release](https://github.com/ggml-org/whisper.cpp/releases/tag/v1.9.5), [original x64 binary archive](https://github.com/ggml-org/whisper.cpp/releases/download/b5454/whisper-bin-x64.zip), [MIT license](https://github.com/ggml-org/whisper.cpp/blob/v1.9.5/LICENSE). The local CPU ZIP contains the selected whisper-cli, whisper/ggml libraries and upstream license; it is not an unchanged upstream archive. The manifest records the original and repackaged archive hashes.
- Whisper small-q5_1 model, converted to ggml: [fixed model revision](https://huggingface.co/ggerganov/whisper.cpp/tree/5359861c739e955e79d9a303bcbc70fb988958b1). The [model card](https://huggingface.co/ggerganov/whisper.cpp/blob/5359861c739e955e79d9a303bcbc70fb988958b1/README.md) declares MIT; the original Whisper project also provides its [MIT license](https://github.com/openai/whisper/blob/main/LICENSE). The selected file is ggml-small-q5_1.bin, not the full unquantized model.
- Silero VAD v6.2.0 in ggml format: [fixed converted-model revision](https://huggingface.co/ggml-org/whisper-vad/tree/9ffd54a1e1ee413ddf265af9913beaf518d1639b), [upstream Silero VAD MIT license](https://github.com/snakers4/silero-vad/blob/master/LICENSE). This model detects speech activity.

## Microsoft VC++ runtime acquisition

The speech installer reuses suitable Windows system libraries. If required libraries are absent and no verified private copy or cache is available, it downloads the pinned x64 VC++ Redistributable directly from Microsoft, verifies its SHA256 and Microsoft Authenticode signature, and extracts only the required application-local DLLs. It does not execute the system installer, change global PATH, or copy Windows UCRT system components.

The pinned file is VC_redist.x64.exe version 14.51.36247.0, 18,731,856 bytes (approximately 18.7 MB), SHA256 `843068991daaa1f73ad9f6239bce4d0f6a07a51f18c37ea2a867e9beca71295c`. Its exact Microsoft download URL and provenance are recorded in `dependencies/audio/vc-runtime-source.json` and the resolver. [Microsoft license terms](https://aka.ms/VCRedistLicense) and [official deployment guidance](https://learn.microsoft.com/en-us/cpp/windows/redistributing-visual-cpp-files) apply to that component.

This package does not separately redistribute the VC_redist installer or VC DLLs collected from the developer's machine. It distributes our acquisition code and Microsoft source metadata; the original CPython embeddable archive and its included components remain unchanged. A first installation missing the required VC++ libraries may therefore require network access. It must not be described as unconditionally offline.

## Integrity and installation

`dependencies/manifest.json` records base versions, URLs, byte counts and SHA256 digests. `dependencies/audio/manifest.json` records selected speech assets, fixed model sources and original/repackaged runtime hashes. Installer checks selected assets before use or expansion. Preserve upstream license and copyright notices alongside their components.

The speech engine and models run locally after installation.
