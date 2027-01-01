#!/usr/bin/env python3
"""Gerador de vídeos 'Estudo de Caso' – Prevenção Ativa.
Uso: python3 gerar_video.py roteiro.json saida.mp4
Requisitos: python3, pycairo (ou cairocffi), numpy, scipy, ffmpeg.

Cada vídeo tem:
  - um ESTILO visual (roteiro["estilo"]): hq, blueprint, neon ou giz (estilos.py); os modelos antigos (campo "modelo") ainda funcionam;
  - um CENÁRIO próprio do caso (roteiro["cenario"] = "cenarios/<id>.py"), que desenha
    o local, os equipamentos e o personagem de cada quadro. Esse cenário aparece em
    TODAS as cenas (nítido nas cenas do caso, desfocado por trás de listas, norma,
    abertura e fechamento). Não há fundo genérico.
"""
import sys, json, math, os, subprocess, random, hashlib, importlib.util
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trilhas, estilos
estilos.instalar_fontes(os.path.dirname(os.path.abspath(__file__)))
try:
    import cairo
except ImportError:
    import cairocffi as cairo

AQUI = os.path.dirname(os.path.abspath(__file__))
A = lambda n: os.path.join(AQUI, 'assets', n)
W, H, FPS = 1080, 1920, 30
F_BOLD = 'Poppins'

# ---------- utilidades ----------
def cl(x, a=0, b=1): return max(a, min(b, x))
def eout(u): u = cl(u); return 1-(1-u)**3
def einout(u): u = cl(u); return 3*u*u-2*u*u*u
def eback(u):
    u = cl(u); c1 = 1.70158; c3 = c1+1
    return 1+c3*(u-1)**3+c1*(u-1)**2
def hexc(h, a=1):
    h = h.lstrip('#'); return tuple(int(h[i:i+2], 16)/255 for i in (0, 2, 4))+(a,)
AZUL, AMARELO, VERMELHO, VERDE, NAVY = '#2B5BA8', '#F5C518', '#D62828', '#43A047', '#14213D'
PELE = '#D9A27A'
ACC = '#F5C518'
def rr(c, x, y, w, h, r):
    r = max(0, min(r, h/2, w/2))
    c.new_path(); c.arc(x+w-r, y+r, r, -math.pi/2, 0); c.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    c.arc(x+r, y+h-r, r, math.pi/2, math.pi); c.arc(x+r, y+r, r, math.pi, 1.5*math.pi); c.close_path()
def font(c, size, bold=True, fam=None):
    c.select_font_face(fam or F_BOLD, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if (bold and fam not in estilos.SO_REGULAR) else cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)
def tw(c, s): return c.text_extents(s).x_advance
def src(c, col, a=1):
    if isinstance(col, str): c.set_source_rgba(*hexc(col, a))
    else: c.set_source_rgba(col[0], col[1], col[2], a)
def text(c, s, x, y, size, col, bold=True, align='l', a=1, fam=None):
    if fam == 'Orbitron': s = s.replace('·', '-').replace('º', 'o')
    font(c, size, bold, fam); w = tw(c, s)
    if align == 'c': x -= w/2
    elif align == 'r': x -= w
    c.move_to(x, y); src(c, col, a); c.show_text(s)
    return w
def wrap(c, s, size, maxw, fam=None):
    font(c, size, True, fam); words = s.split(); lines = []; cur = ''
    for w in words:
        t = (cur+' '+w).strip()
        if tw(c, t) > maxw and cur: lines.append(cur); cur = w
        else: cur = t
    if cur: lines.append(cur)
    return lines
def load_png(p): return cairo.ImageSurface.create_from_png(p)

# ---------- modelos visuais ----------
MODELOS = {
    'plantao': dict(fonte='Poppins', titulo='Poppins', mono='Poppins', card='#FFFFFF', card_txt='#14213D', head='#2B5BA8', head_txt='#FFFFFF',
                    painel='#14213D', painel_txt='#FFFFFF', mau='#D62828', bom='#43A047', veu='#0E1830', destaque=None, papel=None),
    'dossie':  dict(fonte='Poppins', titulo='DejaVu Sans Mono', mono='DejaVu Sans Mono', card='#F4EEDF', card_txt='#2A2622', head='#8E1B14', head_txt='#F4EEDF',
                    painel='#F4EEDF', painel_txt='#2A2622', mau='#B3261E', bom='#2E7D32', veu='#1E1A16', destaque='#F2C230', papel='#F4EEDF'),
    'cinema':  dict(fonte='Inter', titulo='Anton', mono='Inter', card='#10141C', card_txt='#FFFFFF', head='#10141C', head_txt=None,
                    painel='#10141C', painel_txt='#FFFFFF', mau='#E5484D', bom='#30A46C', veu='#05070A', destaque=None, papel=None),
    'manchete': dict(fonte='Inter', titulo='Anton', mono='Inter', card='#FFFFFF', card_txt='#111111', head='#C8102E', head_txt='#FFFFFF',
                     painel='#FFFFFF', painel_txt='#111111', mau='#C8102E', bom='#1B7F3B', veu='#111111', destaque='#C8102E', papel=None),
}
MODELOS.update(estilos.MODELOS)
MOD = dict(MODELOS['plantao'], nome='plantao')

# ---------- personagem ----------
def trabalhador(c, x, y, s=1.0, pose='normal', t=0, alerta=False, cinto=True, capacete='#FFFFFF',
                uniforme=None, calca='#1F2D4D', colete=None, ang=0, olhar=1):
    """x,y = pés (centro). s = escala (1 = ~610 px até o topo do capacete).
    cinto = cinto tipo paraquedista (amarelo). colete = cor do colete refletivo (ou None).
    ang = rotação do corpo em radianos (queda). olhar = 1 (direita) ou -1 (esquerda)."""
    uniforme = uniforme or AZUL
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s*olhar, s)
    sw = math.sin(t*2.2)*2
    for dx in (-34, 6):
        rr(c, dx, -250, 30, 250, 8); src(c, calca); c.fill()
        c.rectangle(dx, -120, 30, 12); c.set_source_rgba(0.85, 0.87, 0.9, 0.9); c.fill()
        rr(c, dx-6, -14, 44, 18, 6); src(c, '#3A2A1C'); c.fill()
    rr(c, -62, -470, 124, 230, 26); src(c, uniforme); c.fill()
    if colete:
        rr(c, -60, -462, 120, 200, 20); src(c, colete); c.fill()
        c.rectangle(-60, -360, 120, 14); c.rectangle(-60, -318, 120, 14); c.set_source_rgba(0.86, 0.88, 0.9, 1); c.fill()
        c.rectangle(-8, -462, 16, 200); src(c, uniforme); c.fill()
    if cinto:
        src(c, AMARELO); c.set_line_width(14)
        for dx in (-34, 34):
            c.move_to(dx, -466); c.line_to(dx, -250); c.stroke()
        c.move_to(-62, -330); c.line_to(62, -330); c.stroke()
        c.move_to(-62, -262); c.line_to(62, -262); c.stroke()
        c.arc(0, -430, 12, 0, 2*math.pi); src(c, '#9AA3AD'); c.fill()  # argola dorsal
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(30); src(c, uniforme)
    if pose == 'pare':
        c.move_to(-56, -440); c.line_to(-110, -390); c.line_to(-70, -300); c.stroke()
        c.move_to(56, -440); c.line_to(130, -500+sw); c.line_to(150, -600+sw); c.stroke()
        c.arc(152, -620+sw, 22, 0, 2*math.pi); src(c, PELE); c.fill()
    elif pose == 'aponta':
        c.move_to(-56, -440); c.line_to(-90, -340); c.line_to(-80, -260); c.stroke()
        c.move_to(56, -440); c.line_to(160, -430+sw); c.line_to(250, -460+sw); c.stroke()
        c.arc(262, -462+sw, 18, 0, 2*math.pi); src(c, PELE); c.fill()
    elif pose == 'puxa':
        c.move_to(-56, -440); c.line_to(40, -380+sw); c.line_to(150, -360+sw); c.stroke()
        c.move_to(56, -440); c.line_to(150, -400+sw); c.line_to(220, -330+sw); c.stroke()
        for hx, hy in ((160, -360+sw), (228, -326+sw)):
            c.arc(hx, hy, 18, 0, 2*math.pi); src(c, PELE); c.fill()
        src(c, uniforme)
    elif pose == 'bracos':
        for sg in (-1, 1):
            c.move_to(sg*56, -440); c.line_to(sg*120, -520+sw); c.line_to(sg*150, -600+sw); c.stroke()
    else:
        for sg in (-1, 1):
            c.move_to(sg*58, -440); c.line_to(sg*80, -340); c.line_to(sg*76, -255); c.stroke()
    c.arc(0, -520, 52, 0, 2*math.pi); src(c, PELE); c.fill()
    c.arc(18, -525, 6, 0, 2*math.pi); c.set_source_rgba(0.1, 0.1, 0.1, 1); c.fill()
    c.new_path(); c.arc(0, -548, 62, math.pi, 2*math.pi); c.close_path(); src(c, capacete); c.fill()
    rr(c, -78, -556, 156, 18, 8); c.fill()
    c.set_source_rgba(0, 0, 0, 0.12); c.set_line_width(2); rr(c, -78, -556, 156, 18, 8); c.stroke()
    c.move_to(-40, -510); c.line_to(-30, -470); c.set_source_rgba(0.2, 0.2, 0.2, 0.6); c.set_line_width(3); c.stroke()  # jugular
    c.restore()
    if alerta:
        p = (math.sin(t*6)+1)/2
        c.arc(x, y-280*s, 330*s*(1+0.06*p), 0, 2*math.pi); src(c, VERMELHO, 0.25+0.3*p); c.set_line_width(10); c.stroke()

# ---------- cenário do caso ----------
CEN = None
def carregar_cenario(path):
    spec = importlib.util.spec_from_file_location('cenario_caso', path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def palco(c, t, quadro, desfoque=False, veu=0.0):
    """Desenha o cenário do caso no quadro pedido. desfoque/veu = versão de fundo para cartões."""
    if MOD['nome'] in estilos.NOMES: return estilos.palco(G, c, t, quadro, desfoque, veu)
    if desfoque:
        k = 6; small = cairo.ImageSurface(cairo.FORMAT_ARGB32, W//k, H//k); sc_ = cairo.Context(small)
        sc_.scale(1/k, 1/k); CEN.desenhar(sc_, t, quadro, G); small.flush()
        c.save(); c.scale(k, k); c.set_source_surface(small, 0, 0); c.get_source().set_filter(cairo.FILTER_BILINEAR); c.paint(); c.restore()
    else:
        CEN.desenhar(c, t, quadro, G)
    if veu > 0:
        c.rectangle(0, 0, W, H); src(c, MOD['veu'], veu); c.fill()

# ---------- elementos de interface ----------
def faixa(c, s, cx, y, cor, size, u, treme=0, fam=None, txt='#FFFFFF', raio=None):
    if u <= 0: return
    font(c, size, True, fam); w = tw(c, s)+70; h = size*1.55
    r = h/2 if raio is None else raio
    sc = 0.6+0.4*eback(u)
    c.save(); c.translate(cx+treme, y); c.rotate(treme*0.004); c.scale(sc, sc); c.translate(-cx, -y)
    rr(c, cx-w/2+6, y-h/2+8, w, h, r); c.set_source_rgba(0, 0, 0, 0.22*cl(u*2)); c.fill()
    rr(c, cx-w/2, y-h/2, w, h, r); src(c, cor, cl(u*2)); c.fill()
    text(c, s, cx, y+size*0.36, size, txt, align='c', a=cl(u*2), fam=fam)
    c.restore()
def carimbo(c, s, cx, cy, size, cor, u, ang=-0.12):
    """carimbo de tinta que 'bate' na tela (modelo dossiê)."""
    if u <= 0: return
    sc = 1+1.2*(1-eout(u)); a = cl(u*3)
    font(c, size, True, MOD['mono']); w = tw(c, s)+50; h = size*1.6
    c.save(); c.translate(cx, cy); c.rotate(ang); c.scale(sc, sc)
    rr(c, -w/2, -h/2, w, h, 10); src(c, cor, 0.9*a); c.set_line_width(7); c.stroke()
    rr(c, -w/2+10, -h/2+10, w-20, h-20, 6); src(c, cor, 0.5*a); c.set_line_width(2); c.stroke()
    text(c, s, 0, size*0.36, size, cor, align='c', a=0.9*a, fam=MOD['mono'])
    c.restore()
def brilho(c, x, y, w, h, p):
    if not 0 < p < 1: return
    c.save(); c.rectangle(x, y, w, h); c.clip()
    xx = x-200+(w+400)*p
    g = cairo.LinearGradient(xx-120, 0, xx+120, 0)
    g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(0.5, 1, 1, 1, 0.55); g.add_color_stop_rgba(1, 1, 1, 1, 0)
    c.set_source(g); c.paint(); c.restore()
def particulas(c, t, cor='#FFFFFF', n=26, seed=3):
    r = random.Random(seed)
    for i in range(n):
        x0 = r.random()*W; sp = 20+r.random()*50; ph = r.random()*H
        y = (ph-t*sp) % H; x = x0+math.sin(t*0.8+i)*20; rad = 2+r.random()*4
        c.arc(x, y, rad, 0, 2*math.pi); src(c, cor, 0.10+0.15*r.random()); c.fill()
def faixas_risco(c, t, y, a=0.9):
    c.save(); c.rectangle(0, y, W, 26); c.clip()
    src(c, ACC, a); c.paint(); src(c, '#111111', a)
    off = (t*120) % 60
    for x in range(-60, W+60, 60):
        c.move_to(x+off, y+26); c.line_to(x+off+30, y); c.line_to(x+off+56, y); c.line_to(x+off+26, y+26); c.close_path(); c.fill()
    c.restore()
def logo_pill(c, x, y, cor_fundo=(1, 1, 1), cor_txt=None, a=0.95):
    font(c, 26, True, MOD['fonte']); w = tw(c, 'Prevenção Ativa')+72
    rr(c, x-w, y, w, 46, 23); c.set_source_rgba(*cor_fundo, a); c.fill()
    lg = LOGO
    c.save(); c.translate(x-w+12, y+5); c.scale(36/lg.get_width(), 36/lg.get_height()); c.set_source_surface(lg, 0, 0); c.paint(); c.restore()
    text(c, 'Prevenção Ativa', x-w+58, y+32, 26, cor_txt or NAVY, fam=MOD['fonte'])

def topo(c, rot, t=1):
    nr = rot['nr']; u = eout(t/0.4); m = MOD['nome']
    if m in estilos.NOMES: return estilos.topo(G, c, rot, t)
    if m == 'plantao':
        font(c, 26); w = tw(c, nr)+44
        c.save(); c.translate(-(1-u)*300, 0)
        rr(c, 30, 38, w, 46, 23); src(c, NAVY, 0.92); c.fill()
        c.arc(30+w-16, 61, 5, 0, 2*math.pi); src(c, ACC, 0.5+0.5*math.sin(t*5)); c.fill()
        text(c, nr, 52, 70, 26, '#FFFFFF'); c.restore()
        c.save(); c.translate((1-u)*400, 0); logo_pill(c, 1050, 38); c.restore()
    elif m == 'dossie':
        s = f"CASO Nº {rot.get('id', '')} · {nr}"
        font(c, 26, True, MOD['mono']); w = tw(c, s)+40
        c.save(); c.translate(-(1-u)*500, 0); c.translate(34, 34); c.rotate(-0.015)
        c.rectangle(4, 6, w, 52); c.set_source_rgba(0, 0, 0, 0.25); c.fill()
        c.rectangle(0, 0, w, 52); src(c, MOD['papel']); c.fill()
        c.rectangle(0, 0, 10, 52); src(c, MOD['mau']); c.fill()
        text(c, s, 26, 35, 26, MOD['card_txt'], fam=MOD['mono']); c.restore()
        c.save(); c.translate((1-u)*400, 0); logo_pill(c, 1050, 40, hexc(MOD['papel'])[:3], MOD['card_txt']); c.restore()
    elif m == 'cinema':
        a = cl(t/0.6)
        text(c, nr.upper(), 44, 92, 24, '#FFFFFF', a=0.85*a, fam='Inter')
        c.rectangle(44, 104, 60*eout(t/0.6), 3); src(c, ACC, a); c.fill()
        c.save(); logo_pill(c, 1040, 58, (1, 1, 1), NAVY, 0.9*a); c.restore()
    elif m == 'manchete':
        c.save(); c.translate(0, -(1-u)*130)
        c.rectangle(0, 0, W, 112); src(c, MOD['head']); c.fill()
        c.rectangle(0, 112, W, 8); c.set_source_rgba(0, 0, 0, 0.85); c.fill()
        text(c, 'ESTUDO DE CASO', 36, 72, 40, '#FFFFFF', fam='Anton')
        font(c, 40, True, 'Anton'); x = 36+tw(c, 'ESTUDO DE CASO')+20
        c.rectangle(x, 34, 4, 48); c.set_source_rgba(1, 1, 1, 0.8); c.fill()
        text(c, nr.split('·')[0].strip(), x+20, 72, 34, '#FFFFFF', fam='Inter')
        logo_pill(c, 1050, 33)
        c.restore()

def legenda(c, s, destaques, t0, dur, t):
    if t < t0: return
    m = MOD['nome']; dest = set(d.lower() for d in destaques)
    if m in estilos.NOMES: return estilos.legenda(G, c, s, destaques, t0, dur, t)
    eh = lambda w: w.strip('.,!?:;"').lower() in dest
    if m == 'plantao':
        size = 60; lines = wrap(c, s, size, 900); words = s.split()
        n = len(words); dt = max(0.12, dur*0.75/n)
        y0 = 1640-(len(lines)-1)*76/2; idx = 0
        font(c, size); space = tw(c, ' ')+14
        for li, line in enumerate(lines):
            ws = line.split(); font(c, size)
            total = tw(c, line)+14*(len(ws)-1); x = 540-total/2; y = y0+li*76
            for w in ws:
                ww = tw(c, w); age = t-(t0+idx*dt)
                if age >= 0:
                    atual = age < dt
                    sc = max(0.6, 1+0.45*(1-eback(age/0.22)) if age < 0.22 else 1)
                    c.save(); cx = x+ww/2; cy = y-size*0.35
                    c.translate(cx, cy); c.scale(sc, sc); c.translate(-cx, -cy)
                    if atual:
                        rr(c, x-8, y-size*0.9, ww+16, size*1.18, 14); src(c, ACC, 0.95); c.fill()
                    c.move_to(x, y); c.text_path(w); c.set_line_join(cairo.LINE_JOIN_ROUND)
                    if atual: src(c, NAVY); c.fill()
                    else:
                        c.set_source_rgba(0.06, 0.06, 0.1, 0.95); c.set_line_width(10); c.stroke_preserve()
                        src(c, ACC if eh(w) else '#FFFFFF'); c.fill()
                    c.restore()
                x += ww+space; idx += 1
    elif m == 'dossie':
        fam = MOD['mono']; size = 50; lines = wrap(c, s, size, 860, fam)
        h = len(lines)*68+56; y0 = 1700-h/2
        u = eout((t-t0)/0.3)
        c.save(); c.translate(0, (1-u)*80); c.translate(540, y0+h/2); c.rotate(-0.012); c.translate(-540, -(y0+h/2))
        c.rectangle(66, y0+8, 948, h); c.set_source_rgba(0, 0, 0, 0.3*u); c.fill()
        c.rectangle(60, y0, 948, h); src(c, MOD['papel'], u); c.fill()
        for k in range(len(lines)):
            c.rectangle(80, y0+58+k*68+14, 908, 2); src(c, '#B9AE98', 0.6*u); c.fill()
        nch = int(len(s)*cl((t-t0-0.15)/(dur*0.35))); cnt = 0
        for k, ln in enumerate(lines):
            y = y0+70+k*68; x = 540-tw(c, ln)/2 if False else 100
            font(c, size, True, fam); x = 540-tw(c, ln)/2
            vis = ln[:max(0, nch-cnt)]
            for w in ln.split(' '):
                ww = tw(c, w)
                if eh(w) and len(vis) >= ln.find(w)+len(w) and ln.find(w) >= 0:
                    c.rectangle(x-4, y-size*0.78, ww+8, size*0.95); src(c, MOD['destaque'], 0.85); c.fill()
                x += ww+tw(c, ' ')
            x = 540-tw(c, ln)/2
            if vis: text(c, vis, x, y, size, MOD['card_txt'], fam=fam)
            if 0 <= nch-cnt < len(ln) and int(t*3) % 2 == 0:
                c.rectangle(x+tw(c, vis)+3, y-size*0.8, 4, size); src(c, MOD['mau']); c.fill()
            cnt += len(ln)+1
        c.restore()
    elif m == 'cinema':
        fam = 'Inter'; size = 54; lines = wrap(c, s, size, 920, fam)
        y0 = 1720-(len(lines)-1)*70/2
        for k, ln in enumerate(lines):
            a = cl((t-t0-k*0.25)/0.4); font(c, size, True, fam)
            x = 540-tw(c, ln)/2; y = y0+k*70+(1-a)*18
            for w in ln.split(' '):
                src(c, ACC if eh(w) else '#FFFFFF', a); c.move_to(x, y); c.show_text(w); x += tw(c, w+' ')
    elif m == 'manchete':
        fam = 'Inter'; size = 52; lines = wrap(c, s, size, 880, fam)
        h = len(lines)*66+40; y0 = 1760-h
        u = eout((t-t0)/0.35)
        c.save(); c.translate(-(1-u)*W, 0)
        c.rectangle(40, y0-58, 300, 58); src(c, MOD['head']); c.fill()
        text(c, 'ENTENDA O CASO', 58, y0-18, 30, '#FFFFFF', fam='Anton')
        c.rectangle(40, y0, 1000, h); c.set_source_rgba(1, 1, 1, 0.97); c.fill()
        c.rectangle(40, y0, 14, h); src(c, MOD['head']); c.fill()
        for k, ln in enumerate(lines):
            a = cl((t-t0-0.2-k*0.2)/0.3); font(c, size, True, fam); x = 80; y = y0+62+k*66
            for w in ln.split(' '):
                src(c, MOD['head'] if eh(w) else '#111111', a); c.move_to(x, y); c.show_text(w); x += tw(c, w+' ')
        c.restore()

# ---------- tipos de cena ----------
def alerta_overlay(c, t):
    if MOD['nome'] in estilos.NOMES: return estilos.alerta(G, c, t)
    p = (math.sin(t*6)+1)/2
    g = cairo.RadialGradient(W/2, H/2, H*0.3, W/2, H/2, H*0.75)
    g.add_color_stop_rgba(0, 0.84, 0.16, 0.16, 0); g.add_color_stop_rgba(1, 0.84, 0.16, 0.16, 0.18+0.17*p)
    c.rectangle(0, 0, W, H); c.set_source(g); c.fill()
    if 0.5 < t < 0.7: c.set_source_rgba(1, 1, 1, 0.5*(1-(t-0.5)/0.2)); c.paint()
def etiqueta(c, s, t, alerta):
    if MOD['nome'] in estilos.NOMES: return estilos.etiqueta(G, c, s, t, alerta)
    u = eout((t-0.45)/0.4); y = getattr(CEN, 'ETIQUETA_Y', 600)
    tr = math.sin(t*45)*10*cl(1-(t-0.5)/0.6) if alerta and t > 0.5 else 0
    m = MOD['nome']
    if m == 'dossie':
        if alerta: carimbo(c, s, 540, y, 54, MOD['mau'], cl((t-0.45)/0.35), -0.08)
        else: faixa(c, s, 540, y, MOD['papel'], 40, u, 0, MOD['mono'], MOD['card_txt'], 4)
    elif m == 'cinema':
        faixa(c, s, 540, y, MOD['mau'] if alerta else '#10141C', 38, u, tr, 'Inter', '#FFFFFF', 6)
    elif m == 'manchete':
        faixa(c, s, 540, y, MOD['head'] if alerta else '#111111', 44, u, tr, 'Anton', '#FFFFFF', 0)
    else:
        faixa(c, s, 540, y, VERMELHO if alerta else NAVY, 40, u, tr)
def cena_personagem(c, sc, t, d):
    palco(c, t, sc.get('quadro', 'vazio'))
    if sc.get('etiqueta'): etiqueta(c, sc['etiqueta'], t, sc.get('alerta'))
    if sc.get('alerta'): alerta_overlay(c, t)
def titulo_bloco(c, s, cx, y, cor, u):
    m = MOD['nome']
    if m == 'dossie': carimbo(c, s, cx, y, 50, cor, u, -0.05)
    elif m == 'cinema':
        a = cl(u*2); font(c, 54, True, 'Anton'); w = tw(c, s)
        text(c, s, cx, y+20, 54, '#FFFFFF', align='c', a=a, fam='Anton')
        c.rectangle(cx-w/2, y+38, w*eout(u), 5); src(c, cor, a); c.fill()
    elif m == 'manchete': faixa(c, s, cx, y, cor, 50, u, 0, 'Anton', '#FFFFFF', 0)
    else: faixa(c, s, cx, y, cor, 50, u)
def cena_lista(c, sc, t, d):
    if MOD['nome'] in estilos.NOMES: return estilos.lista(G, c, sc, t, d)
    palco(c, t, sc.get('quadro', 'vazio'), desfoque=True, veu=0.55)
    x_mode = sc.get('modo') == 'x'; cor = MOD['mau'] if x_mode else MOD['bom']
    titulo_bloco(c, sc['titulo'], 540, 330, cor, eout(t/0.4))
    itens = sc['itens']; gap = min(150, 900/len(itens)); raio = 4 if MOD['nome'] in ('dossie', 'manchete') else 30
    for k, it in enumerate(itens):
        tt = t-0.35-k*0.35
        if tt <= 0: continue
        u = eback(tt/0.4); y = 520+k*gap; x = 160+(1-u)*700; al = cl(tt/0.2)
        rr(c, x-34, y-56, 860, 104, raio); c.set_source_rgba(0, 0, 0, 0.2*al); c.fill()
        rr(c, x-40, y-62, 860, 104, raio); src(c, MOD['card'], 0.97*al); c.fill()
        if MOD['nome'] == 'cinema':
            rr(c, x-40, y-62, 860, 104, raio); src(c, cor, 0.7*al); c.set_line_width(2); c.stroke()
        rr(c, x-40, y-62, 12, 104, min(raio, 6)); src(c, cor, al); c.fill()
        text(c, it, x, y+6, 46, MOD['card_txt'], a=al, fam=MOD['fonte'])
        v = eback((tt-0.25)/0.3) if tt > 0.25 else 0
        if v > 0:
            cx = x+760; c.save(); c.translate(cx, y-10); c.scale(max(0.01, v), max(0.01, v)); c.rotate((1-cl(v))*-1.5)
            c.arc(0, 0, 34, 0, 2*math.pi); src(c, cor); c.fill()
            c.set_source_rgba(1, 1, 1, 1); c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND)
            if x_mode: c.move_to(-13, -13); c.line_to(13, 13); c.move_to(13, -13); c.line_to(-13, 13); c.stroke()
            else: c.move_to(-15, 0); c.line_to(-4, 12); c.line_to(16, -14); c.stroke()
            c.restore()
def cena_checklist(c, sc, t, d):
    if MOD['nome'] in estilos.NOMES: return estilos.checklist(G, c, sc, t, d)
    palco(c, t, sc.get('quadro', 'correto'))
    u = eout(t/0.4); itens = sc['itens']; rowh = 72; y0 = 150 if MOD['nome'] != 'manchete' else 175
    h = 130+len(itens)*rowh; raio = 4 if MOD['nome'] in ('dossie', 'manchete') else 30
    c.save(); c.translate(0, -(1-u)*120)
    rr(c, 80, y0, 920, h, raio); src(c, MOD['painel'], 0.95*u); c.fill()
    if MOD['nome'] == 'manchete':
        rr(c, 80, y0, 920, 92, 0); src(c, MOD['head'], u); c.fill(); tcol = '#FFFFFF'
    elif MOD['nome'] == 'dossie': tcol = MOD['bom']
    else:
        rr(c, 80, y0, 920, h, raio); src(c, ACC, 0.6*u); c.set_line_width(3); c.stroke(); tcol = ACC
    text(c, sc['titulo'], 540, y0+64, 44, tcol, align='c', a=u, fam=MOD['titulo'] if MOD['nome'] != 'plantao' else None)
    brilho(c, 80, y0, 920, 100, (t-0.3)/0.8)
    for k, it in enumerate(itens):
        tt = t-0.6-k*0.55; v = cl(tt/0.3); y = y0+150+k*rowh
        r = 22*(1+0.4*math.sin(cl(tt/0.3)*math.pi)) if tt > 0 else 22
        c.arc(150, y-14, r, 0, 2*math.pi); src(c, MOD['bom'] if tt > 0 else '#7A8496', u); c.fill()
        if tt > 0:
            c.set_source_rgba(1, 1, 1, v); c.set_line_width(6); c.move_to(140, y-14); c.line_to(148, y-6); c.line_to(162, y-24); c.stroke()
        apagado = '#8E98AB' if MOD['painel_txt'] == '#FFFFFF' else '#A39C8E'
        text(c, it, 195+(1-cl(tt/0.3))*20*(tt > 0), y, 38, MOD['painel_txt'] if tt > 0 else apagado, a=u, fam=MOD['fonte'])
    c.restore()
def cena_barras(c, sc, t, d):
    palco(c, t, sc.get('quadro', 'vazio'), desfoque=True, veu=0.45)
    u = eout(t/0.4); bs = sc['barras']; h = 120+len(bs)*120
    c.save(); c.translate(0, -(1-u)*120)
    rr(c, 60, 340, 960, h, 26); src(c, NAVY, 0.95*u); c.fill()
    text(c, sc.get('titulo', ''), 100, 405, 38, '#FFFFFF', a=u)
    mx = max(b['valor'] for b in bs)
    for k, b in enumerate(bs):
        v = eout((t-0.5-k*0.5)/0.8); y = 450+k*120
        text(c, b['rotulo'], 100, y+30, 34, '#DDE3EE', a=u)
        rr(c, 100, y+50, 760, 36, 18); c.set_source_rgba(1, 1, 1, 0.08*u); c.fill()
        rr(c, 100, y+50, 760*(b['valor']/mx)*v+8, 36, 18); src(c, b.get('cor', VERMELHO), u); c.fill()
        text(c, b.get('texto', ''), 1000, y+80, 34, b.get('cor', VERMELHO), align='r', a=v)
    c.restore()
def _conta(valor, p):
    import re
    m = re.search(r'\d+([.,]\d+)?', valor)
    if not m: return valor
    num = float(m.group(0).replace(',', '.')); dec = len(m.group(1))-1 if m.group(1) else 0
    s = f"{num*eout(p):.{dec}f}".replace('.', ',')
    return valor[:m.start()]+s+valor[m.end():]
def cena_numero(c, sc, t, d):
    palco(c, t, sc.get('quadro', 'vazio'), desfoque=True, veu=0.75)
    u = eback((t-0.1)/0.5)
    c.save(); c.translate(540, 820); c.scale(max(0.01, u), max(0.01, u))
    text(c, _conta(sc['valor'], (t-0.1)/1.0), 0, 90, 260, ACC, align='c'); c.restore()
    for k, ln in enumerate(wrap(c, sc['texto'], 52, 900)):
        a = cl((t-0.8-k*0.15)/0.35); text(c, ln, 540, 1060+k*70+(1-a)*30, 52, '#FFFFFF', align='c', a=a)
def cena_norma(c, sc, t, d):
    if MOD['nome'] in estilos.NOMES: return estilos.norma(G, c, sc, t, d)
    palco(c, t, sc.get('quadro', 'vazio'), desfoque=True, veu=0.5)
    u = eback(t/0.5); raio = 4 if MOD['nome'] in ('dossie', 'manchete') else 36
    c.save(); c.translate(540, 800); c.scale(0.85+0.15*cl(u), 0.85+0.15*cl(u)); c.translate(-540, -800)
    rr(c, 92, 434, 920, 760, raio); c.set_source_rgba(0, 0, 0, 0.25*cl(u)); c.fill()
    rr(c, 80, 420, 920, 760, raio); src(c, MOD['card'], cl(u)); c.fill()
    hc = MOD['head']; ht = MOD['head_txt'] or ACC
    rr(c, 80, 420, 920, 150, raio); src(c, hc, cl(u)); c.fill(); c.rectangle(80, 500, 920, 70); c.fill()
    if MOD['nome'] == 'cinema':
        rr(c, 80, 420, 920, 760, raio); src(c, ACC, 0.7*cl(u)); c.set_line_width(3); c.stroke()
        c.rectangle(80, 568, 920, 2); src(c, ACC, 0.7*cl(u)); c.fill()
    text(c, sc['norma'], 540, 520, 64, ht, align='c', a=cl(u), fam=MOD['titulo'] if MOD['nome'] != 'plantao' else None)
    brilho(c, 80, 420, 920, 150, (t-0.4)/0.7)
    full = sc['texto']; nch = int(len(full)*cl((t-0.5)/(d*0.55)))
    lines = wrap(c, full, 46, 820, MOD['fonte']); cnt = 0
    for k, ln in enumerate(lines):
        vis = ln[:max(0, nch-cnt)]; cnt += len(ln)+1
        if vis: text(c, vis, 130, 660+k*66, 46, MOD['card_txt'], fam=MOD['fonte'])
        if 0 < nch-(cnt-len(ln)-1) <= len(ln) and int(t*3) % 2 == 0:
            font(c, 46, True, MOD['fonte']); c.rectangle(130+tw(c, vis)+4, 660+k*66-38, 5, 46); src(c, ACC); c.fill()
    if MOD['nome'] == 'dossie' and t > 1.6:
        carimbo(c, 'EXIGÊNCIA LEGAL', 760, 1130, 34, MOD['mau'], cl((t-1.6)/0.3), -0.1)
    c.restore()
def cena_abertura(c, sc, t, d):
    if MOD['nome'] in estilos.NOMES: return estilos.abertura(G, c, sc, t, d)
    m = MOD['nome']; caso = ROT.get('id', '')
    if m == 'plantao':
        palco(c, t, sc.get('quadro', 'vazio'), desfoque=True, veu=0.78); particulas(c, t, ACC, 40)
        faixas_risco(c, t, 380, cl(t/0.3)*0.9); faixas_risco(c, -t, 1430, cl(t/0.3)*0.9)
        faixa(c, 'ESTUDO DE CASO', 540, 560, VERMELHO, 46, eout(t/0.4))
        k0 = 0; lines = wrap(c, sc['titulo'], 96, 940)
        for k, ln in enumerate(lines):
            font(c, 96); x = 540-tw(c, ln)/2; y = 760+k*118
            for ch in ln:
                tt = t-0.3-k0*0.035; a = cl(tt/0.25)
                if a > 0:
                    s_ = 1+0.6*(1-eback(tt/0.3)) if tt < 0.3 else 1
                    c.save(); cw = tw(c, ch)
                    c.translate(x+cw/2, y-35); c.scale(s_, s_); c.translate(-x-cw/2, -(y-35))
                    c.move_to(x, y-(1-eout(tt/0.3))*60); c.set_source_rgba(1, 1, 1, a); c.show_text(ch); c.restore()
                x += tw(c, ch); k0 += 1
        nl = len(lines); lw = 700*eout((t-0.9)/0.5)
        rr(c, 540-lw/2, 760+nl*118-70, lw, 8, 4); src(c, ACC); c.fill()
        if sc.get('sub'):
            a = cl((t-1.1)/0.4); text(c, sc['sub'], 540, 760+nl*118+10+(1-a)*25, 46, ACC, align='c', a=a)
    elif m == 'dossie':
        palco(c, t, sc.get('quadro', 'vazio'), desfoque=True, veu=0.55)
        u = eout(t/0.5)
        c.save(); c.translate(540, 900+(1-u)*900); c.rotate(-0.03)
        c.rectangle(-424, -496, 860, 1000); c.set_source_rgba(0, 0, 0, 0.35); c.fill()
        c.rectangle(-430, -500, 860, 1000); src(c, MOD['papel']); c.fill()
        c.rectangle(-430, -500, 860, 12); src(c, MOD['mau']); c.fill()
        text(c, 'RELATÓRIO DE INVESTIGAÇÃO', -380, -400, 36, MOD['card_txt'], fam=MOD['mono'])
        text(c, f'CASO Nº {caso}', -380, -345, 32, '#6B6255', fam=MOD['mono'])
        c.rectangle(-380, -320, 760, 3); src(c, MOD['card_txt'], 0.6); c.fill()
        for k, ln in enumerate(wrap(c, sc['titulo'], 80, 760)):
            a = cl((t-0.6-k*0.2)/0.3); text(c, ln, -380, -200+k*96, 80, MOD['card_txt'], a=a)
        if sc.get('sub'):
            text(c, sc['sub'], -380, 120, 40, '#6B6255', a=cl((t-1.1)/0.4), fam=MOD['mono'])
        for k in range(4):
            c.rectangle(-380, 190+k*56, 760-(k*130 % 300), 14); c.set_source_rgba(0.2, 0.18, 0.15, 0.15); c.fill()
        c.restore()
        carimbo(c, 'ESTUDO DE CASO', 650, 1290, 56, MOD['mau'], cl((t-1.3)/0.3), -0.18)
    elif m == 'cinema':
        k = 1.12-0.08*cl(t/d)
        c.save(); c.translate(W/2, H/2); c.scale(k, k); c.translate(-W/2, -H/2); palco(c, t, sc.get('quadro', 'vazio')); c.restore()
        g = cairo.LinearGradient(0, 500, 0, 1500); g.add_color_stop_rgba(0, 0, 0, 0, 0.1); g.add_color_stop_rgba(0.6, 0, 0, 0, 0.75); g.add_color_stop_rgba(1, 0, 0, 0, 0.9)
        c.rectangle(0, 0, W, H); c.set_source(g); c.fill()
        a = cl((t-0.2)/0.5)
        s = 'E S T U D O   D E   C A S O'
        text(c, s, 540, 960, 30, ACC, align='c', a=a, fam='Inter')
        lines = wrap(c, sc['titulo'].upper(), 120, 940, 'Anton')
        for i, ln in enumerate(lines):
            aa = cl((t-0.5-i*0.2)/0.5); text(c, ln, 540, 1110+i*130+(1-aa)*40, 120, '#FFFFFF', align='c', a=aa, fam='Anton')
        lw = 500*eout((t-1.0)/0.6); c.rectangle(540-lw/2, 1110+len(lines)*130-60, lw, 4); src(c, ACC); c.fill()
        if sc.get('sub'): text(c, sc['sub'], 540, 1110+len(lines)*130+10, 40, '#DDDDDD', align='c', a=cl((t-1.3)/0.4), fam='Inter')
    elif m == 'manchete':
        palco(c, t, sc.get('quadro', 'vazio'))
        c.rectangle(0, 0, W, H); c.set_source_rgba(0, 0, 0, 0.35); c.fill()
        u = eout((t-0.2)/0.4)
        c.save(); c.translate(-(1-u)*W, 0)
        c.rectangle(40, 880, 520, 90); src(c, MOD['head']); c.fill()
        text(c, 'ACIDENTE DE TRABALHO', 64, 945, 48, '#FFFFFF', fam='Anton'); c.restore()
        lines = wrap(c, sc['titulo'].upper(), 110, 940, 'Anton'); h = len(lines)*124+50
        v = eout((t-0.5)/0.4)
        c.save(); c.translate((1-v)*W, 0)
        c.rectangle(40, 980, 1000, h); c.set_source_rgba(1, 1, 1, 0.97); c.fill()
        for i, ln in enumerate(lines): text(c, ln, 70, 1100+i*124, 110, '#111111', fam='Anton')
        c.restore()
        if sc.get('sub'):
            a = cl((t-1.0)/0.3); c.rectangle(40, 980+h, 1000, 70); src(c, '#111111', a); c.fill()
            text(c, sc['sub'].upper(), 70, 980+h+48, 34, '#FFFFFF', a=a, fam='Inter')
TIPOS = {'abertura': cena_abertura, 'personagem': cena_personagem, 'lista': cena_lista, 'checklist': cena_checklist,
         'barras': cena_barras, 'numero': cena_numero, 'norma': cena_norma}
def fechamento(c, fc, t, d):
    palco(c, t, ROT.get('quadro_fim', 'correto'), desfoque=True, veu=0.8)
    u = eback(t/0.6); im = NELSI; sw, sh = im.get_width(), im.get_height(); k = 560/sw
    p = (math.sin(t*4)+1)/2; cor = MOD['destaque'] if MOD['nome'] == 'dossie' else ACC
    raio = 6 if MOD['nome'] in ('dossie', 'manchete') else 30
    for r in range(3):
        rr(c, 540-280-8-r*6, 300-8-r*6, 560+16+r*12, sh*k+16+r*12, raio+r*6); src(c, cor, (0.35-r*0.1)*(0.5+0.5*p)*cl(u)); c.set_line_width(4); c.stroke()
    c.save(); c.translate(540, 300+sh*k/2); s_ = 0.7+0.3*cl(u); c.scale(s_, s_); c.translate(-280, -sh*k/2); c.scale(k, k); c.set_source_surface(im, 0, 0); c.paint_with_alpha(cl(u*1.5)); c.restore()
    y = 300+sh*k+110; fam = MOD['fonte']
    fr = wrap(c, fc['frase'], 54, 900, fam)
    for i, ln in enumerate(fr):
        a = cl((t-0.5)/0.4); text(c, ln, 540, y+i*70+(1-a)*30, 54, '#FFFFFF', align='c', a=a, fam=fam)
    y += 70*len(fr)
    ds = wrap(c, fc['destaque'], 58, 900, fam)
    for i, ln in enumerate(ds):
        a = cl((t-0.9-i*0.15)/0.35); sc_ = 1+0.3*(1-eback(cl((t-0.9-i*0.15)/0.4)))
        c.save(); c.translate(540, y+i*74-20); c.scale(sc_, sc_); c.translate(-540, -(y+i*74-20))
        text(c, ln, 540, y+i*74, 58, cor, align='c', a=a, fam=fam); c.restore()
    y += 74*len(ds)+40
    text(c, 'Nelsi · Técnico em Segurança do Trabalho', 540, y, 34, '#C9D1E0', bold=False, align='c', a=cl((t-1.4)/0.4), fam=fam)
    text(c, 'Prevenção Ativa Treinamentos', 540, y+48, 36, '#FFFFFF', align='c', a=cl((t-1.4)/0.4), fam=fam)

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
TRANSICOES = ['circulo', 'cortina', 'persiana', 'flash', 'glitch', 'zoom', 'slide', 'sobe', 'quadrados']
TRANS_MOD = {'plantao': TRANSICOES, 'dossie': ['slide', 'sobe', 'persiana', 'flash'], 'cinema': ['zoom', 'flash', 'cortina'],
             'manchete': ['slide', 'glitch', 'quadrados', 'sobe'], **estilos.TRANS}
def transicao(c, prev, kind, u, rng_seed):
    if kind == 'slide':
        c.save(); c.set_source_surface(prev, -u*W, 0); c.paint(); c.restore()
        c.rectangle(W-u*W-12, 0, 12, H); src(c, ACC); c.fill()
    elif kind == 'sobe':
        c.save(); c.set_source_surface(prev, 0, -u*H); c.paint(); c.restore()
        c.rectangle(0, H-u*H-12, W, 12); src(c, ACC); c.fill()
    elif kind == 'zoom':
        c.save(); k = 1+0.6*u; c.translate(W/2, H/2); c.scale(k, k); c.translate(-W/2, -H/2); c.set_source_surface(prev, 0, 0); c.paint_with_alpha(1-u); c.restore()
    elif kind == 'circulo':
        r = math.hypot(W, H)/2*u
        c.save(); c.rectangle(0, 0, W, H); c.arc(W/2, H/2, r, 0, 2*math.pi); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.clip()
        c.set_source_surface(prev, 0, 0); c.paint(); c.restore()
        c.arc(W/2, H/2, r, 0, 2*math.pi); src(c, ACC); c.set_line_width(14); c.stroke()
    elif kind == 'cortina':
        x = -H*0.5+(W+H*0.5)*u
        c.save(); c.move_to(x+H*0.5, 0); c.line_to(W, 0); c.line_to(W, H); c.line_to(x, H); c.close_path(); c.clip()
        c.set_source_surface(prev, 0, 0); c.paint(); c.restore()
        c.move_to(x+H*0.5, 0); c.line_to(x, H); src(c, ACC); c.set_line_width(18); c.stroke()
    elif kind == 'persiana':
        n = 10; hh = H/n
        c.save()
        for i in range(n): c.rectangle(0, i*hh, W, hh*(1-eout(cl(u*1.6-i*0.06))))
        c.clip(); c.set_source_surface(prev, 0, 0); c.paint(); c.restore()
    elif kind == 'quadrados':
        n = 6; cw = W/n; ch = H/10; r = random.Random(rng_seed)
        c.save()
        for i in range(n):
            for j in range(10):
                th = r.random()*0.6
                if u < th+0.4*(1-th):
                    k = 1-cl((u-th)/0.4) if u > th else 1
                    c.rectangle(i*cw+cw*(1-k)/2, j*ch+ch*(1-k)/2, cw*k, ch*k)
        c.clip(); c.set_source_surface(prev, 0, 0); c.paint(); c.restore()
    elif kind == 'flash':
        if u < 0.5: c.set_source_surface(prev, 0, 0); c.paint()
        c.set_source_rgba(1, 1, 1, 1-abs(u-0.5)*2); c.paint()
    elif kind == 'glitch':
        r = random.Random(rng_seed+int(u*12))
        if u < 0.7:
            y = 0
            while y < H:
                hh = r.randint(30, 140); off = r.randint(-120, 120)*u*2
                c.save(); c.rectangle(0, y, W, hh); c.clip(); c.set_source_surface(prev, off, 0); c.paint_with_alpha(1-u); c.restore()
                y += hh
        for _ in range(5):
            y = r.randint(0, H); c.rectangle(0, y, W, r.randint(4, 18)); c.set_source_rgba(*(hexc(ACC, 0.7) if r.random() < 0.5 else (0.2, 0.9, 1, 0.6))); c.fill()

def acabamento(c, t):
    """moldura própria do modelo, desenhada por cima da cena."""
    m = MOD['nome']
    if m in estilos.NOMES: return estilos.acabamento(G, c, t)
    if m == 'cinema':
        c.rectangle(0, 0, W, 140); c.rectangle(0, 1560, W, H-1560); c.set_source_rgba(0, 0, 0, 1); c.fill()
    elif m == 'dossie':
        g = cairo.RadialGradient(W/2, H/2, H*0.35, W/2, H/2, H*0.8)
        g.add_color_stop_rgba(0, 0.12, 0.08, 0.02, 0); g.add_color_stop_rgba(1, 0.12, 0.08, 0.02, 0.45)
        c.rectangle(0, 0, W, H); c.set_source(g); c.fill()
        r = random.Random(int(t*8))
        for _ in range(14):
            c.rectangle(r.random()*W, r.random()*H, 2, 2); c.set_source_rgba(0.1, 0.08, 0.05, 0.35); c.fill()

class _Api: pass
G = None
def render(rot, saida, base):
    global LOGO, NELSI, ACC, NAVY, MOD, CEN, G, ROT
    ROT = rot
    hs = int(hashlib.md5(rot['titulo'].encode()).hexdigest()[:8], 16)
    nome = estilos.escolher(rot.get('id', hs), rot) if rot.get('estilo') or not rot.get('modelo') else rot['modelo']
    MOD = dict(MODELOS[nome], nome=nome)
    if nome == 'plantao':
        ACC = ['#F5C518', '#FF8A1F', '#22D3EE', '#A3E635', '#FF5C8A'][hs % 5]
        NAVY = ['#14213D', '#1A1F3A', '#0F2A33', '#231A3A'][(hs // 15) % 4]
    elif nome == 'dossie': ACC = '#B3261E'
    elif nome == 'cinema': ACC = ['#F5C518', '#FF8A1F', '#22D3EE'][hs % 3]
    elif nome in estilos.NOMES: ACC = estilos.ACENTO[nome]; NAVY = estilos.NAVY_EST[nome]
    else: ACC = '#C8102E'
    G = sys.modules[__name__]
    if not rot.get('cenario'): raise SystemExit('roteiro sem "cenario": cada vídeo precisa de cenarios/<id>.py próprio')
    CEN = carregar_cenario(os.path.join(base, rot['cenario']) if not os.path.isabs(rot['cenario']) else rot['cenario'])
    rng = random.Random(hs); trs = TRANS_MOD[nome][:]; rng.shuffle(trs)
    LOGO = load_png(A('logo.png')); NELSI = load_png(A('nelsi_card.png'))
    EST, DIN = trilhas.escolher(int(rot.get('id', hs)), rot); BPM = trilhas.bpm_de(EST, hs)
    print(f'estilo={nome} musica={EST} ({BPM} bpm) dinamica={DIN}')
    cenas = rot['cenas']; T = trilhas.TRANS_TEMPO[DIN]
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
        cc.save()
        sh = math.sin(lt*50)*12*cl(1-(lt-0.5)/0.35) if sc.get('alerta') and 0.5 < lt < 0.85 else 0
        cc.translate(sh, 0)
        trilhas.camera(cc, DIN, lt, d, tl.index(item), BPM, W, H, cl, eout)
        if sc['tipo'] == '_fim':
            fechamento(cc, rot['fechamento'], lt, d); cc.restore(); acabamento(cc, lt); return
        TIPOS[sc['tipo']](cc, sc, lt, d)
        cc.restore()
        acabamento(cc, lt)
        if sc['tipo'] != 'abertura': topo(cc, rot, lt if item is tl[1] else 1)
        if sc.get('legenda'): legenda(cc, sc['legenda'], sc.get('destaques', []), 0.25, d-0.5, lt)
    def clear(cc):
        cc.set_operator(cairo.OPERATOR_SOURCE); cc.set_source_rgb(1, 1, 1); cc.paint(); cc.set_operator(cairo.OPERATOR_OVER)
    for i in range(nfr):
        tt = i/FPS
        j = max(k for k in range(len(tl)) if tl[k][0] <= tt)
        c = cairo.Context(surf); clear(c)
        lt = tt-tl[j][0]
        draw_scene(c, tl[j], lt)
        if j > 0 and lt < T:
            pc = cairo.Context(prev); clear(pc)
            draw_scene(pc, tl[j-1], tl[j-1][1]-0.001); prev.flush()
            kind = trs[(j-1) % len(trs)]
            transicao(cairo.Context(surf), prev, kind, eout(lt/T) if kind not in ('flash', 'glitch') else lt/T, hs+j)
        surf.flush(); p.stdin.write(bytes(surf.get_data()))
    p.stdin.close(); p.wait()
    trilhas.musica(total, hs, wav, [x[0] for x in tl[1:]], estilo=EST, bpm=BPM)
    CP = "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:text='© NELSIVAN - TsT/Eng. Seg':fontsize=28:fontcolor=white@0.7:borderw=2:bordercolor=black@0.5:x=w-tw-27:y=h-th-33"
    fc = (f"[0:v]{CP},fps=30,format=yuv420p,setsar=1[a];[2:v]scale=1080:1920:flags=lanczos,fps=30,format=yuv420p,setsar=1,{CP}[b];"
          f"[a][b]xfade=transition=fadeblack:duration=0.5:offset={total-0.5:.2f}[v];"
          f"[1:a]volume=0.85[m];[2:a]aresample=44100,volume=0.9[vm];[m][vm]acrossfade=d=0.5,loudnorm=I=-14:TP=-1.5[au]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', wav, '-i', A('vinheta.mp4'), '-filter_complex', fc, '-map', '[v]', '-map', '[au]',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', saida], check=True)
    os.remove(tmp); os.remove(wav)

if __name__ == '__main__':
    rp = sys.argv[1]
    rot = json.load(open(rp, encoding='utf-8'))
    base = os.path.dirname(os.path.dirname(os.path.abspath(rp)))  # pasta da rotina (roteiros/..)
    render(rot, sys.argv[2], base)
    print('ok', sys.argv[2])
