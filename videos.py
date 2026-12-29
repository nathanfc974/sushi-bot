#!/usr/bin/env python3
"""Annonce dans Discord chaque nouvelle vidéo de ~ JustSushiWorld ~ (flux public YouTube)."""
import datetime as dt, json, os, random, re, sys, time, urllib.error, urllib.request
import xml.etree.ElementTree as X
from accueil import api

FLUX = 'https://www.youtube.com/feeds/videos.xml?channel_id=UCZUpndGrIiNrwEWU9b_8yUA'
SALON = '1587478440980779113'
N = {'a': 'http://www.w3.org/2005/Atom', 'y': 'http://www.youtube.com/xml/schemas/2015'}
PHRASES = [
    'Va vite la voir et laisse un petit like 💖', 'Installe-toi bien et régale-toi 🍣', 'Dis-nous en commentaire ce que tu en penses 💬',
    'À regarder sans modération ✨', 'La famille, on compte sur vous pour le like 🫶', "Prends tes baguettes, c'est servi 🥢",
    'On parie que tu vas la regarder deux fois ? 👀', "Partage-la à un ami qui a besoin de rire 😂", 'Une nouvelle pépite vient de décoller 🚀',
    'Direction les étoiles avec cette vidéo 🪐', 'Qui sera le premier à commenter ? 🏆', 'Petite pause, grande vidéo 🍿',
    'Ton moment préféré ? Viens en parler dans le tchat 💭', "Un like, un commentaire, et la famille est contente 💕", 'Toute fraîche, comme un bon sushi 🍥',
    'Sors ton télescope, il ne faut pas la rater 🔭', "Ça va te mettre de bonne humeur, c'est promis 🌸", 'Fonce la voir avant tout le monde ⚡',
    'Encore une à ajouter à ta collection 💎', "Pas encore abonné ? C'est le moment 🔔"]

def lire_flux():
    r = urllib.request.Request(FLUX, headers={'User-Agent': 'Mozilla/5.0'})
    v = []
    for e in X.fromstring(urllib.request.urlopen(r, timeout=20).read()).findall('a:entry', N):
        i = e.findtext('y:videoId', namespaces=N)
        if not re.fullmatch(r'[\w-]{11}', i or ''): continue
        court = '/shorts/' in e.find('a:link', N).get('href', '')
        v.append({'id': i, 'titre': e.findtext('a:title', '', N), 'date': e.findtext('a:published', namespaces=N), 'court': court})
    return sorted(v, key=lambda x: x['date'])

def phrase(recents=''):
    return random.choice([p for p in PHRASES if p not in recents] or PHRASES)

def message(v, notifier=True, recents=''):
    titre = re.sub(r'([\\*_`~|<>\[\]])', r'\\\1', v['titre'])
    url = f"https://www.youtube.com/{'shorts/' if v['court'] else 'watch?v='}{v['id']}"
    texte = f"🔔 **{'Nouveau short' if v['court'] else 'Nouvelle vidéo'} de JustSushiWorld !** 🍣\n\n🎬 {titre}\n{url}\n\n{phrase(recents)}"
    return {'content': ('@everyone ' if notifier else '') + texte, 'allowed_mentions': {'parse': ['everyone'] if notifier else []}}

def envoyer(v, notifier=True, recents=''): return api('POST', f'/channels/{SALON}/messages', json.dumps(message(v, notifier, recents)).encode())
