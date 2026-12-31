"""Cenário do caso 46 – A rede de proteção rasgada (NR-18).
Obra de prédio residencial no fim da tarde: estrutura de concreto com alvenaria em andamento,
andaime tubular encostado na fachada, rede de proteção horizontal (bandeja) presa ao andaime,
calçada de passagem embaixo. Uniforme cinza, colete laranja, capacete branco.
No erro, a rede tem um rasgo que ninguém inspecionou: o bloco escapa da mão do pedreiro,
atravessa o rasgo e cai na passagem, que não estava isolada.
No jeito certo, a rede está inteira e inspecionada (etiqueta verde), a área de baixo está
isolada com cones e fita zebrada e o pedreiro trabalha com cinto ancorado.
Quadros: vazio, trabalho, queda, rasgo, passagem, inspecao, correto.
"""
import math

ETIQUETA_Y = 330
CHAO = 1460
ESC = 0.5
UNI, CALCA, COLETE = '#5B6470', '#2C333D', '#FF7A1A'
AND_X0, AND_X1 = 560, 760          # torre do andaime
PLAT_TOP, PLAT_MEIO = 760, 1150    # plataformas
REDE_Y = 1040                      # rede horizontal
REDE_X0, REDE_X1 = 760, 1020
RASGO = (830, 905)
BLOCO_INI = (800, 578)
BLOCO_FIM = (868, CHAO)

# ---------------- ambiente ----------------
def ceu(c, g, t):
    import cairo
    grad = cairo.LinearGradient(0, 0, 0, CHAO)
    grad.add_color_stop_rgb(0, *g.hexc('#5F8FC9')[:3]); grad.add_color_stop_rgb(0.6, *g.hexc('#A9C8E6')[:3]); grad.add_color_stop_rgb(1, *g.hexc('#F1D8B4')[:3])
    c.rectangle(0, 0, g.W, CHAO); c.set_source(grad); c.fill()
    c.arc(930, 470, 70, 0, 2*math.pi); c.set_source_rgba(1, 0.9, 0.68, 0.85); c.fill()
    for k, (x0, y0) in enumerate(((160, 420), (700, 300))):
        x = (x0+t*8*(k+1)) % (g.W+300)-150
        c.set_source_rgba(1, 1, 1, 0.5)
        for dx, dy, r in ((0, 0, 36), (42, -12, 46), (88, 0, 34)):
            c.arc(x+dx, y0+dy, r, 0, 2*math.pi); c.fill()
    # prédios vizinhos ao fundo
    c.set_source_rgba(*g.hexc('#8FA3B8'))
    for x, w, h in ((760, 120, 380), (890, 170, 300), (1000, 120, 440)):
        c.rectangle(x, CHAO-h-200, w, h+200); c.fill()

def predio(c, g):
    # estrutura de concreto (pilares e lajes) com alvenaria nos andares de baixo
    c.rectangle(30, 470, AND_X0-40, CHAO-470); c.set_source_rgba(*g.hexc('#B8B2A8')); c.fill()
    for y in (470, 760, 1150):
        c.rectangle(10, y-6, AND_X0-10, 30); c.set_source_rgba(*g.hexc('#9C968C')); c.fill()
    for x in (30, 270, AND_X0-40):
        c.rectangle(x, 470, 34, CHAO-470); c.set_source_rgba(*g.hexc('#A39D93')); c.fill()
    # alvenaria de blocos (andar do meio, parcial) e térreo completo
    c.set_source_rgba(*g.hexc('#B5653E'))
    for y0, y1, xmax in ((790, 1144, 470), (1180, CHAO, AND_X0-40)):
        for row, y in enumerate(range(y0, y1, 40)):
            off = 0 if row % 2 == 0 else 40
            for x in range(64+off-40, xmax, 80):
                xa = max(64, x); xb = min(xmax, x+76)
                if xb > xa and not (y0 == 1180 and 300 < x < 420):
                    c.rectangle(xa, y, xb-xa, 36); c.fill()
    # vão de porta no térreo
    c.rectangle(304, 1220, 120, CHAO-1220); c.set_source_rgba(*g.hexc('#4A463F')); c.fill()
    # pilha de blocos na laje de cima
    c.set_source_rgba(*g.hexc('#B5653E'))
    for i in range(3):
        for j in range(3-i):
            c.rectangle(380+j*52+i*26, PLAT_TOP-6-36*(i+1), 48, 34); c.fill()

def andaime(c, g):
    tubo = '#C9CED6'
    c.set_source_rgba(*g.hexc(tubo)); c.set_line_width(10)
    for x in (AND_X0+10, AND_X1-10):
        c.move_to(x, PLAT_TOP-210); c.line_to(x, CHAO); c.stroke()
    for y in (PLAT_TOP, PLAT_MEIO, CHAO-20):
        c.move_to(AND_X0, y); c.line_to(AND_X1, y); c.stroke()
    c.set_line_width(6)
    c.move_to(AND_X0+10, PLAT_MEIO); c.line_to(AND_X1-10, PLAT_TOP); c.stroke()
    c.move_to(AND_X0+10, CHAO-20); c.line_to(AND_X1-10, PLAT_MEIO); c.stroke()
    # pranchas
    for y in (PLAT_TOP, PLAT_MEIO):
        c.rectangle(AND_X0, y-14, AND_X1-AND_X0, 16); c.set_source_rgba(*g.hexc('#A6743F')); c.fill()
    # guarda-corpo com rodapé no lado externo
    c.set_source_rgba(*g.hexc('#F2B705')); c.set_line_width(8)
    x = AND_X1-10
    c.move_to(x, PLAT_TOP-200); c.line_to(x, PLAT_TOP); c.stroke()
    for y in (PLAT_TOP-200, PLAT_TOP-110):
        c.move_to(AND_X0+10, y); c.line_to(x, y); c.stroke()
    c.rectangle(AND_X0+10, PLAT_TOP-40, AND_X1-AND_X0-20, 26); c.set_source_rgba(*g.hexc('#E0A800')); c.fill()
    # sapatas
    for xx in (AND_X0+10, AND_X1-10):
        c.rectangle(xx-26, CHAO-10, 52, 12); c.set_source_rgba(*g.hexc('#5C6168')); c.fill()

def malha(c, g, x0, x1, y, rasgada, t, treme=0.0):
    """rede vista em leve perspectiva; rasgada = abre o vão entre RASGO."""
    sag = lambda x: y+22*math.sin(math.pi*(x-x0)/(x1-x0))
    prof = 46
    c.save()
    c.set_source_rgba(*g.hexc('#1F6F43')); c.set_line_width(3)
    def fora(x): return rasgada and RASGO[0] < x < RASGO[1]
    step = 16
    for x in range(int(x0), int(x1)+1, step):
        if fora(x) or fora(x+step): continue
        w = math.sin(t*30)*treme*(1 if (x//step) % 2 else -1)
        c.move_to(x, sag(x)+w); c.line_to(x+prof*0.25, sag(x)+prof+w); c.stroke()
    for k in range(0, prof+1, 12):
        segs = [(x0, x1)] if not rasgada else [(x0, RASGO[0]), (RASGO[1], x1)]
        for a, b in segs:
            c.move_to(a+k*0.25, sag(a)+k)
            xx = a
            while xx < b:
                xx = min(b, xx+10); c.line_to(xx+k*0.25, sag(xx)+k)
            c.stroke()
    if rasgada:
        # pontas desfiadas
        c.set_source_rgba(*g.hexc('#1F6F43')); c.set_line_width(3)
        for side, xs in ((1, RASGO[0]), (-1, RASGO[1])):
            for k in range(0, prof, 9):
                ln = 10+(k*7 % 14)
                c.move_to(xs+k*0.25, sag(xs)+k); c.line_to(xs+k*0.25+side*ln, sag(xs)+k+8+math.sin(t*3+k)*3); c.stroke()
    # cabo de borda e mão-francesa
    c.set_source_rgba(*g.hexc('#2E3238')); c.set_line_width(6)
    c.move_to(x0, sag(x0)); c.line_to(x1, sag(x1)); c.stroke()
    c.move_to(x1, sag(x1)); c.line_to(x1+prof*0.25, sag(x1)+prof); c.stroke()
    c.set_source_rgba(*g.hexc('#C9CED6')); c.set_line_width(8)
    c.move_to(AND_X1-10, y+150); c.line_to(x1, sag(x1)+4); c.stroke()
    c.move_to(AND_X1-10, y-120); c.line_to(x1, sag(x1)-4); c.stroke()
    c.restore()

def chao(c, g, isolado=False):
    c.rectangle(0, CHAO, g.W, g.H-CHAO); c.set_source_rgba(*g.hexc('#6E6A63')); c.fill()
    c.rectangle(AND_X1+20, CHAO, g.W, 26); c.set_source_rgba(*g.hexc('#A9A49B')); c.fill()  # calçada
    c.set_source_rgba(*g.hexc('#8C877E'))
    for x in range(AND_X1+20, g.W, 90): c.rectangle(x, CHAO, 3, 26); c.fill()
    # carrinho de mão encostado
    if not isolado:
        c.set_source_rgba(*g.hexc('#2F6FB0'))
        c.move_to(110, 1380); c.line_to(250, 1380); c.line_to(225, 1430); c.line_to(130, 1430); c.close_path(); c.fill()
        c.arc(150, 1440, 18, 0, 2*math.pi); c.set_source_rgba(*g.hexc('#202226')); c.fill()

def cones(c, g):
    for x in (790, 900, 1010):
        c.move_to(x-26, CHAO); c.line_to(x, CHAO-90); c.line_to(x+26, CHAO); c.close_path(); c.set_source_rgba(*g.hexc('#FF6A13')); c.fill()
        c.rectangle(x-17, CHAO-55, 34, 12); c.set_source_rgba(1, 1, 1, 1); c.fill()
        c.rectangle(x-32, CHAO-6, 64, 8); c.set_source_rgba(*g.hexc('#2B2E33')); c.fill()
    # fita zebrada entre os cones
    for xa, xb in ((790, 900), (900, 1010)):
        n = 6
        for i in range(n):
            a = xa+(xb-xa)*i/n; b = xa+(xb-xa)*(i+1)/n
            c.move_to(a, CHAO-80+4*math.sin(i)); c.line_to(b, CHAO-80+4*math.sin(i+1))
            c.set_source_rgba(*(g.hexc('#D62828') if i % 2 else (1, 1, 1, 1))); c.set_line_width(9); c.stroke()
    g.rr(c, 820, 1250, 170, 84, 8); c.set_source_rgba(*g.hexc('#F5C518')); c.fill()
    c.rectangle(903, 1334, 6, 36); c.set_source_rgba(*g.hexc('#2B2E33')); c.fill()
    g.text(c, 'ÁREA', 905, 1286, 28, '#111111', align='c')
    g.text(c, 'ISOLADA', 905, 1320, 28, '#111111', align='c')

def bloco(c, g, x, y, ang=0):
    c.save(); c.translate(x, y); c.rotate(ang)
    c.rectangle(-24, -16, 48, 32); c.set_source_rgba(*g.hexc('#B5653E')); c.fill()
    c.rectangle(-14, -8, 10, 16); c.rectangle(4, -8, 10, 16); c.set_source_rgba(*g.hexc('#7E3F22')); c.fill()
    c.restore()

def pedreiro(c, g, x, y, pose, t, cinto=False, olhar=1, s=ESC, colete=COLETE):
    g.trabalhador(c, x, y, s, pose, t, cinto=cinto, uniforme=UNI, calca=CALCA, colete=colete, olhar=olhar)

def lupa(c, g, t):
    """lente ampliando o rasgo da rede."""
    u = g.eback((t-0.5)/0.5)
    if u <= 0: return
    cx, cy, r = 360, 640, 170
    c.save()
    c.set_source_rgba(1, 1, 1, 0.9); c.set_line_width(5)
    c.move_to(cx+r*0.7, cy+r*0.7); c.line_to(RASGO[0]+20, REDE_Y+10); c.stroke()
    c.translate(cx, cy); c.scale(max(0.01, u), max(0.01, u))
    c.arc(0, 0, r, 0, 2*math.pi); c.set_source_rgba(*g.hexc('#E9EEF2')); c.fill_preserve(); c.clip()
    c.set_source_rgba(*g.hexc('#1F6F43')); c.set_line_width(7)
    for k in range(-r, r+1, 34):
        for sgn in (1, -1):
            c.move_to(-r, k*sgn); c.line_to(r, k*sgn+2*r*sgn*0.0); c.stroke()
            c.move_to(k, -r); c.line_to(k, r); c.stroke()
    # buraco
    c.new_path(); c.save(); c.scale(1, 0.75); c.arc(10, 10, 78, 0, 2*math.pi); c.restore()
    c.set_source_rgba(*g.hexc('#6E6A63')); c.fill()
    c.set_source_rgba(*g.hexc('#1F6F43')); c.set_line_width(6)
    for a in range(0, 360, 30):
        ra = math.radians(a)
        c.move_to(10+78*math.cos(ra), 10+58*math.sin(ra)); c.line_to(10+52*math.cos(ra+0.2), 10+38*math.sin(ra+0.2)); c.stroke()
    c.reset_clip()
    c.arc(0, 0, r, 0, 2*math.pi); c.set_source_rgba(*g.hexc('#D62828')); c.set_line_width(14); c.stroke()
    c.restore()

def ficha(c, g, t, ok=False):
    u = g.eout((t-0.4)/0.5)
    if u <= 0: return
    x, y, w, h = 80, 470, 420, 400
    c.save(); c.translate(0, (1-u)*60)
    g.rr(c, x, y, w, h, 14); c.set_source_rgba(1, 1, 1, 0.97*u); c.fill()
    g.rr(c, x+150, y-18, 120, 36, 8); c.set_source_rgba(*g.hexc('#5C6168', u)); c.fill()
    g.text(c, 'INSPEÇÃO DA REDE', x+w/2, y+62, 34, '#14213D', align='c', a=u)
    itens = ('Malha sem rasgo', 'Fixação nas pontas', 'Cabo de borda', 'Data e assinatura')
    for i, it in enumerate(itens):
        yy = y+120+i*62
        c.rectangle(x+30, yy-28, 34, 34); c.set_source_rgba(*g.hexc('#14213D', u)); c.set_line_width(4); c.stroke()
        g.text(c, it, x+82, yy, 28, '#333333', bold=False, a=u)
        if ok:
            c.move_to(x+36, yy-12); c.line_to(x+46, yy-2); c.line_to(x+62, yy-26)
            c.set_source_rgba(*g.hexc('#2E7D32', u)); c.set_line_width(6); c.stroke()
    if not ok:
        v = g.cl((t-1.0)/0.3)
        if v > 0:
            c.save(); c.translate(x+w/2, y+h-38); c.rotate(-0.08); s = 1.3-0.3*v; c.scale(s, s)
            g.rr(c, -170, -34, 340, 60, 8); c.set_source_rgba(*g.hexc('#D62828', v)); c.set_line_width(6); c.stroke()
            g.text(c, 'EM BRANCO', 0, 12, 38, '#D62828', align='c', a=v)
            c.restore()
    c.restore()

def selo_ok(c, g, t):
    u = g.eback((t-0.5)/0.5)
    if u <= 0: return
    c.save(); c.translate(890, 930); c.scale(max(0.01, u), max(0.01, u))
    g.rr(c, -120, -36, 240, 72, 12); c.set_source_rgba(*g.hexc('#2E7D32')); c.fill()
    g.text(c, 'INSPECIONADA', 0, 12, 30, '#FFFFFF', align='c')
    c.restore()

# ---------------- montagem ----------------
def desenhar(c, t, quadro, g):
    ceu(c, g, t); predio(c, g); chao(c, g, isolado=quadro == 'correto'); andaime(c, g)
    rasgada = quadro != 'correto'
    treme = 0.0
    if quadro == 'queda':
        u = g.cl((t-0.3)/1.1)
        yb = BLOCO_INI[1]+(BLOCO_FIM[1]-16-BLOCO_INI[1])*u*u
        if abs(yb-REDE_Y) < 60: treme = 4.0
    malha(c, g, REDE_X0, REDE_X1, REDE_Y, rasgada, t, treme)
    if quadro == 'correto':
        # linha de vida acima da plataforma e cinto ancorado
        c.set_source_rgba(*g.hexc('#F2B705')); c.rectangle(AND_X0+4, 420, 14, PLAT_TOP-420); c.fill()
        c.move_to(AND_X0+10, 440); c.line_to(AND_X1-10, 440); c.set_source_rgba(*g.hexc('#6E7681')); c.set_line_width(7); c.stroke()
        x = 660
        c.move_to(x, PLAT_TOP-ESC*430); c.curve_to(x+6, 520, x-6, 480, x, 446)
        c.set_source_rgba(*g.hexc('#2E7D32')); c.set_line_width(6); c.stroke()
        c.arc(x, 446, 10, 0, 2*math.pi); c.set_source_rgba(*g.hexc('#9AA3AD')); c.set_line_width(4); c.stroke()
        pedreiro(c, g, x, PLAT_TOP-14, 'normal', t, cinto=True)
        cones(c, g); selo_ok(c, g, t)
    elif quadro == 'trabalho':
        pedreiro(c, g, 690, PLAT_TOP-14, 'puxa', t)
        bloco(c, g, *BLOCO_INI)
    elif quadro == 'queda':
        pedreiro(c, g, 690, PLAT_TOP-14, 'bracos', t)
        u = g.cl((t-0.3)/1.1)
        x = BLOCO_INI[0]+(BLOCO_FIM[0]-BLOCO_INI[0])*u
        y = BLOCO_INI[1]+(BLOCO_FIM[1]-16-BLOCO_INI[1])*u*u
        if 0.05 < u < 0.99:
            c.set_source_rgba(1, 1, 1, 0.7); c.set_line_width(4)
            for k in range(3):
                c.move_to(x-14+k*14, y-40); c.line_to(x-14+k*14, y-110); c.stroke()
        bloco(c, g, x, y, ang=2.4*u)
        if u >= 1: poeira(c, g, t-1.4, BLOCO_FIM[0])
    elif quadro == 'rasgo':
        pedreiro(c, g, 690, PLAT_TOP-14, 'normal', t)
        lupa(c, g, t)
    elif quadro == 'passagem':
        pedreiro(c, g, 690, PLAT_TOP-14, 'normal', t)
        bloco(c, g, BLOCO_FIM[0], BLOCO_FIM[1]-16, ang=0.3)
        poeira(c, g, 0.5, BLOCO_FIM[0])
        pedreiro(c, g, 990, CHAO, 'pare', t, olhar=-1, s=0.42, colete=None)
        # seta mostrando a passagem livre por baixo da rede
        a = g.cl((t-0.6)/0.4)
        c.set_source_rgba(*g.hexc('#D62828', a)); c.set_line_width(8)
        c.move_to(780, 1400); c.line_to(950, 1400); c.stroke()
        c.move_to(950, 1400); c.line_to(928, 1384); c.line_to(928, 1416); c.close_path(); c.fill()
    elif quadro == 'inspecao':
        pedreiro(c, g, 690, PLAT_TOP-14, 'normal', t)
        ficha(c, g, t)
    else:  # vazio
        pedreiro(c, g, 690, PLAT_TOP-14, 'normal', t)

def poeira(c, g, tt, x):
    k = g.cl(tt/0.8) if tt > 0 else 0.6
    for i, dx in enumerate((-40, -14, 16, 44)):
        c.arc(x+dx, CHAO-14-k*20, 14+k*16, 0, 2*math.pi)
        c.set_source_rgba(0.78, 0.74, 0.68, 0.55*(1-0.5*k)); c.fill()
    c.set_source_rgba(0.25, 0.22, 0.2, 0.8); c.set_line_width(3)
    for dx in (-30, 0, 30):
        c.move_to(x+dx, CHAO+4); c.line_to(x+dx*1.6, CHAO+20); c.stroke()
