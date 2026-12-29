"""Un passage : annonce les nouvelles vidéos et accueille les nouveaux membres.
Rien n'est stocké : le programme relit les salons pour savoir ce qui est déjà fait."""
import datetime as dt, sys
import accueil, compteurs, videos

MOI = '1587443662902792332'
DEBUT = dt.datetime(2026, 12, 29, 12, 0, 1, tzinfo=dt.timezone.utc)   # rien d'antérieur n'est annoncé
DEBUT_ID = (int(DEBUT.timestamp() * 1000) - 1420070400000) << 22
ESSAI = '--essai' in sys.argv

def a_annoncer(flux, messages):
    faits = ' '.join(m['content'] for m in messages if m['author']['id'] == MOI)
    return [v for v in flux if dt.datetime.fromisoformat(v['date']) > DEBUT and v['id'] not in faits]

def a_accueillir(messages):
    sortie = []
    for m in sorted(messages, key=lambda m: int(m['id'])):
        if m['type'] != 7 or m['author'].get('bot') or int(m['id']) < DEBUT_ID: continue
        deja = any(x['author']['id'] == MOI and int(x['id']) > int(m['id']) and any(u['id'] == m['author']['id'] for u in x['mentions']) for x in messages)
        if not deja and m['author']['id'] not in [u['id'] for u in sortie]: sortie.append(m['author'])
    return sortie

def main():
    ko = 0
    try:
        ms = accueil.api('GET', f'/channels/{videos.SALON}/messages?limit=100')
        recents = ' '.join(m['content'] for m in ms[:10])
        l = a_annoncer(videos.lire_flux(), ms); print('Vidéos à annoncer :', len(l))
        for v in l:
            if not ESSAI: recents += videos.envoyer(v, True, recents)['content']
    except Exception as e: ko = 1; print('Vidéos : erreur', type(e).__name__, getattr(e, 'code', ''))
    try:
        l = a_accueillir(accueil.api('GET', f'/channels/{accueil.SALON}/messages?limit=100')); print('Membres à accueillir :', len(l))
        for u in l:
            if not ESSAI: accueil.accueillir(u)
    except Exception as e: ko = 1; print('Accueil : erreur', type(e).__name__, getattr(e, 'code', ''))
    try: print('Compteurs à changer :', compteurs.mettre_a_jour(ESSAI))
    except Exception as e: ko = 1; print('Compteurs : erreur', type(e).__name__, getattr(e, 'code', ''))
    return ko

if __name__ == '__main__': sys.exit(main())
