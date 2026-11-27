"""Traduit en français le menu de sauvegarde (« Diary ») du portage natif YW4 Recomp.

Ce menu n'est pas un texte du jeu : il est écrit dans le code C du portage (savefs.c, gamemenu.c).
Ce script remplace les phrases anglaises dans ce code, puis il faut recompiler le portage
(le lanceur YW4 Recomp le fait, ou : travail/recompiler_portage.ps1).
Une mise à jour du portage remet le code d'origine : relancer alors ce script.

Usage : python -X utf8 travail/traduire_diary.py [dossier_src_du_portage]
"""
import os, shutil, sys

SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.expandvars(r'%LOCALAPPDATA%\YW4 Recomp\builder\src\runtime\src')
SAUVE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'diary_original')

# (ancien, nouveau, nombre d'occurrences attendu)
SAVEFS = [
    ('#define DELETE_LABEL "Press again to delete"', '#define DELETE_LABEL "Rappuyez pour effacer"', 1),
    # les anciens libellés anglais restent reconnus (sauvegardes déjà écrites avec eux)
    ('if (!strcmp((const char *)name_field, "Empty Diary") ||',
     'if (!strcmp((const char *)name_field, "Empty Diary") || !strcmp((const char *)name_field, "Journal vide") ||\n'
     '        !strcmp((const char *)name_field, "Press again to delete") ||', 1),
    ('!valid ? "Empty Diary" : NULL', '!valid ? "Journal vide" : NULL', 1),
    ('DIARY_OF " Empty Diary"', 'DIARY_OF " Journal vide"', 1),
    ('clean[0] ? clean : "Diary"', 'clean[0] ? clean : "Journal"', 2),
    ('name[0] ? name : "Diary")', 'name[0] ? name : "Journal")', 1),
    ('"Overwrite Diary %d" DIARY_OF "?"', '"Remplacer le journal %d" DIARY_OF " ?"', 2),
    ('"%s\'s diary is only replaced when you save your new game over it in the Diary."',
     '"Le journal de %s ne sera remplacé que si vous sauvegardez votre nouvelle partie dessus."', 2),
    ('"No, choose another slot", "Yes, overwrite it"', '"Non, en choisir un autre", "Oui, le remplacer"', 2),
    ('"New Game: choose a slot for your new game"', '"Nouvelle partie : choisissez un emplacement"', 2),
    ('? "Back to the title" : NULL', '? "Retour à l\'écran titre" : NULL', 2),
]

GAMEMENU = [
    ('rows[i].name[0] ? rows[i].name : "Empty Diary"', 'rows[i].name[0] ? rows[i].name : "Journal vide"', 1),
    ('"No save found yet."', '"Aucune sauvegarde pour l\'instant."', 1),
    ('"Last saved %lld s ago."', '"Dernière sauvegarde il y a %lld s."', 1),
    ('"Last saved %lld min %lld s ago."', '"Dernière sauvegarde il y a %lld min %lld s."', 1),
    ('"Last saved %lld h %lld min ago."', '"Dernière sauvegarde il y a %lld h %lld min."', 1),
    ('40 * 1.2f, "Diary", DY_HEAD', '40 * 1.2f, "Journal", DY_HEAD', 1),
    ('"Recorder", 0xE8CBEA', '"Auteur", 0xE8CBEA', 1),
    ('r->name[0] ? r->name : "Empty Diary", DY_TITLE', 'r->name[0] ? r->name : "Journal vide", DY_TITLE', 1),
    ('"%d of %d", sel + 1', '"%d sur %d", sel + 1', 1),
    ('{"Diary Date",', '{"Date",', 1),
    ('{"Slot", slot,', '{"Emplacement", slot,', 1),
    ('{"Playtime",', '{"Temps de jeu",', 1),
    ('{"Status", r->name[0] ? "Saved" : "Empty",', '{"État", r->name[0] ? "Sauvegardé" : "Vide",', 1),
    ('"Your new game takes this slot. This diary is only replaced when you save over it in the Diary."',
     '"Votre nouvelle partie prend cet emplacement. Ce journal ne sera remplacé que si vous sauvegardez dessus."', 1),
    ('"Your new game starts in this empty slot. You can save it to another slot any time in "\n'
     '                            "the game, in the Diary."',
     '"Votre nouvelle partie commence dans cet emplacement vide. Vous pourrez la sauvegarder ailleurs "\n'
     '                            "à tout moment dans le jeu, via le journal."', 1),
    ('"No new game: back to the title screen. Your diaries stay as they are."',
     '"Pas de nouvelle partie : retour à l\'écran titre. Vos journaux restent intacts."', 1),
    ('hint_w(choose, "Choose") - 36 - hint_w(ok, "Select") -', 'hint_w(choose, "Choisir") - 36 - hint_w(ok, "Valider") -', 1),
    ('(show_back ? 36 + hint_w(back, "Back") : 0)', '(show_back ? 36 + hint_w(back, "Retour") : 0)', 1),
    ('hint(c, hx, hy, choose, "Choose") + 36;', 'hint(c, hx, hy, choose, "Choisir") + 36;', 1),
    ('hint(c, hx, hy, ok, "Select") + 36;', 'hint(c, hx, hy, ok, "Valider") + 36;', 1),
    ('if (show_back) hint(c, hx, hy, back, "Back");', 'if (show_back) hint(c, hx, hy, back, "Retour");', 1),
]


def patch(name, rules):
    path = os.path.join(SRC, name)
    txt = open(path, encoding='utf-8', newline='').read()
    if 'Journal vide' in txt:
        print(f'{name} : déjà traduit')
        return 0
    os.makedirs(SAUVE, exist_ok=True)
    if not os.path.exists(os.path.join(SAUVE, name)):
        shutil.copy2(path, os.path.join(SAUVE, name))
    nl = '\r\n' if '\r\n' in txt else '\n'
    bad = 0
    for old, new, n in rules:
        old, new = old.replace('\n', nl), new.replace('\n', nl)
        c = txt.count(old)
        if c != n:
            print(f'  {name} : trouvé {c} fois au lieu de {n} : {old[:60]!r}')
            bad += 1
            continue
        txt = txt.replace(old, new)
    if bad:
        print(f'{name} : rien écrit ({bad} erreurs, la version du portage a peut-être changé)')
        return bad
    open(path, 'w', encoding='utf-8', newline='').write(txt)
    print(f'{name} : {len(rules)} remplacements')
    return 0


if __name__ == '__main__':
    err = patch('savefs.c', SAVEFS) + patch('gamemenu.c', GAMEMENU)
    sys.exit(1 if err else 0)
