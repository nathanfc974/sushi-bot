"""Met à jour les salons compteurs de la catégorie STATS."""
import json
from accueil import api

GUILDE, SALONS, ROLES = '1535618934752149544', '1587487932451786812', '1587487935249383516'

def nouveau_nom(nom, n):
    avant, _, apres = nom.partition(' : ')
    return f"{avant} : {n} {apres.split(' ', 1)[-1]}"

def mettre_a_jour(essai=False):
    ch = api('GET', f'/guilds/{GUILDE}/channels'); par_id = {c['id']: c for c in ch}; faits = 0
    for i, n in ((SALONS, sum(c['type'] != 4 for c in ch)), (ROLES, len(api('GET', f'/guilds/{GUILDE}/roles')) - 1)):
        if i in par_id and (nom := nouveau_nom(par_id[i]['name'], n)) != par_id[i]['name']:
            faits += 1
            if not essai: api('PATCH', f'/channels/{i}', json.dumps({'name': nom}).encode())
    return faits
