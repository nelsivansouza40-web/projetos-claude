"""Cenário do caso 42 – O raio no campo aberto (NR-21).
Pasto aberto no fim da tarde, região de fazenda: capim verde, cerca de arame com mourões de madeira,
uma árvore isolada ao fundo e uma caminhonete de serviço estacionada. O céu muda conforme o quadro:
tarde com nuvens se formando, tempestade escura com chuva, clarão do raio. No jeito certo, a equipe
está dentro de um abrigo de alvenaria, longe da cerca e da árvore.
Quadros: vazio, trabalhando, nuvens, continua, raio, arvore, correto.
"""
import math, random

ETIQUETA_Y = 330
CHAO = 1460
ESC = 0.72
CERCA_X = (140, 400, 660, 920)    # mourões
UNI, CALCA = '#3A6EA5', '#2B3A55'

def ceu(c, g, t, nivel):
    """nivel 0 = tarde com nuvens; 1 = tempestade."""
    import cairo
    top0, bot0 = g.hexc('#6FA3D6'), g.hexc('#F2C38B')
    top1, bot1 = g.hexc('#1E2430'), g.hexc('#4A5463')
    mix = lambda a, b: tuple(a[i]*(1-nivel)+b[i]*nivel for i in range(3))
    grad = cairo.LinearGradient(0, 0, 0, CHAO)
    grad.add_color_stop_rgb(0, *mix(top0, top1)); grad.add_color_stop_rgb(1, *mix(bot0, bot1))
    c.rectangle(0, 0, g.W, CHAO); c.set_source(grad); c.fill()
    # nuvens carregadas
    rnd = random.Random(42)
    for k in range(9):
        x = rnd.uniform(-100, 1180) + (t*14*(1 if k % 2 else -1))
        y = rnd.uniform(160, 620) - 120*nivel*rnd.random()
        r = rnd.uniform(110, 190)
        sombra = 0.55+0.25*nivel
        cor = mix(g.hexc('#E9E4DC'), g.hexc('#2B313C'))
        for dx, dy, rr_ in ((0, 0, 1), (-0.8, 0.25, 0.75), (0.8, 0.2, 0.8), (0.3, -0.35, 0.7)):
            c.arc(x+dx*r, y+dy*r, r*rr_, 0, 2*math.pi)
            c.set_source_rgba(*cor, sombra); c.fill()

def chuva(c, g, t, a=0.35):
    rnd = random.Random(7)
    c.set_source_rgba(0.8, 0.85, 0.95, a); c.set_line_width(3)
    for k in range(140):
        x0 = rnd.uniform(-200, g.W)
        y0 = (rnd.uniform(0, CHAO+300) + t*1400) % (CHAO+300) - 150
        c.move_to(x0, y0); c.line_to(x0-22, y0+70); c.stroke()

def campo(c, g, nivel):
    # morros ao fundo
    cor_m = tuple(g.hexc('#5F8F4E')[i]*(1-nivel)+g.hexc('#2F4430')[i]*nivel for i in range(3))
    c.move_to(0, 1180); c.curve_to(300, 1100, 600, 1220, 1080, 1130); c.line_to(1080, CHAO); c.line_to(0, CHAO); c.close_path()
    c.set_source_rgb(*cor_m); c.fill()
    cor_c = tuple(g.hexc('#7DAE4F')[i]*(1-nivel)+g.hexc('#3D5A2E')[i]*nivel for i in range(3))
    c.rectangle(0, 1240, g.W, g.H-1240); c.set_source_rgb(*cor_c); c.fill()
    # tufos de capim
    rnd = random.Random(3)
    c.set_source_rgba(0, 0, 0, 0.12); c.set_line_width(4)
    for k in range(90):
        x = rnd.uniform(0, g.W); y = rnd.uniform(1260, g.H)
        c.move_to(x, y); c.line_to(x-8, y-22); c.move_to(x, y); c.line_to(x+8, y-20); c.stroke()

def arvore(c, g, x, y, nivel, s=1.0):
    c.rectangle(x-16*s, y-260*s, 32*s, 260*s); c.set_source_rgba(*g.hexc('#5A3E26')); c.fill()
    cor = tuple(g.hexc('#3F7A3A')[i]*(1-nivel)+g.hexc('#22402A')[i]*nivel for i in range(3))
    for dx, dy, r in ((0, -330, 120), (-90, -270, 90), (90, -270, 90), (0, -420, 85)):
        c.arc(x+dx*s, y+dy*s, r*s, 0, 2*math.pi); c.set_source_rgb(*cor); c.fill()

def caminhonete(c, g, x, y):
    g.rr(c, x, y-120, 300, 80, 14); c.set_source_rgba(*g.hexc('#E6E6E6')); c.fill()
    g.rr(c, x+150, y-185, 130, 75, 16); c.set_source_rgba(*g.hexc('#E6E6E6')); c.fill()
    g.rr(c, x+170, y-172, 92, 50, 8); c.set_source_rgba(*g.hexc('#7FA8C9')); c.fill()
    for wx in (x+60, x+235):
        c.arc(wx, y-36, 36, 0, 2*math.pi); c.set_source_rgba(*g.hexc('#1E1E1E')); c.fill()
        c.arc(wx, y-36, 14, 0, 2*math.pi); c.set_source_rgba(*g.hexc('#9A9A9A')); c.fill()

def cerca(c, g, brilho=0.0):
    for x in CERCA_X:
        c.rectangle(x-12, CHAO-260, 24, 270); c.set_source_rgba(*g.hexc('#6B4A2E')); c.fill()
        c.rectangle(x-12, CHAO-260, 7, 270); c.set_source_rgba(1, 1, 1, 0.12); c.fill()
    for y in (CHAO-230, CHAO-160, CHAO-90):
        c.move_to(CERCA_X[0]-140, y+6); c.line_to(CERCA_X[-1]+160, y)
        if brilho > 0:
            c.set_source_rgba(1, 1, 0.75, brilho); c.set_line_width(10); c.stroke_preserve()
        c.set_source_rgba(0.55, 0.57, 0.6, 1); c.set_line_width(3); c.stroke()

def raio(c, g, x0, y_fim, t, a=1.0):
    rnd = random.Random(int(t*12) % 3 + 11)
    pts = [(x0, 0)]; x = x0; y = 0
    while y < y_fim:
        y += rnd.uniform(60, 110); x += rnd.uniform(-55, 55)
        pts.append((x, min(y, y_fim)))
    for lw, col in ((26, (0.75, 0.8, 1, 0.35*a)), (10, (1, 1, 1, 0.95*a))):
        c.move_to(*pts[0])
        for p in pts[1:]: c.line_to(*p)
        c.set_source_rgba(*col); c.set_line_width(lw); c.stroke()
    return pts[-1]

def trabalhador(c, g, x, pose, t, olhar=1, ang=0, y=CHAO, capacete='#FFFFFF'):
    g.trabalhador(c, x, y, ESC, pose, t, cinto=False, uniforme=UNI, calca=CALCA, colete='#FF7A1A',
                  capacete=capacete, ang=ang, olhar=olhar)

def alicate(c, g, x, y):
    c.set_source_rgba(*g.hexc('#C62F2F')); c.set_line_width(10)
    c.move_to(x, y); c.line_to(x+30, y-34); c.move_to(x+16, y); c.line_to(x+30, y-34); c.stroke()

def icone_sem(c, g, t, cx, cy, desenho):
    u = g.eback((t-0.6)/0.5)
    if u <= 0: return
    c.save(); c.translate(cx, cy); c.scale(max(0.01, u), max(0.01, u))
    c.arc(0, 0, 80, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 0.95); c.fill()
    desenho(c, g)
    c.arc(0, 0, 80, 0, 2*math.pi); c.set_source_rgba(*g.hexc('#D62828')); c.set_line_width(14); c.stroke()
    c.move_to(-56, -56); c.line_to(56, 56); c.stroke()
    c.restore()

def _casinha(c, g):
    c.move_to(-50, -6); c.line_to(0, -48); c.line_to(50, -6); c.close_path(); c.set_source_rgba(*g.hexc('#2B2E33')); c.fill()
    c.rectangle(-36, -6, 72, 50); c.fill()
    c.rectangle(-12, 14, 24, 30); c.set_source_rgba(1, 1, 1, 1); c.fill()

def _arvore_ic(c, g):
    c.rectangle(-8, 0, 16, 46); c.set_source_rgba(*g.hexc('#2B2E33')); c.fill()
    c.arc(0, -14, 38, 0, 2*math.pi); c.fill()

def _cerca_ic(c, g):
    c.set_source_rgba(*g.hexc('#2B2E33'))
    for x in (-36, 36): c.rectangle(x-6, -40, 12, 82); c.fill()
    c.set_line_width(5)
    for y in (-24, 0, 24): c.move_to(-50, y); c.line_to(50, y); c.stroke()

def ondas_trovao(c, g, t, x, y):
    for k in range(3):
        f = ((t*0.9 + k/3) % 1.0)
        c.arc(x, y, 60+220*f, math.pi*1.05, math.pi*1.95)
        c.set_source_rgba(1, 1, 1, 0.55*(1-f)); c.set_line_width(6); c.stroke()

def abrigo(c, g, x0, x1):
    """abrigo de alvenaria com telhado: o jeito certo."""
    c.rectangle(x0, CHAO-600, x1-x0, 600); c.set_source_rgba(*g.hexc('#D8CFC0')); c.fill()
    c.move_to(x0-50, CHAO-590); c.line_to((x0+x1)/2, CHAO-740); c.line_to(x1+50, CHAO-590); c.close_path()
    c.set_source_rgba(*g.hexc('#A6452E')); c.fill()
    # vão aberto mostrando o interior
    c.rectangle(x0+40, CHAO-480, x1-x0-80, 480); c.set_source_rgba(*g.hexc('#6E6455')); c.fill()
    # placa
    g.rr(c, x0+60, CHAO-570, x1-x0-120, 62, 8); c.set_source_rgba(*g.hexc('#1E7A3A')); c.fill()
    g.text(c, 'PONTO DE ABRIGO', (x0+x1)/2, CHAO-526, 36, '#FFFFFF', align='c')

def desenhar(c, t, quadro, g):
    nivel = {'vazio': 0.55, 'trabalhando': 0.15, 'nuvens': 0.75, 'continua': 0.95,
             'raio': 1.0, 'arvore': 0.9, 'correto': 0.95}.get(quadro, 0.6)
    ceu(c, g, t, nivel)
    flash = 0.0
    if quadro == 'raio':
        flash = max(0.0, 1 - abs(t-0.9)/0.25) + 0.6*max(0.0, 1 - abs(t-1.35)/0.15)
    campo(c, g, nivel)
    arvore(c, g, 960, 1250, nivel, 0.75)
    if quadro != 'correto':
        caminhonete(c, g, 40, 1250)
    if nivel > 0.7: chuva(c, g, t, 0.25+0.2*nivel)

    if quadro == 'correto':
        abrigo(c, g, 140, 700)
        trabalhador(c, g, 330, 'normal', t, olhar=1)
        trabalhador(c, g, 520, 'aponta', t, olhar=1, capacete='#F2B705')
        caminhonete(c, g, 760, CHAO)
        return

    cerca(c, g, brilho=min(1.0, flash))

    if quadro == 'vazio':
        return
    if quadro == 'trabalhando':
        trabalhador(c, g, 300, 'puxa', t, olhar=1)
        trabalhador(c, g, 780, 'normal', t, olhar=-1, capacete='#F2B705')
        alicate(c, g, 470, CHAO-170)
    elif quadro == 'nuvens':
        trabalhador(c, g, 300, 'puxa', t, olhar=1)
        trabalhador(c, g, 780, 'aponta', t, olhar=1, capacete='#F2B705')
        ondas_trovao(c, g, t, 760, 520)
    elif quadro == 'continua':
        trabalhador(c, g, 300, 'puxa', t, olhar=1)
        trabalhador(c, g, 560, 'puxa', t, olhar=-1, capacete='#F2B705')
        ondas_trovao(c, g, t, 300, 480)
    elif quadro == 'raio':
        if 0.65 < t < 1.15 or 1.25 < t < 1.45:
            raio(c, g, 720, CHAO-230, t)
        caido = t > 0.9
        if caido:
            u = g.eout((t-0.9)/0.35)
            trabalhador(c, g, 330+60*u, 'normal', t, olhar=1, ang=1.45*u, y=CHAO)
        else:
            trabalhador(c, g, 330, 'puxa', t, olhar=1)
        trabalhador(c, g, 860, 'bracos', t, olhar=-1, capacete='#F2B705')
        if flash > 0:
            c.rectangle(0, 0, g.W, g.H); c.set_source_rgba(1, 1, 1, 0.55*min(1.0, flash)); c.fill()
    elif quadro == 'arvore':
        trabalhador(c, g, 820, 'aponta', t, olhar=-1, capacete='#F2B705')
        icone_sem(c, g, t, 330, 760, _cerca_ic)
        icone_sem(c, g, t-0.3, 640, 760, _arvore_ic)
