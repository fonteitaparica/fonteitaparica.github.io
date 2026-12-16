# Gera um link curto com capa própria para cada evento aberto: fonteitaparica.github.io/<slug>
# Roda sozinho pelo GitHub Actions. © 2026 Shift Apps (Elton Terci)
import hashlib, io, json, os, sys, urllib.request
from datetime import date
from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://fonteitaparica.github.io/"
API = "https://pplhwupjbrtzqdwzlcem.supabase.co/rest/v1/"
KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InBwbGh3dXBqYnJ0enFkd3psY2VtIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTA5ODczODYsImV4cCI6MjEwNjU2MzM4Nn0.wOm9lQH2gN4Y01BrpUeQ09elDOASsd0gELs-yDwmf20"
FONTE = os.path.join(RAIZ, "assets", "Montserrat.ttf")
RESERVADO = {"img", "assets", "family-night-old", ".github"}
CORES = {"Igreja toda": "#0B2A5B", "Legacy": "#232A3E", "Mulheres da Fonte": "#C8406A", "Fogo na Vila": "#1A1A1A",
         "DEEP": "#F4520B", "Next": "#4F7CF2", "Inspire": "#1006C6", "Kids": "#F28A30"}
LOGO = {"Legacy": "legacy", "Mulheres da Fonte": "mulheres", "DEEP": "deep", "Next": "next", "Inspire": "inspire", "Kids": "kids", "Fogo na Vila": "fnv"}
SEM = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
W, H = 1200, 630

def fonte(tam, peso):
    f = ImageFont.truetype(FONTE, tam)
    try: f.set_variation_by_axes([peso])
    except Exception: pass
    return f

def hh(h):
    if not h: return ""
    a, b = h.split(":")[:2]
    return f"{int(a)}h" + ("" if b == "00" else b)

def quando(e):
    if not e.get("data"): return e.get("quando") or ""
    d = date.fromisoformat(e["data"])
    t = f"{SEM[d.weekday()]}, {d:%d/%m}"
    if e.get("hora_ini"):
        t += " · " + hh(e["hora_ini"]) + (" às " + hh(e["hora_fim"]) if e.get("hora_fim") else "")
    return t

def rgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def busca(url):
    req = urllib.request.Request(url, headers={"apikey": KEY, "Authorization": "Bearer " + KEY, "User-Agent": "fonte-itaparica"})
    with urllib.request.urlopen(req, timeout=30) as r: return r.read()

def imagem(e):
    u = e.get("imagem_url")
    if not u: return None
    try:
        if u.startswith("http"): return Image.open(io.BytesIO(busca(u))).convert("RGB")
        return Image.open(os.path.join(RAIZ, u.lstrip("/"))).convert("RGB")
    except Exception as x:
        print("sem foto para", e["slug"], x); return None

def quebra(d, txt, f, larg):
    linhas, atual = [], ""
    for p in txt.split():
        t = (atual + " " + p).strip()
        if d.textlength(t, font=f) <= larg or not atual: atual = t
        else: linhas.append(atual); atual = p
    if atual: linhas.append(atual)
    return linhas

def capa(e):
    cor = rgb(CORES.get(e.get("ministerio") or "", "#0B2A5B"))
    foto = imagem(e)
    if foto:
        k = max(W / foto.width, H / foto.height)
        bg = foto.resize((int(foto.width * k) + 1, int(foto.height * k) + 1)).crop((0, 0, W, H)).filter(ImageFilter.GaussianBlur(28))
        bg = Image.blend(bg, Image.new("RGB", (W, H), (8, 18, 30)), .5)
        h = H - 60; fw = min(int(foto.width * h / foto.height), 560); h = int(foto.height * fw / foto.width)
        if h > H - 60: h = H - 60; fw = int(foto.width * h / foto.height)
        img = foto.resize((fw, h), Image.LANCZOS); x = W - fw - 60; y = (H - h) // 2
        sombra = Image.new("RGBA", (fw + 60, h + 60), (0, 0, 0, 0))
        ImageDraw.Draw(sombra).rectangle([30, 30, fw + 30, h + 30], fill=(0, 0, 0, 150))
        sombra = sombra.filter(ImageFilter.GaussianBlur(16)); bg.paste(sombra, (x - 30, y - 18), sombra); bg.paste(img, (x, y))
        larg = x - 120; destaque = (236, 196, 92)
    else:
        bg = Image.new("RGB", (W, H)); d = ImageDraw.Draw(bg); esc = tuple(int(c * .55) for c in cor)
        for yy in range(H):
            t = yy / H; d.line([(0, yy), (W, yy)], fill=tuple(int(a + (b - a) * t) for a, b in zip(cor, esc)))
        lg = LOGO.get(e.get("ministerio") or "")
        if lg:
            L = Image.open(os.path.join(RAIZ, "img", "min", lg + ".jpg")).convert("RGB").resize((300, 300), Image.LANCZOS)
            m = Image.new("L", (300, 300), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 299, 299], 48, fill=255)
            bg.paste(L, (W - 380, (H - 300) // 2), m)
        else:
            mk = Image.open(os.path.join(RAIZ, "logo-mask.png")).split()[-1].resize((260, 260), Image.LANCZOS)
            bg.paste(Image.new("RGB", (260, 260), "white"), (W - 360, (H - 260) // 2), mk)
        larg = W - 520; destaque = (255, 255, 255)
    d = ImageDraw.Draw(bg); y = 95
    d.text((70, y), "INSCRIÇÕES ABERTAS", font=fonte(28, 700), fill=destaque); y += 50
    nome = e["nome"].split(" · ")
    for tam in (76, 66, 56, 48):
        f = fonte(tam, 800); ls = quebra(d, nome[0], f, larg)
        if len(ls) <= 2: break
    for l in ls[:3]: d.text((66, y), l, font=f, fill="white"); y += int(tam * 1.12)
    sub = " · ".join(nome[1:]) or (e.get("subtitulo") or "")
    if sub:
        f = fonte(38, 500)
        for l in quebra(d, sub, f, larg)[:2]: d.text((70, y + 4), l, font=f, fill="white"); y += 48
    y += 26; f = fonte(32, 600)
    for t in (quando(e), e.get("local") or ""):
        if t: d.text((70, y), t, font=f, fill=(225, 235, 242)); y += 46
    d.text((70, H - 80), "AD Fonte de Vida Itaparica", font=fonte(26, 600), fill=destaque)
    return bg

def esc(s): return (s or "").replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;")

def pagina(e, v):
    q = quando(e); desc = ", ".join([x for x in (q, e.get("local")) if x]) + ". Faça sua inscrição."
    s = e["slug"]
    return f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<!-- gerado automaticamente · {v} -->
<title>{esc(e["nome"])}</title><meta name="description" content="{esc(desc)}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Fonte Itaparica">
<meta property="og:title" content="{esc(e["nome"])}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{SITE}{s}/"><meta property="og:image" content="{SITE}img/capas/{s}.jpg?v={v}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<script>location.replace("../?inscricao={s}"+(location.search?"&"+location.search.slice(1):""));</script>
<meta http-equiv="refresh" content="0;url=../?inscricao={s}"></head>
<body style="font-family:system-ui;text-align:center;padding:40px"><a href="../?inscricao={s}">Abrir a inscrição</a></body></html>
'''

def main():
    if len(sys.argv) > 1: evs = json.load(open(sys.argv[1]))
    else: evs = json.loads(busca(API + "eventos?select=slug,nome,subtitulo,quando,local,ministerio,imagem_url,data,hora_ini,hora_fim&ativo=eq.true"))
    os.makedirs(os.path.join(RAIZ, "img", "capas"), exist_ok=True)
    for e in evs:
        s = e["slug"]
        if s in RESERVADO or (e.get("ministerio") == "Teste"): continue
        v = hashlib.md5(json.dumps(e, sort_keys=True).encode() + open(__file__, "rb").read()).hexdigest()[:10]
        pasta = os.path.join(RAIZ, s); arq = os.path.join(pasta, "index.html")
        if os.path.exists(arq) and v in open(arq, encoding="utf-8").read(): continue
        os.makedirs(pasta, exist_ok=True)
        capa(e).save(os.path.join(RAIZ, "img", "capas", s + ".jpg"), quality=86)
        open(arq, "w", encoding="utf-8").write(pagina(e, v))
        print("atualizado:", s)

main()
