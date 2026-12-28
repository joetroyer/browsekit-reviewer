"""Run one new public question using the frozen research reader on the configured host."""
import argparse
import json
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('checkout', type=Path)
    ap.add_argument('start')
    ap.add_argument('question')
    ap.add_argument('--image',type=Path,help='Write visible screenshot evidence here if returned')
    args = ap.parse_args()
    import os
    os.chdir(args.checkout.resolve())
    sys.path.insert(0, str(Path.cwd()))
    from real20.stride_preview import validate
    from real20 import delta_visible_release as frozen
    start, question = validate(dict(start=args.start, objective=args.question))
    live = frozen.live
    conf = frozen.get(frozen.ROOT/'dependency-audit.json')
    if conf['local_imports'] != frozen.fingerprint():
        raise RuntimeError('Frozen reader fingerprint mismatch')
    with tempfile.TemporaryDirectory() as tmp, patch.object(live,'OUT',Path(tmp)), live.tidal_candidate.trial(live.SETTINGS), patch.object(live.Stop,'__init__',live.snapshot), live.process() as browser:
        r=frozen.attempt(browser,start,question,live.SETTINGS)
    if args.image and r.get('pixels'):
        import base64
        with args.image.open('xb') as f:f.write(base64.b64decode(r['pixels'],validate=True))
    print(json.dumps({k:r[k] for k in ('status','source','answer','quote','context','method','reason','error','visited','seconds') if k in r},indent=2))
    return 0 if r['status']=='claim' else 1
if __name__=='__main__':raise SystemExit(main())
