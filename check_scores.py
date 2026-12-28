"""Recount the released score export using only Python's standard library."""
import json
from pathlib import Path
records=json.loads(Path(__file__).with_name('reader14-scores.json').read_text())
assert len(records)==300
for n in (40,41,42):
    group=[r for r in records if r['set']==n]
    assert sorted(r['task'] for r in group)==list(range(1,101))
    passed=sum(r['status']=='claim' and r['key_grade'] in ('verified','image match') and r['evidence_grade']=='supported' for r in group)
    print(f'Set {n}: {passed}/100  '+('PASS' if passed>=91 else 'BELOW 91'))
