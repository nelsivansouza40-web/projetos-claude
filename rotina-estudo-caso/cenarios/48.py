"""Cenário do caso 48 – O vigia que entrou (NR-33 · vigia).
Estação de tratamento de efluentes no fim da tarde. Tanque subterrâneo em corte, boca de visita no piso,
vigia de colete laranja junto à entrada. Quadros: vazio, posto, desmaio, entrou, duas_vitimas, atmosfera, correto.
"""
import math

ETIQUETA_Y = 330
PISO = 1000            # superfície do pátio
FUNDO = 1500           # fundo do tanque (pés de quem está dentro)
CX0, CX1 = 300, 1000   # paredes internas do tanque
BOCA0, BOCA1 = 560, 680
ESC_IN = 0.55          # escala de quem está dentro
ESC_V = 0.6            # escala do vigia na superfície
VIGIA_X = 440

def ceu(c, g, t):
    import cairo
    grad = cairo.LinearGradient(0, 0, 0, PISO)
    grad.add_color_stop_rgb(0, *g.hexc('#2E3A66')[:3]); grad.add_color_stop_rgb(0.5, *g.hexc('#8A5A7C')[:3])
    grad.add_color_stop_rgb(0.85, *g.hexc('#E9906A')[:3]); grad.add_color_stop_rgb(1, *g.hexc('#F4B77E')[:3])
    c.rectangle(0, 0, g.W, PISO); c.set_source(grad); c.fill()
    c.arc(180, 850, 70, 0, 2*math.pi); c.set_source_rgba(1, 0.82, 0.55, 0.85); c.fill()
    # silhueta da planta: chaminé, tanques elevados, tubulação
    c.set_source_rgba(*g.hexc('#3B3550'))
    c.rectangle(860, 560, 46, 440); c.fill()
    c.rectangle(850, 560, 66, 20); c.fill()
    for x0, w, h in ((560, 180, 170), (760, 90, 120), (30, 140, 110)):
        g.rr(c, x0, PISO-h, w, h+4, 14); c.fill()
    c.set_line_width(12)
    c.move_to(0, 880); c.line_to(560, 880); c.stroke()
    c.move_to(740, 900); c.line_to(1080, 900); c.stroke()
    # fumaça leve da chaminé
    for k in range(4):
        u = (t*0.25+k/4) % 1
        c.arc(883+u*60, 540-u*200, 18+u*30, 0, 2*math.pi); c.set_source_rgba(0.85, 0.82, 0.88, 0.35*(1-u)); c.fill()
    # luz de poste acesa
    c.rectangle(1010, 700, 10, 300); c.set_source_rgba(*g.hexc('#2A2638')); c.fill()
    c.arc(1005, 700, 16, 0, 2*math.pi); c.set_source_rgba(1, 0.92, 0.6, 0.95); c.fill()

def solo(c, g):
    # laje de concreto do pátio
    c.rectangle(0, PISO, g.W, 40); c.set_source_rgba(*g.hexc('#8D9096')); c.fill()
    c.rectangle(0, PISO, g.W, 6); c.set_source_rgba(*g.hexc('#A9ACB2')); c.fill()
    # terra em corte
    c.rectangle(0, PISO+40, g.W, g.H-PISO-40); c.set_source_rgba(*g.hexc('#6B4A33')); c.fill()
    c.set_source_rgba(*g.hexc('#5A3D2A'))
    for k in range(70):
        x = (k*137) % g.W; y = PISO+60+(k*91) % (g.H-PISO-80)
        c.arc(x, y, 4+(k % 3)*2, 0, 2*math.pi); c.fill()

def tanque(c, g, t, gas=0.35):
    import cairo
    # paredes de concreto
    c.rectangle(CX0-26, PISO+20, CX1-CX0+52, FUNDO-PISO+6); c.set_source_rgba(*g.hexc('#9A9C9F')); c.fill()
    # interior escuro
    c.rectangle(CX0, PISO+40, CX1-CX0, FUNDO-PISO-40); c.set_source_rgba(*g.hexc('#2C3436')); c.fill()
    # lodo no fundo
    c.rectangle(CX0, FUNDO-14, CX1-CX0, 14); c.set_source_rgba(*g.hexc('#3F4A2E')); c.fill()
    # laje sobre o tanque com a boca de visita aberta
    c.rectangle(CX0-26, PISO, CX1-CX0+52, 40); c.set_source_rgba(*g.hexc('#8D9096')); c.fill()
    c.rectangle(BOCA0, PISO, BOCA1-BOCA0, 40); c.set_source_rgba(*g.hexc('#1C2224')); c.fill()
    c.rectangle(BOCA0-10, PISO-8, BOCA1-BOCA0+20, 8); c.set_source_rgba(*g.hexc('#F2B705')); c.fill()
    # escada marinheiro interna
    c.set_source_rgba(*g.hexc('#A7ADB3')); c.set_line_width(6)
    for x in (BOCA0+14, BOCA1-14):
        c.move_to(x, PISO); c.line_to(x, FUNDO-14); c.stroke()
    for y in range(PISO+40, FUNDO-20, 44):
        c.move_to(BOCA0+14, y); c.line_to(BOCA1-14, y); c.stroke()
    # gás (atmosfera perigosa) – névoa esverdeada que ondula
    if gas > 0:
        grad = cairo.LinearGradient(0, PISO+40, 0, FUNDO)
        grad.add_color_stop_rgba(0, 0.55, 0.75, 0.35, 0.0); grad.add_color_stop_rgba(1, 0.55, 0.75, 0.35, gas)
        c.rectangle(CX0, PISO+40, CX1-CX0, FUNDO-PISO-40); c.set_source(grad); c.fill()
        for k in range(6):
            x = CX0+60+k*115+math.sin(t*1.3+k)*20; y = FUNDO-120-((t*30+k*50) % 260)
            c.arc(x, y, 40, 0, 2*math.pi); c.set_source_rgba(0.62, 0.8, 0.42, gas*0.35); c.fill()

def tampa_e_placa(c, g):
    # tampa da boca de visita apoiada no piso
    c.save(); c.translate(790, PISO-6); c.scale(1, 0.28)
    c.arc(0, 0, 70, 0, 2*math.pi); c.set_source_rgba(*g.hexc('#4A4F55')); c.fill()
    c.restore()
    # placa de sinalização de espaço confinado
    c.rectangle(934, 770, 10, PISO-770); c.set_source_rgba(*g.hexc('#5C6168')); c.fill()
    g.rr(c, 860, 690, 160, 110, 8); c.set_source_rgba(1, 1, 1, 1); c.fill()
    c.rectangle(860, 690, 160, 36); c.set_source_rgba(*g.hexc('#D62828')); c.fill()
    g.text(c, 'PERIGO', 940, 718, 26, '#FFFFFF', align='c')
    g.text(c, 'ESPAÇO', 940, 758, 24, '#14213D', align='c')
    g.text(c, 'CONFINADO', 940, 788, 24, '#14213D', align='c')

def operador(c, g, x, y, pose, t, cinto=False, ang=0, olhar=1):
    g.trabalhador(c, x, y, ESC_IN, pose, t, cinto=cinto, uniforme='#2F6B5E', calca='#1E3B36', capacete='#FFFFFF', ang=ang, olhar=olhar)

def vigia(c, g, x, y, pose, t, s=ESC_V, ang=0, olhar=1):
    g.trabalhador(c, x, y, s, pose, t, cinto=False, uniforme='#34495E', calca='#22303F', colete='#FF7A1A', capacete='#F5C518', ang=ang, olhar=olhar)

def radio(c, g, x, y, ang=0):
    c.save(); c.translate(x, y); c.rotate(ang)
    g.rr(c, -12, -34, 24, 44, 5); c.set_source_rgba(*g.hexc('#1D1F22')); c.fill()
    c.rectangle(4, -52, 5, 20); c.fill()
    c.rectangle(-7, -28, 14, 10); c.set_source_rgba(*g.hexc('#6FD36F')); c.fill()
    c.restore()

def posto_vazio(c, g, t):
    """contorno tracejado onde o vigia deveria estar + rádio largado no chão."""
    a = 0.55+0.35*math.sin(t*5)
    c.save(); c.set_dash([18, 12]); c.set_line_width(6); c.set_source_rgba(1, 1, 1, a)
    g.rr(c, VIGIA_X-42, PISO-366, 84, 366, 30); c.stroke()
    c.arc(VIGIA_X, PISO-318, 36, 0, 2*math.pi); c.stroke()
    c.restore()
    radio(c, g, VIGIA_X+70, PISO-4, 1.45)
    u = g.eback((t-0.5)/0.5)
    if u > 0:
        c.save(); c.translate(VIGIA_X, PISO-470); c.scale(max(0.01, u), max(0.01, u))
        c.arc(0, 0, 46, 0, 2*math.pi); c.set_source_rgba(*g.hexc('#D62828')); c.fill()
        c.set_source_rgba(1, 1, 1, 1); c.set_line_width(10); c.set_line_cap(1)
        c.move_to(-18, -18); c.line_to(18, 18); c.stroke(); c.move_to(18, -18); c.line_to(-18, 18); c.stroke()
        c.restore()

def detector(c, g, x, y, t, ok):
    """detector de gases portátil com visor."""
    g.rr(c, x-70, y-100, 140, 200, 22); c.set_source_rgba(*g.hexc('#F2B705')); c.fill()
    g.rr(c, x-52, y-78, 104, 80, 10); c.set_source_rgba(*g.hexc('#10201A')); c.fill()
    if ok:
        g.text(c, 'AR OK', x, y-26, 30, '#6FE36F', align='c')
    else:
        if math.sin(t*9) > -0.2: g.text(c, 'ALARME', x, y-26, 26, '#FF5A5A', align='c')
        c.arc(x, y-122, 14, 0, 2*math.pi); c.set_source_rgba(1, 0.2, 0.2, 0.5+0.5*math.sin(t*9)); c.fill()
    for k in range(3):
        c.arc(x-34+k*34, y+50, 12, 0, 2*math.pi); c.set_source_rgba(*g.hexc('#3A3D42')); c.fill()

def tripe(c, g, t):
    ax, ay = 620, 650
    c.set_line_width(14); c.set_line_cap(1); c.set_source_rgba(*g.hexc('#F2B705'))
    for fx in (500, 740, 620):
        c.move_to(ax, ay); c.line_to(fx, PISO-6 if fx != 620 else PISO-2); c.stroke()
    c.arc(ax, ay, 16, 0, 2*math.pi); c.set_source_rgba(*g.hexc('#5C6168')); c.fill()
    g.rr(c, 516, 820, 50, 50, 8); c.set_source_rgba(*g.hexc('#C62F2F')); c.fill()   # guincho
    c.arc(541, 845, 14, 0, 2*math.pi); c.set_source_rgba(*g.hexc('#3A3D42')); c.fill()

def desenhar(c, t, quadro, g):
    gas = {'vazio': 0.3, 'posto': 0.3, 'desmaio': 0.45, 'entrou': 0.55, 'duas_vitimas': 0.65,
           'atmosfera': 0.7, 'correto': 0.0}.get(quadro, 0.3)
    ceu(c, g, t); solo(c, g); tanque(c, g, t, gas); tampa_e_placa(c, g)
    yl = FUNDO-36   # altura do corpo deitado no fundo
    if quadro == 'posto':
        operador(c, g, 830, FUNDO-14, 'puxa', t, olhar=-1)
        vigia(c, g, VIGIA_X, PISO, 'aponta', t)
    elif quadro == 'desmaio':
        u = g.eout((t-0.3)/0.9)
        operador(c, g, 900, FUNDO-14, 'normal', t, ang=-1.5*u, olhar=-1)
        vigia(c, g, VIGIA_X, PISO, 'bracos', t)
    elif quadro == 'entrou':
        operador(c, g, 900, yl, 'normal', t, ang=-1.5, olhar=-1)
        u = g.eout((t-0.2)/1.2)
        y = PISO+120+(FUNDO-14-PISO-120)*u
        vigia(c, g, 620, y, 'puxa' if u > 0.9 else 'bracos', t, s=ESC_IN)
        posto_vazio(c, g, t)
    elif quadro in ('duas_vitimas', 'atmosfera'):
        operador(c, g, 990, yl, 'normal', t, ang=-1.5, olhar=-1)
        vigia(c, g, 632, yl, 'normal', t, s=ESC_IN, ang=-1.5, olhar=-1)
        radio(c, g, VIGIA_X+70, PISO-4, 1.45)
        if quadro == 'atmosfera':
            u = g.eback((t-0.4)/0.5)
            if u > 0:
                c.save(); c.translate(760, 820); c.scale(max(0.01, u), max(0.01, u)); detector(c, g, 0, 0, t, False); c.restore()
    elif quadro == 'correto':
        tripe(c, g, t)
        x = 780; top = FUNDO-14-430*ESC_IN
        c.move_to(620, 650); c.line_to(620, PISO+30); c.curve_to(640, PISO+120, x, top-80, x, top)
        c.set_source_rgba(*g.hexc('#2E7D32')); c.set_line_width(6); c.stroke()
        operador(c, g, x, FUNDO-14, 'puxa', t, cinto=True, olhar=-1)
        vigia(c, g, VIGIA_X, PISO, 'normal', t)
        radio(c, g, VIGIA_X+50, PISO-150)
        detector(c, g, 200, 780, t, True)
