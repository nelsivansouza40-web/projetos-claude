"""Estilos visuais da rotina 'Estudo de Caso' (pedido do Nelsi, 01/01/2027: os vídeos estavam todos iguais).

Cada estilo muda o vídeo inteiro, não só a moldura:
  hq         história em quadrinhos: cena com contorno preto grosso, cores chapadas e retícula,
             quadro de HQ sobre página branca, balão de explosão, legenda em caixa amarela (Bangers).
  blueprint  planta técnica: cena vira desenho de linhas brancas sobre papel azul quadriculado,
             cotas e carimbo de prancha, letra de desenhista (Architects Daughter).
  neon       fundo preto, cena em contorno de luz neon com brilho, legenda cinética em blocos
             grandes no meio da faixa, linhas de varredura (Orbitron).
  giz        quadro-negro de sala de aula: cena em traço de giz sobre lousa verde, moldura de madeira,
             texto escrito à mão (Kalam).

Escolha: roteiro["estilo"] ou ROTACAO[id mod 4]. O cenário do caso (cenarios/<id>.py) continua o mesmo
desenho vetorial; o estilo é aplicado por cima dele (filtro) e em todos os elementos de interface.
"""
import math, os, random, shutil, subprocess
import numpy as np
from scipy import ndimage

ROTACAO = ['hq', 'blueprint', 'neon', 'giz']
NOMES = set(ROTACAO)
SO_REGULAR = {'Bangers', 'Architects Daughter', 'Share Tech Mono', 'Orbitron'}

MODELOS = {
    'hq': dict(fonte='Bangers', titulo='Bangers', mono='Bangers', corpo='Inter', card='#FFFFFF', card_txt='#111111',
               head='#E63946', head_txt='#FFFFFF', painel='#FFFFFF', painel_txt='#111111', mau='#E63946', bom='#2A9D3F',
               veu='#111111', destaque='#FFD23F', papel=None),
    'blueprint': dict(fonte='Architects Daughter', titulo='Architects Daughter', mono='Share Tech Mono', corpo='Architects Daughter',
                      card='#0E3B7A', card_txt='#FFFFFF', head='#0A2F63', head_txt='#FFFFFF', painel='#0E3B7A', painel_txt='#FFFFFF',
                      mau='#FF5A4E', bom='#7CF29A', veu='#0A2F63', destaque='#FFB000', papel=None),
    'neon': dict(fonte='Orbitron', titulo='Orbitron', mono='Orbitron', corpo='Inter', card='#0B0B18', card_txt='#FFFFFF',
                 head='#0B0B18', head_txt='#00F0FF', painel='#0B0B18', painel_txt='#FFFFFF', mau='#FF2BD6', bom='#39FF88',
                 veu='#05050B', destaque='#FF2BD6', papel=None),
    'giz': dict(fonte='Kalam', titulo='Kalam', mono='Kalam', corpo='Kalam', card='#22352B', card_txt='#F4F1E8',
                head='#22352B', head_txt='#F7E07A', painel='#22352B', painel_txt='#F4F1E8', mau='#F49AC1', bom='#A8E6A1',
                veu='#1C2D24', destaque='#F7E07A', papel=None),
}
ACENTO = {'hq': '#FFD23F', 'blueprint': '#FFB000', 'neon': '#00F0FF', 'giz': '#F7E07A'}
NAVY_EST = {'hq': '#111111', 'blueprint': '#0A2F63', 'neon': '#0B0B18', 'giz': '#22352B'}
TRANS = {'hq': ['quadrados', 'slide', 'flash'], 'blueprint': ['persiana', 'sobe', 'slide'],
         'neon': ['glitch', 'flash', 'zoom'], 'giz': ['cortina', 'slide', 'persiana']}

def escolher(id_, rot):
    e = rot.get('estilo') or ROTACAO[int(id_) % len(ROTACAO)]
    if e not in NOMES: raise SystemExit(f'estilo desconhecido: {e} (use {ROTACAO})')
    return e

def instalar_fontes(aqui):
    """copia as fontes de assets/fontes para ~/.local/share/fonts (cada execução começa do zero)."""
    try:
        out = subprocess.run(['fc-list', ':', 'family'], capture_output=True, text=True).stdout
    except Exception:
        out = ''
    if all(f in out for f in ('Bangers', 'Architects Daughter', 'Kalam', 'Orbitron')): return
    dst = os.path.expanduser('~/.local/share/fonts'); os.makedirs(dst, exist_ok=True)
    src = os.path.join(aqui, 'assets', 'fontes')
    for f in os.listdir(src): shutil.copy(os.path.join(src, f), dst)
    subprocess.run(['fc-cache', '-f', dst], capture_output=True)

# ------------------------------------------------------------------ filtros da cena
_CACHE = {}
def _grade(h, w):
    k = ('grade', h, w)
    if k not in _CACHE:
        yy, xx = np.mgrid[0:h, 0:w]
        _CACHE[k] = (yy, xx)
    return _CACHE[k]

def _ruido(h, w, seed, sigma):
    k = ('ruido', h, w, seed, sigma)
    if k not in _CACHE:
        r = np.random.default_rng(seed).random((h, w)).astype(np.float32)
        if sigma: r = ndimage.gaussian_filter(r, sigma); r = (r-r.min())/(r.max()-r.min()+1e-6)
        _CACHE[k] = r
    return _CACHE[k]

def _bordas(rgb):
    lum = rgb[..., 0]*0.299+rgb[..., 1]*0.587+rgb[..., 2]*0.114
    gx = ndimage.sobel(lum, 1); gy = ndimage.sobel(lum, 0)
    return np.clip(np.hypot(gx, gy)/0.9, 0, 1), lum

def filtrar(nome, arr):
    """arr: uint8 (h, w, 4) BGRA da cena renderizada em meia resolução. Devolve BGRA estilizado."""
    h, w = arr.shape[:2]
    rgb = arr[..., 2::-1].astype(np.float32)/255  # RGB
    e, lum = _bordas(rgb)
    if nome == 'hq':
        m = rgb.mean(2, keepdims=True); col = np.clip(m+(rgb-m)*1.35, 0, 1)
        col = np.round(col*3)/3
        yy, xx = _grade(h, w); p = 7
        d = np.hypot((xx % p)-p/2, (yy % p)-p/2)
        escuro = np.clip((0.75-lum)/0.75, 0, 1)
        dots = (d < escuro*p*0.55)[..., None]
        col = np.where(dots, col*0.62, col)
        linha = ndimage.maximum_filter(e > 0.16, size=3)[..., None]
        out = np.where(linha, 0.05, col)
    elif nome == 'blueprint':
        yy, xx = _grade(h, w)
        base = np.array([0.055, 0.23, 0.48], np.float32)
        out = np.broadcast_to(base, rgb.shape).copy()
        fina = ((xx % 20) == 0) | ((yy % 20) == 0); grossa = ((xx % 100) == 0) | ((yy % 100) == 0)
        out += (fina[..., None]*0.05+grossa[..., None]*0.08)
        out += (1-lum)[..., None]*np.array([0.0, 0.03, 0.06]) + (lum[..., None]-0.5)*0.06
        ln = np.clip(e*1.6, 0, 1)**0.8
        out = out*(1-ln[..., None])+np.array([0.92, 0.97, 1.0])*ln[..., None]
    elif nome == 'neon':
        mx = rgb.max(2, keepdims=True)+1e-3; col = rgb/mx
        sat = (rgb.max(2)-rgb.min(2))
        col = np.where((sat < 0.18)[..., None], np.array([0.0, 0.94, 1.0]), col)
        ln = np.clip(e*1.8, 0, 1)
        glow = ndimage.gaussian_filter(ln, 3.5)*2.2
        base = np.array([0.02, 0.02, 0.05]) + rgb*0.07
        out = base+col*(ln+glow)[..., None]+ln[..., None]*0.35
    else:  # giz
        lousa = np.array([0.13, 0.21, 0.17], np.float32)
        nz = _ruido(h, w, 5, 6)
        out = lousa+(nz[..., None]-0.5)*0.05
        m = rgb.mean(2, keepdims=True); pastel = m+(rgb-m)*0.6; pastel = pastel*0.6+0.4
        hatch = _ruido(h, w, 9, 0) > 0.45
        fill = (0.22*hatch)[..., None]
        out = out*(1-fill)+pastel*fill
        grao = _ruido(h, w, 11, 0.6)
        ln = np.clip(e*1.7, 0, 1)*(grao > 0.3)
        out = out*(1-ln[..., None]*0.92)+np.array([0.96, 0.95, 0.9])*ln[..., None]*0.92
    out = np.clip(out, 0, 1)
    res = np.empty_like(arr)
    res[..., 0] = (out[..., 2]*255).astype(np.uint8); res[..., 1] = (out[..., 1]*255).astype(np.uint8)
    res[..., 2] = (out[..., 0]*255).astype(np.uint8); res[..., 3] = 255
    return res

def palco(g, c, t, quadro, desfoque=False, veu=0.0):
    cairo = g.cairo; W, H = g.W, g.H; k = 2
    small = cairo.ImageSurface(cairo.FORMAT_ARGB32, W//k, H//k); sc = cairo.Context(small)
    sc.set_source_rgb(1, 1, 1); sc.paint(); sc.scale(1/k, 1/k); g.CEN.desenhar(sc, t, quadro, g); small.flush()
    arr = np.ndarray((H//k, W//k, 4), np.uint8, small.get_data(), strides=(small.get_stride(), 4, 1))
    nome = g.MOD['nome']; res = filtrar(nome, arr)
    if desfoque:
        res = ndimage.gaussian_filter(res.astype(np.float32), (5, 5, 0)).astype(np.uint8)
    res = np.ascontiguousarray(res)
    surf = cairo.ImageSurface.create_for_data(res, cairo.FORMAT_ARGB32, W//k, H//k, (W//k)*4)
    c.save()
    if nome == 'hq':
        c.set_source_rgb(0.98, 0.97, 0.93); c.paint()   # página
        _pontos_pagina(g, c)
        c.rectangle(PAINEL[0], PAINEL[1], PAINEL[2], PAINEL[3]); c.clip()
    c.save(); c.scale(k, k); c.set_source_surface(surf, 0, 0); c.get_source().set_filter(cairo.FILTER_BILINEAR); c.paint(); c.restore()
    if veu > 0:
        c.rectangle(0, 0, W, H); g.src(c, g.MOD['veu'], veu); c.fill()
    c.restore()
    if nome == 'hq':
        c.rectangle(PAINEL[0], PAINEL[1], PAINEL[2], PAINEL[3]); c.set_source_rgb(0.05, 0.05, 0.05); c.set_line_width(10); c.stroke()
    elif nome == 'giz':
        _moldura_madeira(g, c)
    del surf

PAINEL = (28, 124, 1024, 1416)

def _pontos_pagina(g, c):
    c.set_source_rgba(0.9, 0.25, 0.3, 0.16)
    for y in range(1560, g.H, 22):
        for x in range(0 if (y//22) % 2 else 11, g.W, 22):
            c.arc(x, y, 4, 0, 2*math.pi); c.fill()

def _moldura_madeira(g, c):
    W, H = g.W, g.H; b = 18
    c.set_source_rgb(0.45, 0.29, 0.16)
    c.rectangle(0, 0, W, b); c.rectangle(0, H-b, W, b); c.rectangle(0, 0, b, H); c.rectangle(W-b, 0, b, H); c.fill()
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(3)
    c.rectangle(b, b, W-2*b, H-2*b); c.stroke()

# ------------------------------------------------------------------ utilidades de desenho
def txt(g, c, s, x, y, size, cor, fam, align='l', a=1.0):
    return g.text(c, s, x, y, size, cor, align=align, a=a, fam=fam)

def contorno_txt(g, c, s, x, y, size, cor, fam, borda='#111111', lw=10, align='l', a=1.0, sombra=None):
    g.font(c, size, True, fam); w = g.tw(c, s)
    if align == 'c': x -= w/2
    elif align == 'r': x -= w
    if sombra:
        c.move_to(x+8, y+8); c.text_path(s); g.src(c, sombra, a); c.set_line_width(lw); c.stroke_preserve(); c.fill()
    c.move_to(x, y); c.text_path(s); c.set_line_join(1)
    g.src(c, borda, a); c.set_line_width(lw); c.stroke_preserve(); g.src(c, cor, a); c.fill()
    return w

def glow_txt(g, c, s, x, y, size, cor, fam, align='l', a=1.0, forca=1.0):
    if fam == 'Orbitron': s = s.replace('·', '-').replace('º', 'o')
    g.font(c, size, True, fam); w = g.tw(c, s)
    if align == 'c': x -= w/2
    elif align == 'r': x -= w
    c.set_line_join(1)
    for lw, al in ((26, 0.07), (16, 0.12), (8, 0.22)):
        c.move_to(x, y); c.text_path(s); g.src(c, cor, al*a*forca); c.set_line_width(lw); c.stroke()
    c.move_to(x, y); c.text_path(s); g.src(c, cor, a); c.fill()
    c.move_to(x, y); c.text_path(s); c.set_source_rgba(1, 1, 1, 0.55*a); c.set_line_width(1.5); c.stroke()
    return w

def glow_rect(g, c, x, y, w, h, cor, a=1.0, r=18):
    for lw, al in ((18, 0.06), (10, 0.14), (4, 0.5)):
        g.rr(c, x, y, w, h, r); g.src(c, cor, al*a); c.set_line_width(lw); c.stroke()
    g.rr(c, x, y, w, h, r); g.src(c, cor, a); c.set_line_width(2.5); c.stroke()

def giz_linha(c, pts, seed, cor=(0.96, 0.95, 0.9), a=0.9, lw=5):
    r = random.Random(seed)
    for passada in range(2):
        c.new_path()
        for i, (x, y) in enumerate(pts):
            jx, jy = r.uniform(-3, 3), r.uniform(-3, 3)
            (c.move_to if i == 0 else c.line_to)(x+jx, y+jy)
        c.set_source_rgba(*cor, a*(0.8 if passada == 0 else 0.45)); c.set_line_width(lw-passada*2); c.set_line_cap(1); c.stroke()

def giz_ret(c, x, y, w, h, seed, cor=(0.96, 0.95, 0.9), a=0.9, lw=5, u=1.0):
    pts = []
    per = [(x, y), (x+w, y), (x+w, y+h), (x, y+h), (x, y)]
    tot = 2*(w+h); alvo = tot*u; acc = 0
    pts.append(per[0])
    for (x0, y0), (x1, y1) in zip(per, per[1:]):
        L = math.hypot(x1-x0, y1-y0); n = max(2, int(L/40))
        for i in range(1, n+1):
            if acc+L*i/n > alvo: break
            pts.append((x0+(x1-x0)*i/n, y0+(y1-y0)*i/n))
        acc += L
        if acc > alvo: break
    if len(pts) > 1: giz_linha(c, pts, seed, cor, a, lw)

def hexrgb(g, h): return g.hexc(h)[:3]

def estrela(c, cx, cy, r1, r2, n=14, seed=1):
    rr = random.Random(seed); c.new_path()
    for i in range(n*2):
        ang = i*math.pi/n; r = (r1 if i % 2 == 0 else r2)*(0.9+0.2*rr.random())
        (c.move_to if i == 0 else c.line_to)(cx+math.cos(ang)*r*1.35, cy+math.sin(ang)*r)
    c.close_path()

# ------------------------------------------------------------------ elementos
def topo(g, c, rot, t=1):
    nome = g.MOD['nome']; nr = rot['nr']; u = g.eout(t/0.4); a = g.cl(t/0.4)
    if nome == 'hq':
        c.save(); c.translate(-(1-u)*400, 0)
        contorno_txt(g, c, nr.upper(), 40, 96, 52, '#111111', 'Bangers', borda='#FFD23F', lw=0.01)
        c.restore()
        c.save(); c.translate((1-u)*400, 0); g.logo_pill(c, 1052, 48, (1, 1, 1), '#111111'); c.restore()
        c.rectangle(PAINEL[0], 118, 1024, 0);
    elif nome == 'blueprint':
        s = f"PRANCHA {rot.get('id', '')}  |  {nr}"
        g.font(c, 28, True, 'Share Tech Mono'); w = g.tw(c, s)+40
        c.rectangle(34, 40, w*u, 54); c.set_source_rgba(0.04, 0.18, 0.4, 0.9); c.fill()
        c.rectangle(34, 40, w*u, 54); c.set_source_rgba(0.92, 0.97, 1, a); c.set_line_width(2.5); c.stroke()
        txt(g, c, s, 54, 77, 28, '#EAF4FF', 'Share Tech Mono', a=a)
        g.logo_pill(c, 1050, 44, (0.92, 0.97, 1), '#0A2F63', 0.92*a)
    elif nome == 'neon':
        glow_txt(g, c, nr.upper(), 44, 86, 30, g.ACC, 'Orbitron', a=a)
        c.rectangle(44, 104, 380*u, 3); g.src(c, '#FF2BD6', a); c.fill()
        g.logo_pill(c, 1040, 46, (0.05, 0.05, 0.1), '#FFFFFF', 0.9*a)
    else:
        txt(g, c, 'Aula de hoje:', 50, 80, 34, '#F4F1E8', 'Kalam', a=0.8*a)
        txt(g, c, nr, 50, 124, 40, '#F7E07A', 'Kalam', a=a)
        g.font(c, 40, True, 'Kalam'); giz_linha(c, [(50, 138), (50+g.tw(c, nr)*u, 136)], 3, hexrgb(g, '#F7E07A'), 0.8*a, 4)
        g.logo_pill(c, 1040, 46, (0.96, 0.95, 0.9), '#22352B', 0.9*a)

def legenda(g, c, s, destaques, t0, dur, t):
    if t < t0: return
    nome = g.MOD['nome']; dest = set(d.lower() for d in destaques)
    eh = lambda w: w.strip('.,!?:;"').lower() in dest
    words = s.split(); n = len(words); dt = max(0.12, dur*0.7/n)
    if nome == 'hq':
        size = 66; fam = 'Bangers'; lines = g.wrap(c, s.upper(), size, 900, fam)
        hbox = len(lines)*78+46; y0 = 1700-hbox/2
        u = g.eback((t-t0)/0.3)
        c.save(); c.translate(540, y0+hbox/2); c.rotate(-0.015); c.scale(0.7+0.3*u, 0.7+0.3*u); c.translate(-540, -(y0+hbox/2))
        c.rectangle(58, y0+10, 980, hbox); c.set_source_rgb(0.05, 0.05, 0.05); c.fill()
        c.rectangle(48, y0, 980, hbox); g.src(c, '#FFD23F'); c.fill()
        c.rectangle(48, y0, 980, hbox); c.set_source_rgb(0.05, 0.05, 0.05); c.set_line_width(6); c.stroke()
        idx = 0
        for k, ln in enumerate(lines):
            g.font(c, size, True, fam); x = 540-g.tw(c, ln)/2; y = y0+70+k*78
            for w in ln.split(' '):
                if t >= t0+idx*dt:
                    g.src(c, '#E63946' if eh(w) else '#111111'); c.move_to(x, y); c.show_text(w)
                x += g.tw(c, w+' '); idx += 1
        c.restore()
    elif nome == 'blueprint':
        size = 60; fam = 'Architects Daughter'; lines = g.wrap(c, s, size, 920, fam)
        y0 = 1660-(len(lines)-1)*78/2
        nch = int(len(s)*g.cl((t-t0)/(dur*0.6))); cnt = 0
        for k, ln in enumerate(lines):
            vis = ln[:max(0, nch-cnt)]; cnt += len(ln)+1
            g.font(c, size, True, fam); x = 540-g.tw(c, ln)/2; y = y0+k*78
            pos = 0
            for w in ln.split(' '):
                part = vis[pos:pos+len(w)] if pos < len(vis) else ''
                if part:
                    c.move_to(x, y); c.text_path(part); c.set_source_rgba(0.04, 0.18, 0.4, 0.9); c.set_line_width(8); c.stroke()
                    txt(g, c, part, x, y, size, '#FFB000' if eh(w) else '#F2F8FF', fam)
                x += g.tw(c, w+' '); pos += len(w)+1
            if vis:
                ww = g.tw(c, vis); c.rectangle(540-g.tw(c, ln)/2, y+14, ww, 3); c.set_source_rgba(0.92, 0.97, 1, 0.7); c.fill()
    elif nome == 'neon':
        fam = 'Orbitron'; blocos = []; cur = []
        for w in words:
            cur.append(w)
            if len(cur) == 3 or w.endswith((',', '.', ':', '!', '?')): blocos.append(cur); cur = []
        if cur: blocos.append(cur)
        db = dur*0.85/len(blocos); i = min(len(blocos)-1, int((t-t0)/db)); tb = (t-t0)-i*db
        b = blocos[i]; size = 76
        lines = g.wrap(c, ' '.join(b).upper(), size, 940, fam)
        while len(lines) > 2 and size > 48: size -= 8; lines = g.wrap(c, ' '.join(b).upper(), size, 940, fam)
        sc = 1+0.25*(1-g.eback(tb/0.25)) if tb < 0.25 else 1
        y0 = 1690-(len(lines)-1)*size*1.15/2
        c.save(); c.translate(540, 1690); c.scale(sc, sc); c.translate(-540, -1690)
        for k, ln in enumerate(lines):
            g.font(c, size, True, fam); x = 540-g.tw(c, ln)/2; y = y0+k*size*1.15+size*0.35
            for w in ln.split(' '):
                glow_txt(g, c, w, x, y, size, '#FF2BD6' if eh(w) else '#E8FDFF', fam, a=g.cl(tb/0.12))
                g.font(c, size, True, fam); x += g.tw(c, w+' ')
        c.restore()
        for k in range(len(blocos)):
            c.rectangle(540-len(blocos)*18+k*36, 1830, 24, 5); g.src(c, g.ACC if k <= i else '#333344'); c.fill()
    else:
        size = 64; fam = 'Kalam'; lines = g.wrap(c, s, size, 920, fam)
        y0 = 1660-(len(lines)-1)*80/2; idx = 0
        for k, ln in enumerate(lines):
            g.font(c, size, True, fam); x = 540-g.tw(c, ln)/2; y = y0+k*80
            for w in ln.split(' '):
                age = t-(t0+idx*dt); ww = g.tw(c, w)
                if age >= 0:
                    vis = w[:max(1, int(len(w)*g.cl(age/max(0.08, dt))))]
                    txt(g, c, vis, x, y, size, '#F7E07A' if eh(w) else '#F4F1E8', fam, a=0.95)
                    if eh(w) and age > dt: giz_linha(c, [(x, y+14), (x+ww, y+12)], idx, hexrgb(g, '#F7E07A'), 0.8, 4)
                x += ww+g.tw(c, ' '); idx += 1

def etiqueta(g, c, s, t, alerta):
    nome = g.MOD['nome']; y = getattr(g.CEN, 'ETIQUETA_Y', 600); u = g.eback((t-0.4)/0.4)
    if u <= 0: return
    if nome == 'hq':
        c.save(); c.translate(540, y); c.rotate(-0.06 if alerta else 0.03); c.scale(max(0.01, u), max(0.01, u))
        g.font(c, 62, True, 'Bangers'); w = g.tw(c, s)
        if alerta:
            estrela(c, 0, -14, w/2+90, w/2+40, 16, len(s)); c.set_source_rgb(0.05, 0.05, 0.05); c.set_line_width(8); c.stroke_preserve()
            g.src(c, '#FFD23F'); c.fill()
            estrela(c, 0, -14, w/2+50, w/2+20, 16, len(s)+3); g.src(c, '#E63946'); c.fill()
            contorno_txt(g, c, s, 0, 8, 62, '#FFFFFF', 'Bangers', lw=8, align='c')
        else:
            c.rectangle(-w/2-34+8, -52+8, w+68, 96); c.set_source_rgb(0.05, 0.05, 0.05); c.fill()
            c.rectangle(-w/2-34, -52, w+68, 96); c.set_source_rgb(1, 1, 1); c.fill()
            c.rectangle(-w/2-34, -52, w+68, 96); c.set_source_rgb(0.05, 0.05, 0.05); c.set_line_width(6); c.stroke()
            txt(g, c, s, 0, 20, 62, '#111111', 'Bangers', align='c')
        c.restore()
    elif nome == 'blueprint':
        a = g.cl((t-0.4)/0.3); cor = '#FF5A4E' if alerta else '#F2F8FF'
        g.font(c, 44, True, 'Architects Daughter'); w = g.tw(c, s)+60
        x0 = 540-w/2; ww = w*g.eout((t-0.4)/0.4)
        c.rectangle(x0, y-46, ww, 86); c.set_source_rgba(0.04, 0.18, 0.4, 0.85); c.fill()
        c.rectangle(x0, y-46, ww, 86); g.src(c, cor, a); c.set_line_width(3); c.stroke()
        for xx in (x0, x0+ww):
            c.move_to(xx, y-66); c.line_to(xx, y+60); g.src(c, cor, 0.6*a); c.set_line_width(1.5); c.stroke()
        txt(g, c, s, 540, y+14, 44, cor, 'Architects Daughter', align='c', a=a)
        if alerta:
            c.move_to(x0-60, y+24); c.line_to(x0-30, y-30); c.line_to(x0, y+24); c.close_path(); g.src(c, cor, a); c.set_line_width(4); c.stroke()
            txt(g, c, '!', x0-30, y+16, 36, cor, 'Share Tech Mono', align='c', a=a)
    elif nome == 'neon':
        cor = '#FF2BD6' if alerta else g.ACC
        pisca = 1.0 if not alerta else (0.35 if (int(t*14) % 5 == 0 and t < 1.6) else 1.0)
        g.font(c, 54, True, 'Orbitron'); w = g.tw(c, s)+70
        glow_rect(g, c, 540-w/2, y-50, w, 92, cor, g.cl(u)*pisca, 14)
        glow_txt(g, c, s, 540, y+18, 54, cor, 'Orbitron', align='c', a=g.cl(u)*pisca)
    else:
        cor = '#F49AC1' if alerta else '#F7E07A'; a = g.cl((t-0.4)/0.3)
        g.font(c, 58, True, 'Kalam'); w = g.tw(c, s)
        txt(g, c, s, 540, y+18, 58, cor, 'Kalam', align='c', a=a)
        if alerta:
            pts = [(540+math.cos(k/40*2*math.pi*1.05)*(w/2+60), y+math.sin(k/40*2*math.pi*1.05)*70) for k in range(int(41*g.cl((t-0.5)/0.6)))]
            if len(pts) > 1: giz_linha(c, pts, 7, hexrgb(g, cor), 0.85, 5)
        else:
            giz_linha(c, [(540-w/2, y+36), (540-w/2+w*g.eout((t-0.5)/0.5), y+34)], 4, hexrgb(g, cor), 0.8, 4)

def alerta(g, c, t):
    nome = g.MOD['nome']; p = (math.sin(t*6)+1)/2
    if nome == 'hq':
        if t < 1.2:
            a = 1-t/1.2; r = random.Random(3)
            c.save(); c.rectangle(*PAINEL); c.clip()
            for k in range(40):
                ang = r.random()*2*math.pi; r0 = 520+r.random()*200
                c.move_to(540+math.cos(ang)*r0, 830+math.sin(ang)*r0); c.line_to(540+math.cos(ang)*1400, 830+math.sin(ang)*1400)
                c.set_source_rgba(0.05, 0.05, 0.05, 0.6*a); c.set_line_width(4+r.random()*8); c.stroke()
            c.restore()
    elif nome == 'neon':
        c.rectangle(0, 0, g.W, g.H); c.set_source_rgba(1, 0.17, 0.84, 0.06+0.08*p); c.fill()
    elif nome == 'blueprint':
        c.rectangle(14, 14, g.W-28, g.H-28); c.set_source_rgba(1, 0.35, 0.3, 0.35+0.4*p); c.set_line_width(8); c.stroke()
    else:
        c.rectangle(0, 0, g.W, g.H); c.set_source_rgba(0.96, 0.6, 0.76, 0.05+0.06*p); c.fill()

def _cartao(g, c, x, y, w, h, cor, a, seed=0):
    nome = g.MOD['nome']
    if nome == 'hq':
        c.rectangle(x+9, y+9, w, h); c.set_source_rgba(0.05, 0.05, 0.05, a); c.fill()
        c.rectangle(x, y, w, h); c.set_source_rgba(1, 1, 1, a); c.fill()
        c.rectangle(x, y, w, h); c.set_source_rgba(0.05, 0.05, 0.05, a); c.set_line_width(6); c.stroke()
    elif nome == 'blueprint':
        c.rectangle(x, y, w, h); c.set_source_rgba(0.04, 0.18, 0.4, 0.88*a); c.fill()
        c.rectangle(x, y, w, h); c.set_source_rgba(0.92, 0.97, 1, a); c.set_line_width(3); c.stroke()
        for cx_, cy_ in ((x, y), (x+w, y), (x, y+h), (x+w, y+h)):
            c.move_to(cx_-16, cy_); c.line_to(cx_+16, cy_); c.move_to(cx_, cy_-16); c.line_to(cx_, cy_+16)
        g.src(c, cor, a); c.set_line_width(3); c.stroke()
    elif nome == 'neon':
        g.rr(c, x, y, w, h, 16); c.set_source_rgba(0.04, 0.04, 0.09, 0.88*a); c.fill()
        glow_rect(g, c, x, y, w, h, cor, a, 16)
    else:
        c.rectangle(x, y, w, h); c.set_source_rgba(0.13, 0.21, 0.17, 0.7*a); c.fill()
        giz_ret(c, x, y, w, h, seed, (0.96, 0.95, 0.9), 0.85*a, 4)

def _titulo(g, c, s, y, cor, u):
    nome = g.MOD['nome']; a = g.cl(u*2)
    if nome == 'hq':
        c.save(); c.translate(540, y); c.rotate(-0.03); s_ = 0.6+0.4*g.eback(u); c.scale(s_, s_)
        contorno_txt(g, c, s, 0, 24, 84, '#FFD23F' if cor != g.MOD['mau'] else '#FFFFFF', 'Bangers', lw=12, align='c', a=a, sombra=cor)
        c.restore()
    elif nome == 'blueprint':
        g.font(c, 60, True, 'Architects Daughter'); w = g.tw(c, s)
        txt(g, c, s, 540, y+20, 60, '#F2F8FF', 'Architects Daughter', align='c', a=a)
        lw = w*g.eout(u); c.rectangle(540-lw/2, y+40, lw, 4); g.src(c, cor, a); c.fill()
        c.rectangle(540-lw/2, y+50, lw, 1.5); g.src(c, cor, a); c.fill()
    elif nome == 'neon':
        glow_txt(g, c, s, 540, y+22, 62, cor, 'Orbitron', align='c', a=a)
    else:
        g.font(c, 72, True, 'Kalam'); w = g.tw(c, s)
        txt(g, c, s, 540, y+24, 72, hexcor(g, cor), 'Kalam', align='c', a=a)
        giz_linha(c, [(540-w/2, y+44), (540-w/2+w*g.eout(u), y+40)], 2, hexrgb(g, hexcor(g, cor)), 0.85*a, 5)

def hexcor(g, cor): return cor

def _marca(g, c, cx, cy, ok, cor, v, seed):
    nome = g.MOD['nome']
    if v <= 0: return
    c.save(); c.translate(cx, cy); c.scale(max(0.01, v), max(0.01, v))
    if nome == 'hq':
        estrela(c, 0, 0, 44, 30, 10, seed); c.set_source_rgb(0.05, 0.05, 0.05); c.set_line_width(5); c.stroke_preserve(); g.src(c, cor); c.fill()
    elif nome == 'neon':
        c.arc(0, 0, 32, 0, 2*math.pi); g.src(c, cor, 0.25); c.fill()
        for lw, al in ((12, 0.15), (5, 0.6)):
            c.arc(0, 0, 32, 0, 2*math.pi); g.src(c, cor, al); c.set_line_width(lw); c.stroke()
    elif nome == 'blueprint':
        c.rectangle(-30, -30, 60, 60); g.src(c, cor); c.set_line_width(4); c.stroke()
    c.set_line_cap(1)
    col = (1, 1, 1) if nome in ('hq', 'neon') else hexrgb(g, cor)
    if nome == 'giz':
        if ok: giz_linha(c, [(-20, 0), (-5, 16), (22, -20)], seed, col, 0.95, 7)
        else: giz_linha(c, [(-18, -18), (18, 18)], seed, col, 0.95, 7); giz_linha(c, [(18, -18), (-18, 18)], seed+1, col, 0.95, 7)
    else:
        c.set_source_rgb(*col); c.set_line_width(8)
        if ok: c.move_to(-15, 0); c.line_to(-4, 12); c.line_to(16, -14); c.stroke()
        else: c.move_to(-13, -13); c.line_to(13, 13); c.move_to(13, -13); c.line_to(-13, 13); c.stroke()
    c.restore()

def lista(g, c, sc, t, d):
    g.palco(c, t, sc.get('quadro', 'vazio'), desfoque=True, veu=0.5)
    M = g.MOD; x_mode = sc.get('modo') == 'x'; cor = M['mau'] if x_mode else M['bom']
    _titulo(g, c, sc['titulo'], 330, cor, g.eout(t/0.4))
    itens = sc['itens']; gap = min(150, 900/len(itens))
    fam = M['corpo']; size = 44 if M['nome'] != 'giz' else 50
    for k, it in enumerate(itens):
        tt = t-0.35-k*0.35
        if tt <= 0: continue
        u = g.eback(tt/0.4); y = 520+k*gap; x = 120+(1-u)*700; al = g.cl(tt/0.2)
        _cartao(g, c, x, y-60, 840, 104, cor, al, k+3)
        size_ = size; g.font(c, size_, True, fam)
        while g.tw(c, it) > 700 and size_ > 30: size_ -= 2; g.font(c, size_, True, fam)
        txt(g, c, it, x+36, y+8, size_, M['card_txt'], fam, a=al)
        _marca(g, c, x+784, y-8, not x_mode, cor, g.eback((tt-0.25)/0.3) if tt > 0.25 else 0, k)

def checklist(g, c, sc, t, d):
    g.palco(c, t, sc.get('quadro', 'correto'))
    M = g.MOD; u = g.eout(t/0.4); itens = sc['itens']; rowh = 74; y0 = 150
    h = 140+len(itens)*rowh; fam = M['corpo']
    c.save(); c.translate(0, -(1-u)*120)
    _cartao(g, c, 70, y0, 940, h, M['bom'], u, 21)
    tcol = {'hq': '#111111', 'blueprint': '#F2F8FF', 'neon': M['bom'], 'giz': '#F7E07A'}[M['nome']]
    if M['nome'] == 'neon': glow_txt(g, c, sc['titulo'], 540, y0+70, 46, tcol, 'Orbitron', align='c', a=u)
    else: txt(g, c, sc['titulo'], 540, y0+70, 56 if M['nome'] == 'hq' else 50, tcol, M['titulo'], align='c', a=u)
    for k, it in enumerate(itens):
        tt = t-0.6-k*0.55; v = g.cl(tt/0.3); y = y0+150+k*rowh
        if tt > 0: _marca(g, c, 135, y-14, True, M['bom'], g.eback(tt/0.3)*(0.72 if M['nome'] == 'hq' else 1), k+9)
        else:
            c.arc(135, y-14, 18, 0, 2*math.pi); c.set_source_rgba(0.5, 0.5, 0.55, 0.6*u); c.set_line_width(3); c.stroke()
        size_ = 38 if M['nome'] != 'giz' else 44; g.font(c, size_, True, fam)
        while g.tw(c, it) > 800 and size_ > 28: size_ -= 2; g.font(c, size_, True, fam)
        txt(g, c, it, 185+(1-v)*20*(tt > 0), y, size_, M['painel_txt'], fam, a=u*(1 if tt > 0 else 0.45))
    c.restore()

def norma(g, c, sc, t, d):
    g.palco(c, t, sc.get('quadro', 'vazio'), desfoque=True, veu=0.45)
    M = g.MOD; u = g.eback(t/0.5); a = g.cl(u); nome = M['nome']
    c.save(); c.translate(540, 800); c.scale(0.85+0.15*a, 0.85+0.15*a); c.translate(-540, -800)
    _cartao(g, c, 80, 420, 920, 780, g.ACC, a, 33)
    if nome == 'hq':
        c.rectangle(80, 420, 920, 140); g.src(c, '#E63946', a); c.fill()
        c.rectangle(80, 420, 920, 140); c.set_source_rgba(0.05, 0.05, 0.05, a); c.set_line_width(6); c.stroke()
        contorno_txt(g, c, sc['norma'], 540, 520, 92, '#FFFFFF', 'Bangers', lw=10, align='c', a=a)
    elif nome == 'blueprint':
        c.move_to(80, 560); c.line_to(1000, 560); c.set_source_rgba(0.92, 0.97, 1, a); c.set_line_width(3); c.stroke()
        txt(g, c, 'NORMA DE REFERÊNCIA', 110, 470, 26, '#9FC3EE', 'Share Tech Mono', a=a)
        txt(g, c, sc['norma'], 110, 535, 64, '#FFB000', 'Architects Daughter', a=a)
    elif nome == 'neon':
        glow_txt(g, c, sc['norma'], 540, 530, 80, g.ACC, 'Orbitron', align='c', a=a)
        c.rectangle(160, 570, 760, 2); g.src(c, '#FF2BD6', a); c.fill()
    else:
        txt(g, c, sc['norma'], 540, 530, 92, '#F7E07A', 'Kalam', align='c', a=a)
        giz_linha(c, [(300, 556), (780, 550)], 12, hexrgb(g, '#F7E07A'), 0.8*a, 5)
    full = sc['texto']; nch = int(len(full)*g.cl((t-0.5)/(d*0.55)))
    fam = M['corpo']; size = 46 if nome != 'giz' else 50
    lines = g.wrap(c, full, size, 820, fam); cnt = 0
    for k, ln in enumerate(lines):
        vis = ln[:max(0, nch-cnt)]; cnt += len(ln)+1
        if vis: txt(g, c, vis, 130, 660+k*(size+22), size, M['card_txt'], fam)
    c.restore()

def abertura(g, c, sc, t, d):
    M = g.MOD; nome = M['nome']; caso = g.ROT.get('id', '')
    if nome == 'hq':
        g.palco(c, t, sc.get('quadro', 'vazio'), desfoque=False, veu=0.35)
        c.save(); c.rectangle(*PAINEL); c.clip()
        r = random.Random(5)
        for k in range(60):
            ang = k/60*2*math.pi; c.move_to(540, 880); c.line_to(540+math.cos(ang)*1600, 880+math.sin(ang)*1600)
            c.line_to(540+math.cos(ang+0.03)*1600, 880+math.sin(ang+0.03)*1600); c.close_path()
            c.set_source_rgba(1, 0.82, 0.25, 0.22 if k % 2 else 0.0); c.fill()
        c.restore()
        u = g.eback((t-0.1)/0.4)
        c.save(); c.translate(540, 560); c.rotate(-0.05); c.scale(max(0.01, u), max(0.01, u))
        c.rectangle(-300+8, -58+8, 600, 100); c.set_source_rgb(0.05, 0.05, 0.05); c.fill()
        c.rectangle(-300, -58, 600, 100); g.src(c, '#E63946'); c.fill()
        c.rectangle(-300, -58, 600, 100); c.set_source_rgb(0.05, 0.05, 0.05); c.set_line_width(6); c.stroke()
        contorno_txt(g, c, f'ESTUDO DE CASO #{caso}', 0, 16, 58, '#FFFFFF', 'Bangers', lw=6, align='c')
        c.restore()
        lines = g.wrap(c, sc['titulo'].upper(), 150, 960, 'Bangers')
        for i, ln in enumerate(lines):
            v = g.eback((t-0.4-i*0.18)/0.4)
            if v <= 0: continue
            y = 820+i*160
            c.save(); c.translate(540, y-50); c.rotate(-0.04); c.scale(v, v); c.translate(-540, -(y-50))
            contorno_txt(g, c, ln, 540, y, 150, '#FFD23F', 'Bangers', lw=16, align='c', sombra='#E63946'); c.restore()
        if sc.get('sub'):
            a = g.cl((t-1.2)/0.3); yb = 820+len(lines)*160+20
            contorno_txt(g, c, sc['sub'].upper(), 540, yb, 56, '#FFFFFF', 'Bangers', lw=8, align='c', a=a)
    elif nome == 'blueprint':
        g.palco(c, t, sc.get('quadro', 'vazio'), desfoque=False, veu=0.35)
        u = g.eout(t/0.9); x0, y0, w, h = 90, 520, 900, 860
        c.rectangle(x0, y0, w, h); c.set_source_rgba(0.04, 0.18, 0.4, 0.9*g.cl(t/0.3)); c.fill()
        c.set_source_rgba(0.92, 0.97, 1, 1); c.set_line_width(4)
        c.move_to(x0, y0); c.line_to(x0+w*u, y0); c.stroke(); c.move_to(x0+w, y0+h); c.line_to(x0+w-w*u, y0+h); c.stroke()
        c.move_to(x0, y0+h); c.line_to(x0, y0+h-h*u); c.stroke(); c.move_to(x0+w, y0); c.line_to(x0+w, y0+h*u); c.stroke()
        a = g.cl((t-0.5)/0.4)
        txt(g, c, 'ESTUDO DE CASO', x0+40, y0+80, 34, '#9FC3EE', 'Share Tech Mono', a=a)
        lines = g.wrap(c, sc['titulo'], 104, 820, 'Architects Daughter')
        for i, ln in enumerate(lines):
            nch = int(len(ln)*g.cl((t-0.7-i*0.3)/0.6)); txt(g, c, ln[:nch], x0+40, y0+220+i*118, 104, '#F2F8FF', 'Architects Daughter')
        yb = y0+h-230; b = g.cl((t-1.2)/0.4)
        c.set_source_rgba(0.92, 0.97, 1, b); c.set_line_width(2.5)
        c.move_to(x0, yb); c.line_to(x0+w, yb); c.move_to(x0, yb+115); c.line_to(x0+w, yb+115); c.move_to(x0+w/2, yb); c.line_to(x0+w/2, y0+h); c.stroke()
        for (lx, ly, lab, val) in ((x0+30, yb+40, 'CASO Nº', str(caso)), (x0+w/2+30, yb+40, 'NORMA', g.ROT['nr'].split('·')[0].strip()),
                                   (x0+30, yb+155, 'TEMA', sc.get('sub', '').split('·')[0].strip()[:22]), (x0+w/2+30, yb+155, 'ESCALA', 'SEM ESCALA')):
            txt(g, c, lab, lx, ly, 22, '#9FC3EE', 'Share Tech Mono', a=b); txt(g, c, val, lx, ly+50, 38, '#FFB000', 'Architects Daughter', a=b)
    elif nome == 'neon':
        g.palco(c, t, sc.get('quadro', 'vazio'), desfoque=False, veu=0.55)
        a = g.cl((t-0.1)/0.4)
        glow_txt(g, c, 'ESTUDO DE CASO', 540, 640, 44, '#FF2BD6', 'Orbitron', align='c', a=a)
        lines = g.wrap(c, sc['titulo'].upper(), 96, 960, 'Orbitron')
        for i, ln in enumerate(lines):
            tt = t-0.4-i*0.2
            if tt <= 0: continue
            off = 14*(1-g.cl(tt/0.5)); aa = 0.35 if (tt < 0.6 and int(tt*20) % 3 == 0) else 1
            y = 820+i*120
            txt(g, c, ln, 540-off, y, 96, '#FF2BD6', 'Orbitron', align='c', a=0.6*aa*g.cl(tt/0.2))
            txt(g, c, ln, 540+off, y, 96, '#00F0FF', 'Orbitron', align='c', a=0.6*aa*g.cl(tt/0.2))
            glow_txt(g, c, ln, 540, y, 96, '#E8FDFF', 'Orbitron', align='c', a=aa*g.cl(tt/0.2))
        if sc.get('sub'):
            glow_txt(g, c, sc['sub'].upper(), 540, 820+len(lines)*120+30, 38, g.ACC, 'Orbitron', align='c', a=g.cl((t-1.2)/0.4))
    else:
        g.palco(c, t, sc.get('quadro', 'vazio'), desfoque=True, veu=0.35)
        a = g.cl((t-0.1)/0.4)
        txt(g, c, 'Estudo de caso', 540, 600, 60, '#F49AC1', 'Kalam', align='c', a=a)
        lines = g.wrap(c, sc['titulo'], 118, 940, 'Kalam')
        for i, ln in enumerate(lines):
            nch = int(len(ln)*g.cl((t-0.4-i*0.35)/0.6)); g.font(c, 118, True, 'Kalam')
            txt(g, c, ln[:nch], 540-g.tw(c, ln)/2, 780+i*130, 118, '#F4F1E8', 'Kalam')
        yb = 780+len(lines)*130
        g.font(c, 118, True, 'Kalam'); w = max(g.tw(c, l) for l in lines)
        giz_linha(c, [(540-w/2, yb-80), (540-w/2+w*g.eout((t-1.0)/0.5), yb-86)], 8, hexrgb(g, '#F7E07A'), 0.85, 6)
        if sc.get('sub'): txt(g, c, sc['sub'], 540, yb+10, 52, '#F7E07A', 'Kalam', align='c', a=g.cl((t-1.2)/0.4))

def acabamento(g, c, t):
    nome = g.MOD['nome']
    if nome == 'neon':
        c.set_source_rgba(0, 0, 0, 0.18)
        for y in range(0, g.H, 6): c.rectangle(0, y, g.W, 2)
        c.fill()
        grad = g.cairo.RadialGradient(g.W/2, g.H/2, g.H*0.35, g.W/2, g.H/2, g.H*0.8)
        grad.add_color_stop_rgba(0, 0, 0, 0, 0); grad.add_color_stop_rgba(1, 0, 0, 0, 0.55)
        c.rectangle(0, 0, g.W, g.H); c.set_source(grad); c.fill()
    elif nome == 'blueprint':
        grad = g.cairo.RadialGradient(g.W/2, g.H/2, g.H*0.4, g.W/2, g.H/2, g.H*0.85)
        grad.add_color_stop_rgba(0, 0, 0, 0, 0); grad.add_color_stop_rgba(1, 0, 0.02, 0.08, 0.4)
        c.rectangle(0, 0, g.W, g.H); c.set_source(grad); c.fill()
    elif nome == 'giz':
        r = random.Random(int(t*6))
        for _ in range(30):
            c.arc(r.random()*g.W, r.random()*g.H, r.random()*2+0.5, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 0.18); c.fill()
