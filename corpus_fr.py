"""Corpus français : sources japonaises, patch existant et corrections manuelles.

Aucun moteur de traduction automatique n'est appelé par ce programme.
"""
from pathlib import Path
import contextlib
import hashlib
import io
import json
import re
import sys
import zipfile

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'outils/YW4Translation'))
from L5BTFile import L5BTFile

BASE = ROOT / 'travail/corpus/text_jp/data/common/text/ja'
PATCH = ROOT / 'sources/romfs/data/common/text/ja'
WORK = ROOT / 'travail/francais'
JP = re.compile(r'[ぁ-ゖァ-ヺ一-龯]')
TAG = re.compile(r'<[^>]+>|\[(?![^\]\n]*/)[^\]\n]+\]')

def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')

def read_cfg(path):
    capture = io.StringIO()
    with contextlib.redirect_stderr(capture):
        obj = L5BTFile(str(path))
        obj.load()
    if obj.corrupted:
        raise ValueError(capture.getvalue())
    return json.loads(obj.toJSON())

def text_key(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()[:24]

def use_ours(row, current):
    """Une ligne déjà traduite par l'autre équipe est gardée (elle a été écrite
    avec le contexte de la scène), sauf si la correction porte "remplacer_equipe": true."""
    return bool(JP.search(current)) or row.get('remplacer_equipe', False)

def index():
    WORK.mkdir(parents=True, exist_ok=True)
    corpus, issues = {}, []
    for f in sorted(BASE.rglob('*.cfg.bin')):
        rel = f.relative_to(BASE).as_posix()
        try:
            original = read_cfg(f)
        except Exception as error:
            issues.append({'file': rel, 'kind': 'source_rejected', 'error': str(error)})
            continue
        effective = list(original['strings'])
        origin = ['japanese_original'] * len(effective)
        patched = PATCH / rel
        if patched.exists():
            try:
                translated = read_cfg(patched)
                assert translated['entries'] == original['entries'], 'References differ'
                assert len(translated['strings']) == len(effective), 'String counts differ'
                effective = translated['strings']
                origin = ['existing_patch'] * len(effective)
            except Exception as error:
                issues.append({'file': rel, 'kind': 'patch_rejected', 'error': str(error)})
        corpus[rel] = {'source_sha256': hashlib.sha256(f.read_bytes()).hexdigest(),
                       'original': original, 'effective': effective, 'origin': origin}
    save(WORK / 'corpus.json', corpus)
    save(WORK / 'problemes_import.json', issues)
    print('Corpus:', len(corpus), 'fichiers ; problèmes:', len(issues), flush=True)
    refresh()

def refresh():
    corpus = json.loads((WORK / 'corpus.json').read_text(encoding='utf-8'))
    corrections = {}
    for f in sorted((ROOT / 'traduction_manuelle').glob('*.json')):
        for row in json.loads(f.read_text(encoding='utf-8')):
            key = text_key(row['source'])
            assert key not in corrections or corrections[key]['french'] == row['french'], f'Conflicting translation: {key}'
            corrections[key] = row
    pending, applied = {}, 0
    for rel, entry in corpus.items():
        for i, source in enumerate(entry['original']['strings']):
            key = text_key(source)
            text = entry['effective'][i]
            if key in corrections and use_ours(corrections[key], text):
                row = corrections[key]
                assert row['source'] == source
                assert sorted(TAG.findall(source)) == sorted(TAG.findall(row['french'])), row
                text = row['french']
                applied += 1
            if JP.search(text):
                pending.setdefault(key, {'key': key, 'source': source, 'current': text, 'locations': []})['locations'].append([rel, i])
    save(WORK / 'a_traduire.json', list(pending.values()))
    report = {'source_files': len(corpus), 'strings_total': sum(len(e['effective']) for e in corpus.values()),
              'manual_translations_unique': len(corrections), 'manual_occurrences': applied,
              'japanese_remaining_unique': len(pending),
              'japanese_remaining_occurrences': sum(len(r['locations']) for r in pending.values()),
              'english_audit_complete': False, 'graphics_audit_complete': False,
              'tested_in_game': False, 'complete': False}
    save(WORK / 'avancement.json', report)
    print(json.dumps(report, ensure_ascii=False, indent=2), flush=True)

def build():
    corpus = json.loads((WORK / 'corpus.json').read_text(encoding='utf-8'))
    corrections = {}
    for f in sorted((ROOT / 'traduction_manuelle').glob('*.json')):
        for row in json.loads(f.read_text(encoding='utf-8')):
            key = text_key(row['source'])
            assert key not in corrections or corrections[key]['french'] == row['french']
            corrections[key] = row
    contents, report = {}, []
    for rel, entry in corpus.items():
        changes = {}
        for i, source in enumerate(entry['original']['strings']):
            row = corrections.get(text_key(source))
            if row and use_ours(row, entry['effective'][i]):
                assert row['source'] == source
                assert sorted(TAG.findall(source)) == sorted(TAG.findall(row['french']))
                assert not JP.search(row['french'])
                changes[i] = row['french']
        if not changes:
            continue
        assert hashlib.sha256((BASE / rel).read_bytes()).hexdigest() == entry['source_sha256']
        expected = dict(entry['original'])
        expected['strings'] = list(entry['effective'])
        for index, text in changes.items():
            expected['strings'][index] = text
        target = WORK / 'patch/romfs/data/common/text/ja' / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        output = L5BTFile(str(target))
        output.fromJSON(json.dumps(expected))
        output.save()
        assert read_cfg(target) == expected, rel
        contents['romfs/data/common/text/ja/' + rel] = target.read_bytes()
        report.append({'file': rel, 'manual_changes': len(changes),
                       'remaining_japanese': sum(bool(JP.search(t)) for t in expected['strings']),
                       'roundtrip_ok': True})
    archive = ROOT / 'livrables/YW4-FR-traduction-en-cours.zip'
    notice = ('TRADUCTION EN COURS — PAS UNE VERSION 100 % FRANÇAISE.\n'
              'Complément au patch FR existant. Fichiers du jeu original non inclus.\n'
              'Traductions nouvelles rédigées directement, sans modèle local.\n'
              'Contrôles structurels réussis ; pas encore testé en jeu.\n'
              'Voir travail/francais/avancement.json pour le périmètre restant.\n')
    contents['LIRE-MOI.txt'] = notice.encode('utf-8')
    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, data in contents.items():
            z.writestr(name, data)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert {name: z.read(name) for name in z.namelist()} == contents
    result = {'files': len(report), 'manual_occurrences': sum(r['manual_changes'] for r in report),
              'archive': str(archive), 'installed': False, 'tested_in_game': False,
              'complete': False, 'details': report}
    save(WORK / 'verification-construction.json', result)
    print(json.dumps({k:v for k,v in result.items() if k != 'details'}, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'index':
        index()
    elif len(sys.argv) > 1 and sys.argv[1] == 'build':
        refresh()
        build()
    else:
        refresh()
