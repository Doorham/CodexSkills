"""Prepare a local, session-only AE queue bridge. Run bootstrap.jsx once in AE.
No installation, Startup scripts, app launch, preferences or project edits.
"""
import argparse
import json
from pathlib import Path
from prepare_job import ascii_js


def prepare(root):
    root = Path(root)
    if not root.is_absolute(): raise ValueError('jobs-root must be an absolute ASCII path')
    root = root.resolve()
    str(root).encode('ascii')
    root.mkdir(parents=True, exist_ok=True)
    bridge = root / 'bridge'
    bridge.mkdir(exist_ok=False)
    source = Path(__file__).with_name('queue-bridge.jsx').read_text(encoding='utf-8')
    (bridge / 'bootstrap.jsx').write_text(ascii_js(source.replace('@@ROOT@@', json.dumps(str(root)))), encoding='ascii')
    (bridge / 'bridge.json').write_text(json.dumps({'schema_version':1,'jobs_root':str(root),'bridge_dir':str(bridge)}), encoding='ascii')
    return bridge


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--jobs-root',required=True)
    print(prepare(p.parse_args().jobs_root))
