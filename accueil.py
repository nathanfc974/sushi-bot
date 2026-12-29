#!/usr/bin/env python3
"""Accueil de La Sushi Family : repère les arrivées annoncées par Discord dans welcome
et poste un message personnalisé avec bannière. Rattrape les arrivées manquées."""
import io, json, os, random, sys, time, unicodedata, urllib.error, urllib.request, uuid
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SALON = '1587483033290940609'
REGLES, PRES, TCHAT, VIDEOS, JEUX = ('1587495829239767060', '1587486363710918840',
    '1535618935372783639', '1587478440980779113', '1587487889686536334')
AGENT = 'DiscordBot (https://discord.com, 1.0)'
GRAS = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
TOKEN = os.environ['DISCORD_TOKEN'].strip()

def api(methode, chemin, corps=None, type_='application/json'):
    while True:
        r = urllib.request.Request('https://discord.com/api/v10' + chemin, method=methode, data=corps,
            headers={'Authorization': 'Bot ' + TOKEN, 'User-Agent': AGENT, 'Content-Type': type_})
        try:
            return json.load(urllib.request.urlopen(r, timeout=20))
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(float(json.loads(e.read()).get('retry_after', 5)) + 0.5)

def avatar(u):
    url = (f"https://cdn.discordapp.com/avatars/{u['id']}/{u['avatar']}.png?size=256" if u.get('avatar')
           else f"https://cdn.discordapp.com/embed/avatars/{(int(u['id']) >> 22) % 6}.png")
    r = urllib.request.Request(url, headers={'User-Agent': AGENT})
    return Image.open(io.BytesIO(urllib.request.urlopen(r, timeout=20).read())).convert('RGBA')

def banniere(u):
    L, H, K = 1000, 300, 2                       # dessin en double taille, puis réduction
    im = Image.new('RGBA', (L*K, H*K)); d = ImageDraw.Draw(im)
    a, b = (30, 20, 74), (150, 74, 168)
    for x in range(L*K):
        t = x/(L*K); d.line([(x, 0), (x, H*K)], fill=tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))+(255,))
    al = random.Random(974)
    for _ in range(110):
        x, y, r = al.randrange(L*K), al.randrange(H*K), al.choice((1, 2, 2, 3, 4))
        d.ellipse((x-r, y-r, x+r, y+r), fill=(255, 255, 255, 255) if r > 2 else (205, 195, 240, 255))
    pl = Image.new('RGBA', (400*K, 300*K)); p = ImageDraw.Draw(pl); cx, cy, R = 200*K, 150*K, 62*K
    anneau = (cx-125*K, cy-30*K, cx+125*K, cy+30*K)
    p.arc(anneau, 180, 360, fill=(255, 214, 150, 255), width=9*K)
    p.ellipse((cx-R, cy-R, cx+R, cy+R), fill=(247, 170, 120, 255))
    p.arc(anneau, 0, 180, fill=(255, 224, 170, 255), width=9*K)
    pl = pl.rotate(20, resample=Image.BICUBIC); im.alpha_composite(pl, ((L-350)*K, 20*K))
    D = 190*K; m = Image.new('L', (D, D)); ImageDraw.Draw(m).ellipse((0, 0, D-1, D-1), fill=255)
    X, Y, B = 50*K, 55*K, 7*K
    halo = Image.new('RGBA', im.size); ImageDraw.Draw(halo).ellipse((X-18*K, Y-18*K, X+D+18*K, Y+D+18*K), fill=(255, 190, 235, 130))
    im.alpha_composite(halo.filter(ImageFilter.GaussianBlur(12*K)))
    d = ImageDraw.Draw(im); d.ellipse((X-B, Y-B, X+D+B, Y+D+B), fill='white')
    av = Image.new('RGBA', (D, D), (30, 20, 74, 255)); av.alpha_composite(avatar(u).resize((D, D), Image.LANCZOS)); im.paste(av, (X, Y), m)
    pol = lambda t: ImageFont.truetype(GRAS, t*K); tx = 285*K
    d.text((tx, 58*K), 'Bienvenue', font=pol(66), fill='white')
    d.text((tx, 146*K), 'sur le serveur', font=pol(28), fill=(235, 220, 255))
    d.text((tx, 184*K), 'La Sushi Family', font=pol(44), fill=(255, 214, 150))
    s = io.BytesIO(); im.resize((L, H), Image.LANCZOS).convert('RGB').save(s, 'PNG'); return s.getvalue()

def message(u):
    return {'content': f"<@{u['id']}>", 'allowed_mentions': {'users': [u['id']]},
      'embeds': [{'title': 'Oh ! Un nouveau membre ! 🪐🔭', 'color': 0x964AA8,
        'description': f"🎉 **Bienvenue <@{u['id']}> !** 🎉\n\n"
          "Installe-toi, tu fais maintenant partie de la famille 🍣\n"
          "Ici, on partage, on rigole et on se respecte.\n\n"
          f"📜 **Le règlement**\nLis <#{REGLES}> avant de discuter.\n\n"
          f"🙋 **Présente-toi**\nDis-nous qui tu es et ce que tu aimes dans <#{PRES}>.\n\n"
          f"💭 **Rejoins la discussion**\nViens nous dire coucou dans <#{TCHAT}>.\n\n"
          f"🎮 **Envie de jouer ?**\nTrouve des joueurs dans <#{JEUX}>.\n\n"
          f"🔔 **Les vidéos**\nLes nouveautés de la chaîne arrivent dans <#{VIDEOS}>.\n\n"
          "Une question ? L'équipe est là pour t'aider.\n**Amuse-toi bien parmi nous !** 💖",
        'image': {'url': 'attachment://bienvenue.png'}}]}

def accueillir(u, salon=SALON, muet=False):
    corps = message(u)
    if muet: corps['content'] = 'Aperçu du message de bienvenue'; corps['allowed_mentions'] = {'parse': []}
    f = uuid.uuid4().hex
    donnees = (f'--{f}\r\nContent-Disposition: form-data; name="payload_json"\r\nContent-Type: application/json\r\n\r\n{json.dumps(corps)}\r\n'
        f'--{f}\r\nContent-Disposition: form-data; name="files[0]"; filename="bienvenue.png"\r\nContent-Type: image/png\r\n\r\n').encode() + banniere(u) + f'\r\n--{f}--\r\n'.encode()
    return api('POST', f'/channels/{salon}/messages', donnees, f'multipart/form-data; boundary={f}')
