#!/usr/bin/env python3
"""Gerador de vídeos 'Estudo de Caso' – Prevenção Ativa.
Uso: python3 gerar_video.py roteiro.json saida.mp4
Requisitos: python3, pycairo (ou cairocffi), numpy, ffmpeg.
"""
import sys, json, math, os, subprocess, random, hashlib
import numpy as np
try:
    import cairo
except ImportError:
    import cairocffi as cairo

AQUI = os.path.dirname(os.path.abspath(__file__))
A = lambda n: os.path.join(AQUI, 'assets', n)
W, H, FPS = 1080, 1920, 30
F_BOLD, F_SEMI = 'Poppins', 'Poppins'

# ---------- utilidades ----------
def cl(x, a=0, b=1): return max(a, min(b, x))
def eout(u): u = cl(u); return 1-(1-u)**3
def eback(u):
    u = cl(u); c1 = 1.70158; c3 = c1+1
    return 1+c3*(u-1)**3+c1*(u-1)**2
def hexc(h, a=1):
    h = h.lstrip('#'); return tuple(int(h[i:i+2], 16)/255 for i in (0, 2, 4))+(a,)
AZUL, AMARELO, VERMELHO, VERDE, NAVY = '#2B5BA8', '#F5C518', '#D62828', '#43A047', '#14213D'
ACC = '#F5C518'; TRANS = 'slide'
def rr(c, x, y, w, h, r):
    r = min(r, h/2, w/2)
    c.new_path(); c.arc(x+w-r, y+r, r, -math.pi/2, 0); c.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    c.arc(x+r, y+h-r, r, math.pi/2, math.pi); c.arc(x+r, y+r, r, math.pi, 1.5*math.pi); c.close_path()
def font(c, size, bold=True):
    c.select_font_face(F_BOLD, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)
def tw(c, s): return c.text_extents(s).x_advance
def text(c, s, x, y, size, col, bold=True, align='l', a=1):
    font(c, size, bold); w = tw(c, s)
    if align == 'c': x -= w/2
    elif align == 'r': x -= w
    c.move_to(x, y); c.set_source_rgba(*hexc(col, a)) if isinstance(col, str) else c.set_source_rgba(*col[:3], a); c.show_text(s)
    return w
def wrap(c, s, size, maxw):
    font(c, size); words = s.split(); lines = []; cur = ''
    for w in words:
        t = (cur+' '+w).strip()
        if tw(c, t) > maxw and cur: lines.append(cur); cur = w
        else: cur = t
    if cur: lines.append(cur)
    return lines
def load_png(p):
    s = cairo.ImageSurface.create_from_png(p); return s

# ---------- cenário e personagem ----------
def fundo(c, tipo, t):
    g = cairo.LinearGradient(0, 0, 0, H)
    if tipo == 'interno':
        g.add_color_stop_rgb(0, *hexc('#EEF1F5')[:3]); g.add_color_stop_rgb(1, *hexc('#DCE2EA')[:3])
    elif tipo == 'escuro':
        g.add_color_stop_rgb(0, *hexc('#1B2A4A')[:3]); g.add_color_stop_rgb(1, *hexc('#0E1830')[:3])
    else:
        g.add_color_stop_rgb(0, *hexc('#CFE6F7')[:3]); g.add_color_stop_rgb(1, *hexc('#EAF4FB')[:3])
    c.rectangle(0, 0, W, H); c.set_source(g); c.fill()
    if tipo in ('ceu', None):
        for k, (x0, y0) in enumerate(((160, 300), (760, 220), (520, 420))):
            x = (x0+t*12*(k+1)) % (W+300)-150
            c.set_source_rgba(1, 1, 1, 0.8)
            for dx, dy, r in ((0, 0, 46), (50, -18, 56), (105, 0, 44)):
                c.arc(x+dx, y0+dy, r, 0, 2*math.pi); c.fill()
def chao(c, y=1460, cor='#9C9677'):
    c.rectangle(0, y, W, H-y); c.set_source_rgba(*hexc(cor)); c.fill()

def trabalhador(c, x, y, s=1.0, pose='normal', t=0, alerta=False, cinto=True, capacete='#FFFFFF'):
    """x,y = pés (centro). s = escala (1 = ~520 px de altura)."""
    c.save(); c.translate(x, y); c.scale(s, s)
    sw = math.sin(t*2.2)*2
    # pernas
    for dx in (-34, 6):
        rr(c, dx, -250, 30, 250, 8); c.set_source_rgba(*hexc('#1F2D4D')); c.fill()
        rr(c, dx-6, -14, 44, 18, 6); c.set_source_rgba(*hexc('#5A3A22')); c.fill()
    # tronco
    rr(c, -62, -470, 124, 230, 26); c.set_source_rgba(*hexc(AZUL)); c.fill()
    if cinto:
        c.set_source_rgba(*hexc(AMARELO)); c.set_line_width(14)
        for dx in (-34, 34):
            c.move_to(dx, -466); c.line_to(dx, -250); c.stroke()
        c.move_to(-62, -330); c.line_to(62, -330); c.stroke()
        c.move_to(-62, -262); c.line_to(62, -262); c.stroke()
    # braços
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(30); c.set_source_rgba(*hexc(AZUL))
    if pose == 'pare':
        c.move_to(-56, -440); c.line_to(-110, -390); c.line_to(-70, -300); c.stroke()
        c.move_to(56, -440); c.line_to(130, -500+sw); c.line_to(150, -600+sw); c.stroke()
        c.arc(152, -620+sw, 22, 0, 2*math.pi); c.set_source_rgba(*hexc('#D9A27A')); c.fill()
    elif pose == 'aponta':
        c.move_to(-56, -440); c.line_to(-90, -340); c.line_to(-80, -260); c.stroke()
        c.move_to(56, -440); c.line_to(160, -430+sw); c.line_to(250, -460+sw); c.stroke()
        c.arc(262, -462+sw, 18, 0, 2*math.pi); c.set_source_rgba(*hexc('#D9A27A')); c.fill()
    elif pose == 'bracos':
        for sg in (-1, 1):
            c.move_to(sg*56, -440); c.line_to(sg*120, -520+sw); c.line_to(sg*150, -600+sw); c.stroke()
    else:
        for sg in (-1, 1):
            c.move_to(sg*58, -440); c.line_to(sg*80, -340); c.line_to(sg*76, -255); c.stroke()
    # cabeça
    c.arc(0, -520, 52, 0, 2*math.pi); c.set_source_rgba(*hexc('#D9A27A')); c.fill()
    c.arc(18, -525, 6, 0, 2*math.pi); c.set_source_rgba(0.1, 0.1, 0.1, 1); c.fill()
    # capacete
    c.new_path(); c.arc(0, -548, 62, math.pi, 2*math.pi); c.close_path(); c.set_source_rgba(*hexc(capacete)); c.fill()
    rr(c, -78, -556, 156, 18, 8); c.fill()
    c.set_source_rgba(0, 0, 0, 0.12); c.set_line_width(2); rr(c, -78, -556, 156, 18, 8); c.stroke()
    c.restore()
    if alerta:
        p = (math.sin(t*6)+1)/2
        c.arc(x, y-280*s, 330*s*(1+0.06*p), 0, 2*math.pi); c.set_source_rgba(*hexc(VERMELHO, 0.25+0.3*p)); c.set_line_width(10); c.stroke()

def prop(c, nome, t, x=None):
    if nome == 'telhado':
        c.rectangle(0, 1000, W, 460); c.set_source_rgba(*hexc('#D8DDE3')); c.fill()
        c.set_source_rgba(*hexc('#B9C1CA')); c.set_line_width(4)
        for xx in range(0, W, 36): c.move_to(xx, 1000); c.line_to(xx, 1460); c.stroke()
        c.move_to(0, 1000); c.line_to(W, 760); c.line_to(W, 800); c.line_to(0, 1040); c.close_path(); c.set_source_rgba(*hexc('#9AA3AD')); c.fill()
        rr(c, 600, 1110, 420, 90, 6); c.set_source_rgba(*hexc(AZUL)); c.fill()
    elif nome == 'andaime':
        c.set_source_rgba(*hexc('#E0A800')); c.set_line_width(14)
        for xx in (620, 900):
            c.move_to(xx, 1460); c.line_to(xx, 700); c.stroke()
        for yy in (1460, 1200, 950, 700):
            c.move_to(620, yy); c.line_to(900, yy); c.stroke()
        c.set_line_width(8); c.move_to(620, 1460); c.line_to(900, 1200); c.move_to(620, 1200); c.line_to(900, 950); c.stroke()
    elif nome == 'painel':
        rr(c, 600, 820, 380, 640, 18); c.set_source_rgba(*hexc('#B8BFC8')); c.fill()
        rr(c, 630, 850, 320, 580, 10); c.set_source_rgba(*hexc('#D5DAE0')); c.fill()
        c.new_path(); c.move_to(790, 900); c.line_to(850, 1005); c.line_to(730, 1005); c.close_path(); c.set_source_rgba(*hexc(AMARELO)); c.fill()
        text(c, '!', 790, 995, 70, '#111111', align='c')
        for k in range(3):
            rr(c, 660, 1060+k*110, 260, 70, 8); c.set_source_rgba(*hexc('#8C96A3')); c.fill()
    elif nome == 'escada':
        c.set_source_rgba(*hexc('#C0C6CD')); c.set_line_width(16)
        c.move_to(680, 1460); c.line_to(780, 760); c.move_to(840, 1460); c.line_to(940, 760); c.stroke()
        c.set_line_width(10)
        for k in range(8):
            yy = 1400-k*85; f = (1460-yy)/700*100
            c.move_to(680+f, yy); c.line_to(840+f, yy); c.stroke()
    elif nome == 'maquina':
        rr(c, 560, 1080, 460, 300, 24); c.set_source_rgba(*hexc('#F2B705')); c.fill()
        rr(c, 820, 900, 170, 200, 16); c.set_source_rgba(*hexc('#E0A800')); c.fill()
        rr(c, 845, 925, 120, 100, 10); c.set_source_rgba(*hexc('#9ED0F0')); c.fill()
        for xx in (640, 940):
            c.arc(xx, 1400, 62, 0, 2*math.pi); c.set_source_rgba(*hexc('#2B2B2B')); c.fill()
            c.arc(xx, 1400, 26, 0, 2*math.pi); c.set_source_rgba(*hexc('#888888')); c.fill()
    elif nome == 'tanque':
        c.save(); c.translate(790, 1180); c.scale(1, 0.32); c.arc(0, 0, 230, 0, 2*math.pi); c.restore(); c.set_source_rgba(*hexc('#7C8794')); c.fill()
        c.rectangle(560, 1180, 460, 280); c.fill()
        c.save(); c.translate(790, 1180); c.scale(1, 0.32); c.arc(0, 0, 110, 0, 2*math.pi); c.restore(); c.set_source_rgba(*hexc('#1E1E1E')); c.fill()
    elif nome == 'quimico':
        for k, xx in enumerate((650, 850)):
            rr(c, xx-80, 1100, 160, 360, 20); c.set_source_rgba(*hexc('#1E6FB8' if k else '#2E7D32')); c.fill()
            c.save(); c.translate(xx, 1260); c.rotate(math.pi/4); c.rectangle(-55, -55, 110, 110); c.restore()
            c.set_source_rgba(1, 1, 1, 1); c.fill()
            text(c, '!', xx, 1290, 70, VERMELHO, align='c')
    elif nome == 'escavacao':
        c.rectangle(560, 1460, 460, 460); c.set_source_rgba(*hexc('#6B5A45')); c.fill()
        c.rectangle(560, 1460, 460, 30); c.set_source_rgba(*hexc('#4E4232')); c.fill()
        c.set_source_rgba(*hexc(VERMELHO)); c.set_line_width(10)
        for xx in range(560, 1030, 60): c.move_to(xx, 1440); c.line_to(xx+30, 1440); c.stroke()

# ---------- elementos de interface ----------
def topo(c, nr):
    font(c, 26); w = tw(c, nr)+44
    rr(c, 30, 38, w, 46, 23); c.set_source_rgba(*hexc(NAVY, 0.92)); c.fill()
    text(c, nr, 52, 70, 26, '#FFFFFF')
    rr(c, 700, 38, 350, 46, 23); c.set_source_rgba(1, 1, 1, 0.95); c.fill()
    lg = LOGO
    c.save(); c.translate(712, 43); c.scale(36/lg.get_width(), 36/lg.get_height()); c.set_source_surface(lg, 0, 0); c.paint(); c.restore()
    text(c, 'Prevenção Ativa', 760, 70, 26, NAVY)
def faixa(c, s, cx, y, cor, size, u):
    if u <= 0: return
    font(c, size); w = tw(c, s)+70; h = size*1.55
    sc = 0.6+0.4*eback(u)
    c.save(); c.translate(cx, y); c.scale(sc, sc); c.translate(-cx, -y)
    rr(c, cx-w/2, y-h/2, w, h, h/2); c.set_source_rgba(*hexc(cor, cl(u*2))); c.fill()
    text(c, s, cx, y+size*0.36, size, '#FFFFFF', align='c', a=cl(u*2))
    c.restore()
def legenda(c, s, destaques, t0, dur, t):
    """texto embaixo, palavra a palavra, destaques em amarelo."""
    if t < t0: return
    size = 58; lines = wrap(c, s, size, 900); words = s.split()
    n = len(words); k_show = int(cl((t-t0)/max(0.3, dur*0.75))*n+0.999)
    dest = set(d.lower() for d in destaques)
    y0 = 1640-(len(lines)-1)*72/2; idx = 0
    for li, line in enumerate(lines):
        ws = line.split(); font(c, size)
        total = tw(c, line); x = 540-total/2
        for w in ws:
            word_w = tw(c, w+' ')
            if idx < k_show:
                key = w.strip('.,!?:;').lower() in dest
                c.move_to(x, y0+li*72); c.text_path(w)
                c.set_source_rgba(0.08, 0.08, 0.12, 0.95); c.set_line_width(9); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
                c.set_source_rgba(*hexc(ACC if key else '#FFFFFF')); c.fill()
            x += word_w; idx += 1

# ---------- tipos de cena ----------
def cena_personagem(c, sc, t, d):
    fundo(c, sc.get('fundo', 'ceu'), t)
    if sc.get('prop'): prop(c, sc['prop'], t)
    chao(c)
    xin = 330-(1-eout(t/0.6))*500
    trabalhador(c, xin, 1460, 1.0, sc.get('pose', 'normal'), t, alerta=sc.get('alerta', False), cinto=sc.get('cinto', True))
    if sc.get('etiqueta'):
        u = eout((t-0.5)/0.4); rr(c, 380, 560, 0, 0, 1)
        faixa(c, sc['etiqueta'], 520, 600, NAVY, 40, u)
def cena_lista(c, sc, t, d):
    fundo(c, 'interno', t)
    faixa(c, sc['titulo'], 540, 330, VERMELHO if sc.get('modo') == 'x' else VERDE, 50, eout(t/0.4))
    itens = sc['itens']; gap = min(150, 900/len(itens))
    for k, it in enumerate(itens):
        u = eout((t-0.35-k*0.35)/0.35)
        if u <= 0: continue
        y = 520+k*gap; x = 160+(1-u)*80
        rr(c, x-40, y-62, 860, 104, 30); c.set_source_rgba(1, 1, 1, 0.95*u); c.fill()
        text(c, it, x, y+6, 46, NAVY, a=u)
        cx = x+760; c.arc(cx, y-10, 34, 0, 2*math.pi)
        c.set_source_rgba(*hexc(VERMELHO if sc.get('modo') == 'x' else VERDE, u)); c.fill()
        c.set_source_rgba(1, 1, 1, u); c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND)
        if sc.get('modo') == 'x':
            c.move_to(cx-13, y-23); c.line_to(cx+13, y+3); c.move_to(cx+13, y-23); c.line_to(cx-13, y+3); c.stroke()
        else:
            c.move_to(cx-15, y-10); c.line_to(cx-4, y+2); c.line_to(cx+16, y-24); c.stroke()
def cena_checklist(c, sc, t, d):
    fundo(c, sc.get('fundo', 'ceu'), t); chao(c, 1460, '#8E959D')
    trabalhador(c, 540, 1460, 0.85, 'normal', t)
    u = eout(t/0.4); itens = sc['itens']; h = 140+len(itens)*80
    rr(c, 80, 150, 920, h, 30); c.set_source_rgba(*hexc(NAVY, 0.95*u)); c.fill()
    text(c, sc['titulo'], 540, 230, 46, ACC, align='c', a=u)
    for k, it in enumerate(itens):
        v = cl((t-0.6-k*0.55)/0.3); y = 310+k*80
        c.arc(150, y-14, 22, 0, 2*math.pi); c.set_source_rgba(*hexc(VERDE if v > 0 else '#5A6478', u)); c.fill()
        if v > 0:
            c.set_source_rgba(1, 1, 1, v); c.set_line_width(6); c.move_to(140, y-14); c.line_to(148, y-6); c.line_to(162, y-24); c.stroke()
        text(c, it, 195, y, 38, '#FFFFFF' if v > 0 else '#8E98AB', a=u)
def cena_barras(c, sc, t, d):
    fundo(c, sc.get('fundo', 'ceu'), t); chao(c)
    trabalhador(c, 540, 1460, 0.9, sc.get('pose', 'normal'), t, alerta=True)
    u = eout(t/0.4); bs = sc['barras']; h = 120+len(bs)*120
    rr(c, 60, 140, 960, h, 26); c.set_source_rgba(*hexc(NAVY, 0.95*u)); c.fill()
    text(c, sc.get('titulo', ''), 100, 205, 38, '#FFFFFF', a=u)
    mx = max(b['valor'] for b in bs)
    for k, b in enumerate(bs):
        v = eout((t-0.5-k*0.5)/0.8); y = 250+k*120
        text(c, b['rotulo'], 100, y+30, 34, '#DDE3EE', a=u)
        rr(c, 100, y+50, 760*(b['valor']/mx)*v+8, 36, 18); c.set_source_rgba(*hexc(b.get('cor', VERMELHO), u)); c.fill()
        text(c, b.get('texto', ''), 1000, y+80, 34, b.get('cor', VERMELHO), align='r', a=v)
def cena_numero(c, sc, t, d):
    fundo(c, 'escuro', t)
    u = eback((t-0.1)/0.5)
    c.save(); c.translate(540, 820); c.scale(max(0.01, u), max(0.01, u))
    text(c, sc['valor'], 0, 90, 260, ACC, align='c'); c.restore()
    for k, ln in enumerate(wrap(c, sc['texto'], 52, 900)):
        text(c, ln, 540, 1060+k*70, 52, '#FFFFFF', align='c', a=cl((t-0.6)/0.4))
def cena_norma(c, sc, t, d):
    fundo(c, 'interno', t)
    u = eout(t/0.45)
    rr(c, 80, 420, 920, 760, 36); c.set_source_rgba(1, 1, 1, u); c.fill()
    rr(c, 80, 420, 920, 150, 36); c.set_source_rgba(*hexc(AZUL, u)); c.fill(); c.rectangle(80, 500, 920, 70); c.fill()
    text(c, sc['norma'], 540, 520, 64, '#FFFFFF', align='c', a=u)
    for k, ln in enumerate(wrap(c, sc['texto'], 46, 820)):
        text(c, ln, 130, 660+k*66, 46, NAVY, a=cl((t-0.4-k*0.15)/0.3))
def cena_abertura(c, sc, t, d):
    fundo(c, 'escuro', t)
    faixa(c, 'ESTUDO DE CASO', 540, 560, VERMELHO, 46, eout(t/0.4))
    for k, ln in enumerate(wrap(c, sc['titulo'], 96, 940)):
        u = eout((t-0.3-k*0.15)/0.5)
        text(c, ln, 540, 760+k*118+(1-u)*40, 96, '#FFFFFF', align='c', a=u)
    if sc.get('sub'):
        for k, ln in enumerate(wrap(c, sc['sub'], 46, 900)):
            text(c, ln, 540, 1180+k*62, 46, ACC, align='c', a=cl((t-0.9)/0.4))
TIPOS = {'abertura': cena_abertura, 'personagem': cena_personagem, 'lista': cena_lista, 'checklist': cena_checklist,
         'barras': cena_barras, 'numero': cena_numero, 'norma': cena_norma}
def fechamento(c, fc, t, d):
    fundo(c, 'escuro', t)
    u = eout(t/0.5); im = NELSI; sw, sh = im.get_width(), im.get_height(); k = 560/sw
    c.save(); c.translate(540-280, 300+(1-u)*60); c.scale(k, k); c.set_source_surface(im, 0, 0); c.paint_with_alpha(u); c.restore()
    y = 300+sh*k+110
    for i, ln in enumerate(wrap(c, fc['frase'], 54, 900)):
        text(c, ln, 540, y+i*70, 54, '#FFFFFF', align='c', a=cl((t-0.4)/0.4))
    y += 70*len(wrap(c, fc['frase'], 54, 900))
    for i, ln in enumerate(wrap(c, fc['destaque'], 58, 900)):
        text(c, ln, 540, y+i*74, 58, ACC, align='c', a=cl((t-0.7)/0.4))
    y += 74*len(wrap(c, fc['destaque'], 58, 900))+40
    text(c, 'Nelsi · Técnico em Segurança do Trabalho', 540, y, 34, '#C9D1E0', bold=False, align='c', a=cl((t-1)/0.4))
    text(c, 'Prevenção Ativa Treinamentos', 540, y+48, 36, '#FFFFFF', align='c', a=cl((t-1)/0.4))

# ---------- música original (muda a cada roteiro) ----------
def musica(dur, seed, path, cortes=()):
    from scipy.signal import butter, lfilter
    rng = np.random.default_rng(seed); sr = 44100; N = int(sr*dur); out = np.zeros((N, 2))
    bpm = rng.choice([96, 104, 112, 120]); beat = 60/bpm
    base = int(rng.choice([57, 60, 62, 64, 55]))
    modo = rng.choice(['maior', 'menor'])
    esc = [0, 2, 4, 5, 7, 9, 11] if modo == 'maior' else [0, 2, 3, 5, 7, 8, 10]
    prog = [[0, 4, 5, 3], [0, 5, 3, 4], [5, 3, 0, 4]][rng.integers(3)]
    f = lambda m: 440*2**((m-69)/12)
    def add(sig, t0, g=1, pan=0.5):
        i = int(t0*sr); j = min(N, i+len(sig))
        if i < N: out[i:j, 0] += sig[:j-i]*g*(1-pan); out[i:j, 1] += sig[:j-i]*g*pan
    def tone(m, d, kind):
        tt = np.arange(int(sr*d))/sr
        if kind == 'pad':
            s = sum(np.sin(2*np.pi*f(m)*(1+det)*tt) for det in (-0.003, 0, 0.003))/3
            return s*np.minimum(1, tt/0.3)*np.minimum(1, (d-tt)/0.3)*0.10
        if kind == 'pluck': return np.sin(2*np.pi*f(m)*tt+np.sin(2*np.pi*f(m)*2*tt)*np.exp(-tt*8))*np.exp(-tt*5)*0.20
        if kind == 'bass': return np.sin(2*np.pi*f(m)*tt)*np.exp(-tt*3)*0.30
    def kick(): tt = np.arange(int(sr*0.25))/sr; return np.sin(2*np.pi*(90-50*tt/0.25)*tt)*np.exp(-tt*18)*0.5
    def hat():
        n = rng.standard_normal(int(sr*0.05)); b, a = butter(2, 7000/(sr/2), 'high'); tt = np.arange(len(n))/sr
        return lfilter(b, a, n)*np.exp(-tt*80)*0.10
    t = 0; k = 0; bar = 4*beat
    while t < dur:
        g = esc[prog[k % 4] % 7]; triad = [base+g, base+esc[(prog[k % 4]+2) % 7]+(12 if (prog[k % 4]+2) >= 7 else 0), base+esc[(prog[k % 4]+4) % 7]+(12 if (prog[k % 4]+4) >= 7 else 0)]
        for m in triad: add(tone(m, bar, 'pad'), t)
        for b in range(4):
            add(tone(base+g-12, beat*0.9, 'bass'), t+b*beat)
            add(kick(), t+b*beat, 0.9)
            add(hat(), t+b*beat+beat/2, 1, 0.6)
        if k >= 1:
            for b in range(8):
                if rng.random() < 0.7:
                    m = base+12+esc[rng.integers(7)]; add(tone(m, beat*1.2, 'pluck'), t+b*beat/2, 1, 0.3+0.4*rng.random())
        t += bar; k += 1
    out /= np.abs(out).max()*1.25
    for tc in cortes:
        n = int(sr*0.45); tt = np.arange(n)/sr; nz = rng.standard_normal(n)
        b, a = butter(2, [800/(sr/2), 6000/(sr/2)], 'band'); w = lfilter(b, a, nz)*np.sin(np.pi*tt/0.45)**2*0.35
        i = int((tc-0.3)*sr)
        if 0 <= i and i+n < N: out[i:i+n, 0] += w; out[i:i+n, 1] += w
    fi = int(sr*0.8); out[:fi] *= np.linspace(0, 1, fi)[:, None]; fo = int(sr*1.5); out[-fo:] *= np.linspace(1, 0, fo)[:, None]
    import wave
    data = (out*32767).astype(np.int16)
    with wave.open(path, 'wb') as wv:
        wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(sr); wv.writeframes(data.tobytes())

# ---------- montagem ----------
def render(rot, saida):
    global LOGO, NELSI, ACC, TRANS, NAVY
    hs = int(hashlib.md5(rot['titulo'].encode()).hexdigest()[:8], 16)
    ACC = ['#F5C518', '#FF8A1F', '#22D3EE', '#A3E635', '#FF5C8A'][hs % 5]
    TRANS = ['slide', 'sobe', 'zoom'][(hs // 5) % 3]
    NAVY = ['#14213D', '#1A1F3A', '#0F2A33', '#231A3A'][(hs // 15) % 4]
    LOGO = load_png(A('logo.png')); NELSI = load_png(A('nelsi_card.png'))
    cenas = rot['cenas']; T = 0.35
    tl = []; t = 0
    for sc in cenas:
        d = float(sc.get('duracao', 4.5)); tl.append((t, d, sc)); t += d
    dfc = 4.5; tl.append((t, dfc, {'tipo': '_fim'})); total = t+dfc
    tmp = saida+'.parte.mp4'; wav = saida+'.wav'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    prev = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    nfr = int(total*FPS)
    def draw_scene(cc, item, lt):
        t0, d, sc = item
        if sc['tipo'] == '_fim': fechamento(cc, rot['fechamento'], lt, d); return
        TIPOS[sc['tipo']](cc, sc, lt, d)
        if sc['tipo'] != 'abertura': topo(cc, rot['nr'])
        if sc.get('legenda'): legenda(cc, sc['legenda'], sc.get('destaques', []), 0.25, d-0.5, lt)
    for i in range(nfr):
        tt = i/FPS
        j = max(k for k in range(len(tl)) if tl[k][0] <= tt)
        c = cairo.Context(surf); c.set_operator(cairo.OPERATOR_SOURCE); c.set_source_rgb(1, 1, 1); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
        draw_scene(c, tl[j], tt-tl[j][0])
        lt = tt-tl[j][0]
        if j > 0 and lt < T:   # transição: deslize + fade da cena anterior
            pc = cairo.Context(prev); pc.set_operator(cairo.OPERATOR_SOURCE); pc.set_source_rgb(1, 1, 1); pc.paint(); pc.set_operator(cairo.OPERATOR_OVER)
            draw_scene(pc, tl[j-1], tl[j-1][1]-0.001)
            u = eout(lt/T)
            c.save()
            if TRANS == 'slide': c.set_source_surface(prev, -u*W*0.25, 0)
            elif TRANS == 'sobe': c.set_source_surface(prev, 0, -u*H*0.15)
            else:
                k = 1+0.25*u; c.translate(W/2, H/2); c.scale(k, k); c.translate(-W/2, -H/2); c.set_source_surface(prev, 0, 0)
            c.paint_with_alpha(1-u); c.restore()
        surf.flush(); p.stdin.write(bytes(surf.get_data()))
    p.stdin.close(); p.wait()
    seed = int(hashlib.md5(rot['titulo'].encode()).hexdigest()[:8], 16)
    musica(total, seed, wav, [x[0] for x in tl[1:]])
    CP = "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:text='© NELSIVAN - TsT/Eng. Seg':fontsize=28:fontcolor=white@0.7:borderw=2:bordercolor=black@0.5:x=w-tw-27:y=h-th-33"
    fc = (f"[0:v]{CP},fps=30,format=yuv420p,setsar=1[a];[2:v]scale=1080:1920:flags=lanczos,fps=30,format=yuv420p,setsar=1,{CP}[b];"
          f"[a][b]xfade=transition=fadeblack:duration=0.5:offset={total-0.5:.2f}[v];"
          f"[1:a]volume=0.85[m];[2:a]aresample=44100,volume=0.9[vm];[m][vm]acrossfade=d=0.5,loudnorm=I=-14:TP=-1.5[au]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', wav, '-i', A('vinheta.mp4'), '-filter_complex', fc, '-map', '[v]', '-map', '[au]',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', saida], check=True)
    os.remove(tmp); os.remove(wav)

if __name__ == '__main__':
    rot = json.load(open(sys.argv[1], encoding='utf-8'))
    render(rot, sys.argv[2])
    print('ok', sys.argv[2])
