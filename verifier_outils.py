"""Contrôles sur copies : lecture, reconstruction et allongement des textes."""
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'outils/YW4Translation'))
from L5BTFile import L5BTFile

work = ROOT / 'travail/tests-outils'
input_root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else work / 'gamedata_jp'
run_name = input_root.name
dest = work / ('reconstruits-' + run_name)
dest.mkdir(exist_ok=True)
results = []
for source in sorted(input_root.rglob('*.cfg.bin')):
    before = hashlib.sha256(source.read_bytes()).hexdigest()
    entry = {'file': str(source.relative_to(input_root))}
    try:
        original = L5BTFile(str(source))
        original.load()
        assert not original.corrupted
        expected = json.loads(original.toJSON())
        target = dest / source.relative_to(input_root)
        target.parent.mkdir(parents=True, exist_ok=True)
        rebuilt = L5BTFile(str(target))
        rebuilt.fromJSON(json.dumps(expected))
        rebuilt.save()
        reread = L5BTFile(str(target))
        reread.load()
        assert not reread.corrupted
        assert json.loads(reread.toJSON()) == expected
        entry['roundtrip'] = 'ok'
        if expected['strings']:
            expected['strings'][0] += ' — Essai français : éèêàçœ. ' * 20
            rebuilt.fromJSON(json.dumps(expected))
            rebuilt.save()
            reread.load()
            assert not reread.corrupted
            assert json.loads(reread.toJSON()) == expected
            entry['longer_french_text'] = 'ok'
    except Exception as error:
        entry['error'] = f'{type(error).__name__}: {error}'
    assert hashlib.sha256(source.read_bytes()).hexdigest() == before
    results.append(entry)
report = {'tested': len(results), 'passed': sum('error' not in x for x in results),
          'failed': sum('error' in x for x in results), 'files': results}
(work / ('verification-' + run_name + '.json')).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({k: v for k, v in report.items() if k != 'files'}, indent=2))
for entry in results:
    if 'error' in entry:
        print(entry)
assert results and report['failed'] == 0
