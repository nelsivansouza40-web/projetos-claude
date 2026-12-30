"""Cenário do caso 43 – A mangueira de ar na pele (NR-12).
Oficina de usinagem no meio da manhã: parede de blocos cinza-azulada, janelas altas com luz entrando,
piso de concreto com faixa amarela de circulação, torno mecânico à esquerda, bancada com morsa e
compressor vermelho com enrolador de mangueira à direita. Uniforme cinza-chumbo da manutenção.
No erro, o trabalhador limpa o cavaco da própria roupa com o jato de ar. No jeito certo, ele usa
escova e aspirador na roupa, e o colega usa o ar só na peça, com protetor facial.
Quadros: vazio, usinando, sujo, jato, lesao, perigo, correto.
"""
import math, random

ETIQUETA_Y = 330
CHAO = 1460
ESC = 0.72
UNI, CALCA = '#4A5563', '#2A303A'
PELE = '#D9A27A'

# ---------------- ambiente ----------------
def parede(c, g, t):
    import cairo
    grad = cairo.LinearGradient(0, 0, 0, CHAO)
    grad.add_color_stop_rgb(0, *g.hexc('#5E6C7A')[:3]); grad.add_color_stop_rgb(1, *g.hexc('#8C99A5')[:3])
    c.rectangle(0, 0, g.W, CHAO); c.set_source(grad); c.fill()
    # blocos
    c.set_source_rgba(0, 0, 0, 0.07); c.set_line_width(2)
    for i, y in enumerate(range(140, CHAO, 70)):
        c.move_to(0, y); c.line_to(g.W, y); c.stroke()
        off = 0 if i % 2 else 70
        for x in range(off, g.W, 140):
            c.move_to(x, y); c.line_to(x, y+70); c.stroke()
    # janelas altas com luz
    for x in (90, 420, 750):
        g.rr(c, x, 420, 240, 170, 6); c.set_source_rgba(*g.hexc('#2E3742')); c.fill()
        g.rr(c, x+10, 430, 220, 150, 4); c.set_source_rgba(*g.hexc('#CFE6F5')); c.fill()
        c.set_source_rgba(*g.hexc('#2E3742')); c.rectangle(x+117, 430, 6, 150); c.fill(); c.rectangle(x+10, 502, 220, 6); c.fill()
        c.move_to(x+10, 590); c.line_to(x+230, 590); c.line_to(x+330+20*math.sin(t*0.5), CHAO); c.line_to(x-90, CHAO); c.close_path()
        c.set_source_rgba(1, 0.97, 0.85, 0.07); c.fill()
    # faixa de rodapé
    c.rectangle(0, CHAO-60, g.W, 60); c.set_source_rgba(*g.hexc('#3D4652')); c.fill()

def piso(c, g):
    c.rectangle(0, CHAO, g.W, g.H-CHAO); c.set_source_rgba(*g.hexc('#7D8288')); c.fill()
    c.rectangle(0, CHAO+70, g.W, 22); c.set_source_rgba(*g.hexc('#E8C21A')); c.fill()
    rnd = random.Random(5)
    for k in range(60):
        x = rnd.uniform(0, g.W); y = rnd.uniform(CHAO+5, g.H)
        c.arc(x, y, rnd.uniform(2, 5), 0, 2*math.pi); c.set_source_rgba(0, 0, 0, 0.12); c.fill()

def torno(c, g, x, t, girando=False):
    """torno mecânico: base, barramento, cabeçote, placa e peça."""
    base_y = CHAO
    c.rectangle(x+20, base_y-260, 60, 260); c.set_source_rgba(*g.hexc('#2F5D50')); c.fill()
    c.rectangle(x+300, base_y-260, 60, 260); c.fill()
    g.rr(c, x, base_y-330, 400, 80, 8); c.set_source_rgba(*g.hexc('#3B7363')); c.fill()
    g.rr(c, x-10, base_y-520, 150, 200, 10); c.set_source_rgba(*g.hexc('#3B7363')); c.fill()
    # placa e peça
    ang = t*18 if girando else 0
    cx, cy = x+150, base_y-420
    c.arc(cx, cy, 58, 0, 2*math.pi); c.set_source_rgba(*g.hexc('#9AA3AD')); c.fill()
    for k in range(3):
        a = ang + k*2*math.pi/3
        c.move_to(cx, cy); c.line_to(cx+50*math.cos(a), cy+50*math.sin(a))
        c.set_source_rgba(*g.hexc('#5F6770')); c.set_line_width(12); c.stroke()
    c.rectangle(cx+58, cy-22, 150, 44); c.set_source_rgba(*g.hexc('#C9CED4')); c.fill()
    c.rectangle(cx+58, cy-22, 150, 10); c.set_source_rgba(1, 1, 1, 0.35); c.fill()
    # carro porta-ferramenta
    g.rr(c, x+250, base_y-360, 90, 40, 6); c.set_source_rgba(*g.hexc('#2F5D50')); c.fill()
    c.rectangle(x+285, cy+22, 14, 22); c.set_source_rgba(*g.hexc('#2A2A2A')); c.fill()
    # proteção da placa (acrílico)
    g.rr(c, cx-70, cy-110, 150, 70, 6); c.set_source_rgba(0.85, 0.95, 1, 0.35); c.fill()

def cavacos(c, g, t, x, y, n=18):
    rnd = random.Random(9)
    for k in range(n):
        f = (t*1.4 + rnd.random()) % 1.0
        a = rnd.uniform(-2.6, -0.6)
        px = x + math.cos(a)*220*f; py = y + math.sin(a)*160*f + 260*f*f
        c.arc(px, py, 6, 0, 1.6*math.pi); c.set_source_rgba(0.95, 0.75, 0.35, 0.9*(1-f)); c.set_line_width(3); c.stroke()

def bancada(c, g, x0, x1):
    c.rectangle(x0, CHAO-300, x1-x0, 34); c.set_source_rgba(*g.hexc('#8A5A2B')); c.fill()
    for x in (x0+20, x1-50):
        c.rectangle(x, CHAO-266, 30, 266); c.set_source_rgba(*g.hexc('#3D4652')); c.fill()
    # morsa
    g.rr(c, x0+40, CHAO-370, 110, 70, 6); c.set_source_rgba(*g.hexc('#2B5BA8')); c.fill()

def compressor(c, g, x):
    g.rr(c, x, CHAO-210, 220, 150, 70); c.set_source_rgba(*g.hexc('#C62F2F')); c.fill()
    g.rr(c, x+10, CHAO-200, 200, 30, 15); c.set_source_rgba(1, 1, 1, 0.18); c.fill()
    g.rr(c, x+40, CHAO-300, 140, 90, 10); c.set_source_rgba(*g.hexc('#2E3238')); c.fill()
    c.arc(x+150, CHAO-330, 26, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 1); c.fill()   # manômetro
    c.arc(x+150, CHAO-330, 26, 0, 2*math.pi); c.set_source_rgba(0.2, 0.2, 0.2, 1); c.set_line_width(4); c.stroke()
    c.move_to(x+150, CHAO-330); c.line_to(x+164, CHAO-345); c.stroke()
    for wx in (x+40, x+180):
        c.arc(wx, CHAO-40, 30, 0, 2*math.pi); c.set_source_rgba(*g.hexc('#1E1E1E')); c.fill()

def enrolador(c, g, x, y):
    """enrolador de mangueira na parede."""
    c.arc(x, y, 70, 0, 2*math.pi); c.set_source_rgba(*g.hexc('#E8C21A')); c.fill()
    c.arc(x, y, 50, 0, 2*math.pi); c.set_source_rgba(*g.hexc('#1F6FB2')); c.set_line_width(14); c.stroke()
    c.arc(x, y, 14, 0, 2*math.pi); c.set_source_rgba(*g.hexc('#2E3238')); c.fill()

def mangueira(c, g, pts):
    c.move_to(*pts[0])
    if len(pts) == 4: c.curve_to(*pts[1], *pts[2], *pts[3])
    else:
        for p in pts[1:]: c.line_to(*p)
    c.set_source_rgba(*g.hexc('#1F6FB2')); c.set_line_width(12); c.stroke()

def pistola(c, g, x, y, ang=0, s=1.0):
    """pistola de ar: corpo, gatilho e bico. (x,y) = empunhadura; aponta para +x após rotação."""
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    g.rr(c, -14, -10, 30, 44, 6); c.set_source_rgba(*g.hexc('#2E3238')); c.fill()
    g.rr(c, -20, -26, 70, 22, 6); c.fill()
    c.rectangle(50, -20, 46, 10); c.set_source_rgba(*g.hexc('#B8BEC6')); c.fill()
    c.restore()
    return (x+96*s*math.cos(ang)+15*math.sin(ang), y+96*s*math.sin(ang)-15*math.cos(ang))

def jato(c, g, t, x0, y0, x1, y1, a=1.0):
    dx, dy = x1-x0, y1-y0; L = math.hypot(dx, dy) or 1
    nx, ny = -dy/L, dx/L
    for k in range(9):
        f = ((t*3 + k/9) % 1.0)
        off = (k % 3 - 1)*10*f
        sx, sy = x0+dx*f*0.8+nx*off, y0+dy*f*0.8+ny*off
        c.move_to(sx, sy); c.line_to(sx+dx*0.2, sy+dy*0.2)
        c.set_source_rgba(1, 1, 1, 0.8*a*(1-f*0.5)); c.set_line_width(5); c.stroke()

def poeira(c, g, t, x, y, a=1.0, seed=4):
    rnd = random.Random(seed)
    for k in range(26):
        f = (t*1.1 + rnd.random()) % 1.0
        ang = rnd.uniform(0, 2*math.pi)
        px = x+math.cos(ang)*150*f; py = y+math.sin(ang)*120*f-40*f
        c.arc(px, py, 4+16*f, 0, 2*math.pi); c.set_source_rgba(0.85, 0.82, 0.74, 0.45*a*(1-f)); c.fill()

def sujeira(c, g, x, s, olhar=1):
    """cavaco e pó grudados no uniforme."""
    rnd = random.Random(21)
    for k in range(34):
        lx = rnd.uniform(-58, 58); ly = rnd.uniform(-460, -120)
        c.arc(x+lx*s*olhar, CHAO+ly*s, rnd.uniform(3, 6), 0, 2*math.pi)
        c.set_source_rgba(0.85, 0.72, 0.45, 0.9); c.fill()

def oculos(c, g, x, s, olhar=1, y=CHAO):
    c.save(); c.translate(x, y); c.scale(s*olhar, s)
    g.rr(c, -6, -540, 66, 26, 10); c.set_source_rgba(0.15, 0.2, 0.25, 0.85); c.fill()
    g.rr(c, -2, -537, 58, 12, 6); c.set_source_rgba(0.6, 0.85, 1, 0.5); c.fill()
    c.restore()

def protetor_facial(c, g, x, s, olhar=1):
    c.save(); c.translate(x, CHAO); c.scale(s*olhar, s)
    c.move_to(-20, -556); c.line_to(72, -556); c.curve_to(82, -520, 82, -470, 66, -448); c.line_to(-20, -448); c.close_path()
    c.set_source_rgba(0.75, 0.92, 1, 0.38); c.fill_preserve()
    c.set_source_rgba(0.9, 0.97, 1, 0.8); c.set_line_width(4); c.stroke()
    c.restore()

def trabalhador(c, g, x, pose, t, olhar=1, ang=0, capacete='#FFFFFF', y=CHAO):
    g.trabalhador(c, x, y, ESC, pose, t, cinto=False, uniforme=UNI, calca=CALCA, colete=None,
                  capacete=capacete, ang=ang, olhar=olhar)

def braco_pistola(c, g, x, t, olhar=1, mira='peito'):
    """antebraço dobrado segurando a pistola. mira='peito' aponta o jato para o próprio corpo."""
    s = ESC
    L = lambda lx, ly: (x+lx*s*olhar, CHAO+ly*s)
    c.save(); c.set_line_cap(1); c.set_line_width(30*s); c.set_source_rgba(*g.hexc(UNI))
    c.move_to(*L(58, -440)); c.line_to(*L(110, -350)); c.line_to(*L(130, -420)); c.stroke(); c.restore()
    hx, hy = L(130, -428)
    c.arc(hx, hy, 18*s, 0, 2*math.pi); c.set_source_rgba(*g.hexc(PELE)); c.fill()
    # pistola apontada de volta para o corpo (olhar=1: aponta para a esquerda, para o peito)
    a = math.pi + 0.35 if olhar == 1 else -0.35
    if mira == 'braco': a = math.pi*0.62 if olhar == 1 else math.pi*0.38
    bx, by = pistola(c, g, hx, hy, a, 0.8)
    return (hx, hy), (bx, by)

# ---------------- ícones de risco ----------------
def icone(c, g, t, cx, cy, desenho, rotulo, atraso=0):
    u = g.eback((t-0.5-atraso)/0.5)
    if u <= 0: return
    c.save(); c.translate(cx, cy); c.scale(max(0.01, u), max(0.01, u))
    c.arc(0, 0, 92, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 0.96); c.fill()
    desenho(c, g)
    c.arc(0, 0, 92, 0, 2*math.pi); c.set_source_rgba(*g.hexc('#D62828')); c.set_line_width(12); c.stroke()
    c.restore()
    if u > 0.9:
        g.rr(c, cx-130, cy+108, 260, 54, 8); c.set_source_rgba(*g.hexc('#2A2622')); c.fill()
        g.text(c, rotulo, cx, cy+146, 30, '#FFFFFF', align='c')

def _olho(c, g):
    c.move_to(-60, 0); c.curve_to(-25, -42, 25, -42, 60, 0); c.curve_to(25, 42, -25, 42, -60, 0); c.close_path()
    c.set_source_rgba(*g.hexc('#2A2622')); c.set_line_width(8); c.stroke()
    c.arc(0, 0, 18, 0, 2*math.pi); c.fill()

def _ouvido(c, g):
    c.set_source_rgba(*g.hexc('#2A2622')); c.set_line_width(9)
    c.arc(4, -8, 36, math.pi*0.85, math.pi*2.25); c.stroke()
    c.move_to(38, 6); c.curve_to(30, 40, 4, 34, -2, 52); c.stroke()
    c.arc(6, -6, 14, math.pi*0.9, math.pi*2.1); c.stroke()

def _gota(c, g):
    c.move_to(0, -54); c.curve_to(30, -14, 42, 6, 42, 22); c.arc(0, 22, 42, 0, math.pi); c.curve_to(-42, 6, -30, -14, 0, -54)
    c.close_path(); c.set_source_rgba(*g.hexc('#C62F2F')); c.fill()

# ---------------- placas ----------------
def placa(c, g, x, y, w, l1, l2, cor='#C62F2F'):
    g.rr(c, x, y, w, 120, 8); c.set_source_rgba(1, 1, 1, 1); c.fill()
    g.rr(c, x, y, w, 50, 8); c.set_source_rgba(*g.hexc(cor)); c.fill()
    g.text(c, l1, x+w/2, y+37, 30, '#FFFFFF', align='c')
    g.text(c, l2, x+w/2, y+96, 30, '#2A2622', align='c')

def aspirador(c, g, x):
    g.rr(c, x, CHAO-170, 120, 170, 24); c.set_source_rgba(*g.hexc('#E8C21A')); c.fill()
    g.rr(c, x+14, CHAO-200, 92, 40, 12); c.set_source_rgba(*g.hexc('#2E3238')); c.fill()

def escova(c, g, x, y):
    c.rectangle(x-6, y-60, 12, 60); c.set_source_rgba(*g.hexc('#8A5A2B')); c.fill()
    g.rr(c, x-26, y, 52, 22, 4); c.set_source_rgba(*g.hexc('#2E3238')); c.fill()
    for k in range(-20, 24, 8):
        c.move_to(x+k, y+22); c.line_to(x+k, y+40); c.set_source_rgba(*g.hexc('#2E3238')); c.set_line_width(3); c.stroke()

# ---------------- cena ----------------
def desenhar(c, t, quadro, g):
    parede(c, g, t)
    piso(c, g)
    torno(c, g, 30, t, girando=quadro == 'usinando')
    compressor(c, g, 830)
    enrolador(c, g, 940, 860)

    if quadro == 'correto':
        placa(c, g, 470, 650, 560, 'AR COMPRIMIDO', 'NUNCA NO CORPO')
        bancada(c, g, 640, 1050)
        mangueira(c, g, [(940, 910), (940, 1050), (900, 1120), (880, 1150)])
        # colega usa o ar só na peça, de protetor facial
        trabalhador(c, g, 870, 'normal', t, olhar=-1, capacete='#F2B705')
        protetor_facial(c, g, 870, ESC, -1)
        pistola(c, g, 800, CHAO-300, math.pi+0.3, 0.8)
        c.rectangle(650, CHAO-345, 70, 45); c.set_source_rgba(*g.hexc('#C9CED4')); c.fill()   # peça na morsa
        jato(c, g, t, 722, CHAO-318, 690, CHAO-322, 0.7)
        # trabalhador limpa a roupa com escova, aspirador ao lado
        trabalhador(c, g, 480, 'normal', t, olhar=1)
        oculos(c, g, 480, ESC, 1)
        aspirador(c, g, 560)
        escova(c, g, 545+10*math.sin(t*6), CHAO-330)
        return

    mangueira(c, g, [(940, 910), (940, 1180), (760, 1260), (700, 1200)] if quadro in ('jato', 'lesao', 'sujo') else
              [(940, 910), (940, 1000), (930, 1060), (925, 1080)])
    if quadro not in ('jato', 'lesao', 'sujo'):
        pistola(c, g, 910, 1100, math.pi/2, 0.8)

    if quadro == 'vazio':
        return
    if quadro == 'usinando':
        trabalhador(c, g, 560, 'puxa', t, olhar=-1)
        oculos(c, g, 560, ESC, -1)
        cavacos(c, g, t, 330, CHAO-420)
        sujeira(c, g, 560, ESC, -1)
    elif quadro == 'sujo':
        trabalhador(c, g, 560, 'normal', t, olhar=1)
        oculos(c, g, 560, ESC, 1)
        sujeira(c, g, 560, ESC, 1)
        pistola(c, g, 700, 1200, math.pi/2, 0.8)
        p = (math.sin(t*5)+1)/2
        c.arc(712, 1240, 60+8*p, 0, 2*math.pi); c.set_source_rgba(1, 0.85, 0.2, 0.35+0.3*p); c.set_line_width(6); c.stroke()
    elif quadro == 'jato':
        trabalhador(c, g, 560, 'normal', t, olhar=1)
        oculos(c, g, 560, ESC, 1)
        sujeira(c, g, 560, ESC, 1)
        (hx, hy), (bx, by) = braco_pistola(c, g, 560, t, 1)
        mangueira(c, g, [(940, 910), (940, 1180), (760, 1300), (hx+4, hy+20)])
        jato(c, g, t, bx, by, 560+10, CHAO-400*ESC)
        poeira(c, g, t, 560, CHAO-380*ESC)
    elif quadro == 'lesao':
        inc = 0.12*g.eout(t/0.5)
        trabalhador(c, g, 560, 'normal', t, olhar=1, ang=-inc)
        sujeira(c, g, 560, ESC, 1)
        pistola(c, g, 690, CHAO-10, 0.1, 0.8)
        mangueira(c, g, [(940, 910), (940, 1180), (800, 1420), (690, CHAO-10)])
        # ponto de lesão no pescoço/braço
        p = (math.sin(t*7)+1)/2
        px, py = 560-30, CHAO-445*ESC
        for k in range(3):
            c.arc(px, py, 22+k*22+10*p, 0, 2*math.pi); c.set_source_rgba(0.85, 0.1, 0.1, 0.55-0.15*k); c.set_line_width(6); c.stroke()
        c.arc(px, py, 14, 0, 2*math.pi); c.set_source_rgba(0.85, 0.1, 0.1, 0.9); c.fill()
    elif quadro == 'perigo':
        trabalhador(c, g, 820, 'aponta', t, olhar=-1, capacete='#F2B705')
        icone(c, g, t, 210, 760, _olho, 'OLHOS')
        icone(c, g, t, 450, 980, _ouvido, 'OUVIDOS', 0.25)
        icone(c, g, t, 210, 1200, _gota, 'PELE E SANGUE', 0.5)
