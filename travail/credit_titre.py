"""Ajoute la ligne de crédit sur l'écran « Attention » (title00_03.g4tx) et réinjecte l'image.

Usage : python -X utf8 travail/credit_titre.py <dossier_de_travail>
Entrée : <dossier>/title00_03.g4tx (copie de la texture de l'équipe) et <dossier>/title00_03_credit.png
Sortie : <dossier>/out/title00_03.g4tx et <dossier>/verif.png (réextraction de contrôle)
"""
import os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import k2run

W = sys.argv[1].replace('\\', '/')
os.makedirs(W + '/out', exist_ok=True)
shutil.copy(W + '/title00_03.g4tx', W + '/out/title00_03.g4tx')
k2run.main([f'open "{W}/out/title00_03.g4tx"', 'open title00_03.nxtch',
            f'inject 0 "{W}/title00_03_credit.png"', 'back', 'back-to-main', 'list-open', 'save 0', 'exit'], wait=10)
log1 = open(os.path.join(os.environ['TEMP'], 'k2run_log.txt'), encoding='utf-8').read()
k2run.main([f'open "{W}/out/title00_03.g4tx"', 'open title00_03.nxtch',
            f'extract 0 "{W}/verif.png"', 'back', 'back-to-main', 'exit'])
print(log1[:4000])
print('tailles :', os.path.getsize(W + '/title00_03.g4tx'), os.path.getsize(W + '/out/title00_03.g4tx'),
      'verif :', os.path.exists(W + '/verif.png'))
