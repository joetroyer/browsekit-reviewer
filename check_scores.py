"""Recount the released score export using only Python's standard library."""
import json
from pathlib import Path
import sys
version=sys.argv[1] if len(sys.argv)>1 else '14'
if version not in ('14','15'):raise SystemExit('Choose reader 14 or 15')
records=json.loads(Path(__file__).with_name(f'reader{version}-scores.json').read_text())
assert len(records)==300
for n in sorted({r['set'] for r in records}):
    group=[r for r in records if r['set']==n]
    assert sorted(r['task'] for r in group)==list(range(1,101))
    passed=sum(r['status']=='claim' and r['key_grade'] in ('verified','image match') and r['evidence_grade']=='supported' for r in group)
    print(f'Set {n}: {passed}/100  '+('PASS' if passed>=91 else 'BELOW 91'))
