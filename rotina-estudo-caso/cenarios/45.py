"""Cenário do caso 45 – O CA vencido (NR-6).
Sala de preparo de produtos químicos ao lado do almoxarifado de uma indústria, começo da manhã:
parede de azulejo verde-água, luz fluorescente fria, piso epóxi cinza com faixa amarela,
prateleira de EPI à esquerda, bancada de diluição com bombona de produto corrosivo à direita.
Uniforme azul-petróleo, avental de PVC amarelo e óculos de proteção na diluição.
No erro, a luva comprada sem CA válido rompe e o produto atinge a mão.
No jeito certo, o CA é consultado e aparece válido, a luva certa traz o número do CA
e o lava-olhos fica ao lado da bancada.
Quadros: vazio, compra, vencido, uso, falha, porque, correto.
"""
import math, random

ETIQUETA_Y = 330
CHAO = 1460
ESC = 0.72
UNI, CALCA = '#1F5E6B', '#22313A'
PELE = '#D9A27A'
LUVA_RUIM = '#9FB7C9'     # luva fina comprada sem CA
LUVA_BOA = '#2E8B57'      # luva nitrílica com CA válido
AVENTAL = '#F2C230'

# ---------------- ambiente ----------------
def parede(c, g, t):
    import cairo
    grad = cairo.LinearGradient(0, 0, 0, CHAO)
    grad.add_color_stop_rgb(0, *g.hexc('#7FA9A4')[:3]); grad.add_color_stop_rgb(1, *g.hexc('#B9D6CF')[:3])
    c.rectangle(0, 0, g.W, CHAO); c.set_source(grad); c.fill()
    # azulejos
    c.set_source_rgba(1, 1, 1, 0.18); c.set_line_width(2)
    for y in range(700, CHAO, 80):
        c.move_to(0, y); c.line_to(g.W, y); c.stroke()
    for x in range(0, g.W, 80):
        c.move_to(x, 700); c.line_to(x, CHAO); c.stroke()
    # faixa de pintura acima do azulejo
    c.rectangle(0, 690, g.W, 12); c.set_source_rgba(*g.hexc('#4F7F7A')); c.fill()
    # luminárias fluorescentes
    for x in (150, 640):
        g.rr(c, x, 120, 300, 26, 8); c.set_source_rgba(*g.hexc('#E9F4F6')); c.fill()
        c.move_to(x, 146); c.line_to(x+300, 146); c.line_to(x+420, 700); c.line_to(x-120, 700); c.close_path()
        c.set_source_rgba(0.9, 1, 1, 0.05+0.01*math.sin(t*9)); c.fill()
    # rodapé
    c.rectangle(0, CHAO-40, g.W, 40); c.set_source_rgba(*g.hexc('#4F7F7A')); c.fill()

def piso(c, g):
    c.rectangle(0, CHAO, g.W, g.H-CHAO); c.set_source_rgba(*g.hexc('#8A9196')); c.fill()
    c.rectangle(0, CHAO+80, g.W, 20); c.set_source_rgba(*g.hexc('#E8C21A')); c.fill()
    c.rectangle(0, CHAO, g.W, 8); c.set_source_rgba(1, 1, 1, 0.12); c.fill()

def prateleira(c, g):
    """estante de EPI do almoxarifado, à esquerda."""
    x0, x1 = 20, 300
    for x in (x0, x1-16):
        c.rectangle(x, 560, 16, CHAO-560); c.set_source_rgba(*g.hexc('#3E4B55')); c.fill()
    cores = [('#E8E4DA', 'LUVAS'), ('#F2F2F2', 'ÓCULOS'), ('#E8E4DA', 'AVENTAL')]
    for i, y in enumerate((700, 930, 1160)):
        c.rectangle(x0, y, x1-x0, 14); c.set_source_rgba(*g.hexc('#3E4B55')); c.fill()
        cor, rot = cores[i]
        for k in range(2):
            bx = x0+24+k*130
            g.rr(c, bx, y-110, 110, 110, 6); c.set_source_rgba(*g.hexc('#C9A877')); c.fill()
            g.rr(c, bx+10, y-80, 90, 34, 4); c.set_source_rgba(*g.hexc(cor)); c.fill()
            g.text(c, rot, bx+55, y-56, 18, '#2A2622', align='c')

def bancada(c, g, x0=600, x1=1060):
    c.rectangle(x0, CHAO-330, x1-x0, 30); c.set_source_rgba(*g.hexc('#C7CDD1')); c.fill()
    c.rectangle(x0, CHAO-300, x1-x0, 10); c.set_source_rgba(0, 0, 0, 0.15); c.fill()
    for x in (x0+20, x1-46):
        c.rectangle(x, CHAO-300, 26, 300); c.set_source_rgba(*g.hexc('#5A646C')); c.fill()

def losango_corrosivo(c, g, cx, cy, r):
    c.move_to(cx, cy-r); c.line_to(cx+r, cy); c.line_to(cx, cy+r); c.line_to(cx-r, cy); c.close_path()
    c.set_source_rgba(1, 1, 1, 1); c.fill_preserve(); c.set_source_rgba(0.1, 0.1, 0.1, 1); c.set_line_width(4); c.stroke()
    c.rectangle(cx-r*0.5, cy, r, r*0.42); c.set_source_rgba(0.1, 0.1, 0.1, 1); c.fill()
    for dx in (-r*0.25, r*0.2):
        c.move_to(cx+dx, cy-r*0.45); c.line_to(cx+dx, cy-r*0.1); c.set_line_width(5); c.stroke()

def bombona(c, g, x):
    g.rr(c, x, CHAO-560, 150, 230, 24); c.set_source_rgba(*g.hexc('#1F5FA8')); c.fill()
    g.rr(c, x+50, CHAO-590, 50, 34, 6); c.set_source_rgba(*g.hexc('#16467D')); c.fill()
    g.rr(c, x+14, CHAO-520, 122, 130, 6); c.set_source_rgba(1, 1, 1, 0.92); c.fill()
    losango_corrosivo(c, g, x+75, CHAO-470, 38)
    g.text(c, 'CORROSIVO', x+75, CHAO-404, 18, '#2A2622', align='c')

def balde(c, g, x, t, respingo=0):
    c.move_to(x-60, CHAO-430); c.line_to(x+60, CHAO-430); c.line_to(x+48, CHAO-330); c.line_to(x-48, CHAO-330); c.close_path()
    c.set_source_rgba(*g.hexc('#E8E8E8')); c.fill()
    c.rectangle(x-60, CHAO-436, 120, 10); c.set_source_rgba(*g.hexc('#9AA3AD')); c.fill()
    c.save(); c.scale(1, 0.3); c.arc(x, (CHAO-428)/0.3, 54, 0, 2*math.pi); c.restore()
    c.set_source_rgba(0.55, 0.85, 0.65, 0.9); c.fill()
    if respingo:
        rnd = random.Random(3)
        for k in range(14):
            f = ((t*1.6 + rnd.random()) % 1.0)
            a = rnd.uniform(-2.8, -0.4)
            px = x + math.cos(a)*140*f; py = CHAO-440 + math.sin(a)*140*f + 200*f*f
            c.arc(px, py, 7, 0, 2*math.pi); c.set_source_rgba(0.45, 0.85, 0.55, 0.9*(1-f)*respingo); c.fill()

def lava_olhos(c, g, x):
    c.rectangle(x, CHAO-560, 18, 560); c.set_source_rgba(*g.hexc('#2E9E4F')); c.fill()
    g.rr(c, x-50, CHAO-580, 118, 30, 10); c.set_source_rgba(*g.hexc('#2E9E4F')); c.fill()
    g.rr(c, x-20, CHAO-760, 62, 62, 8); c.set_source_rgba(*g.hexc('#2E9E4F')); c.fill()
    g.text(c, '+', x+11, CHAO-712, 50, '#FFFFFF', align='c')

# ---------------- EPI no personagem ----------------
def trabalhador(c, g, x, pose, t, olhar=1, ang=0, capacete='#FFFFFF'):
    g.trabalhador(c, x, CHAO, ESC, pose, t, cinto=False, uniforme=UNI, calca=CALCA, colete=None,
                  capacete=capacete, ang=ang, olhar=olhar)

def oculos(c, g, x, olhar=1):
    c.save(); c.translate(x, CHAO); c.scale(ESC*olhar, ESC)
    g.rr(c, -6, -540, 66, 26, 10); c.set_source_rgba(0.15, 0.2, 0.25, 0.85); c.fill()
    g.rr(c, -2, -537, 58, 12, 6); c.set_source_rgba(0.6, 0.85, 1, 0.5); c.fill()
    c.restore()

def avental(c, g, x, olhar=1):
    c.save(); c.translate(x, CHAO); c.scale(ESC*olhar, ESC)
    c.move_to(-40, -460); c.line_to(40, -460); c.line_to(58, -380); c.line_to(60, -150); c.line_to(-60, -150); c.line_to(-58, -380); c.close_path()
    c.set_source_rgba(*g.hexc(AVENTAL, 0.95)); c.fill()
    c.restore()

def maos_puxa(x, olhar=1, t=0):
    sw = math.sin(t*2.2)*2
    return [(x+160*ESC*olhar, CHAO+(-360+sw)*ESC), (x+228*ESC*olhar, CHAO+(-326+sw)*ESC)]

def luva(c, g, hx, hy, cor, rasgada=False, t=0, ca=False):
    r = 26*ESC
    g.rr(c, hx-r, hy-r, 2*r, 2*r+18, r); c.set_source_rgba(*g.hexc(cor)); c.fill()
    c.rectangle(hx-r-2, hy+r+4, 2*r+4, 10); c.set_source_rgba(*g.hexc(cor)); c.fill()
    if ca:
        g.text(c, 'CA', hx, hy+8, 14, '#FFFFFF', align='c')
    if rasgada:
        c.move_to(hx-12, hy-14); c.line_to(hx-2, hy-2); c.line_to(hx-10, hy+6); c.line_to(hx+4, hy+18)
        c.set_source_rgba(*g.hexc('#7A1010')); c.set_line_width(5); c.stroke()

# ---------------- objetos do caso ----------------
def caixa_luvas(c, g, cx, cy, s=1.0, etiqueta=True):
    c.save(); c.translate(cx, cy); c.scale(s, s)
    g.rr(c, -90, -60, 180, 120, 8); c.set_source_rgba(*g.hexc('#C9A877')); c.fill()
    g.rr(c, -78, -46, 156, 40, 4); c.set_source_rgba(1, 1, 1, 0.95); c.fill()
    g.text(c, 'LUVAS', 0, -16, 26, '#2A2622', align='c')
    if etiqueta:
        g.rr(c, 6, 8, 80, 38, 6); c.set_source_rgba(*g.hexc('#D62828')); c.fill()
        g.text(c, 'R$', 46, 36, 22, '#FFFFFF', align='c')
    c.restore()

def ficha_ca(c, g, t, x, y, valido=False):
    """ficha de conferência do EPI com o campo do CA e o carimbo."""
    w, h = 520, 420
    g.rr(c, x+10, y+12, w, h, 14); c.set_source_rgba(0, 0, 0, 0.25); c.fill()
    g.rr(c, x, y, w, h, 14); c.set_source_rgba(*g.hexc('#F7F4EC')); c.fill()
    g.rr(c, x, y, w, 80, 14); c.set_source_rgba(*g.hexc('#1F5E6B')); c.fill()
    c.rectangle(x, y+60, w, 20); c.fill()
    g.text(c, 'FICHA DO EPI', x+w/2, y+54, 34, '#FFFFFF', align='c')
    linhas = [('EPI', 'LUVA DE PROTEÇÃO'), ('CA', 'Nº ______'), ('VALIDADE', '?' if not valido else 'OK')]
    for i, (k, v) in enumerate(linhas):
        yy = y+150+i*80
        g.text(c, k, x+30, yy, 28, '#5A646C')
        g.text(c, v, x+w-30, yy, 28, '#2A2622', align='r')
        c.move_to(x+30, yy+20); c.line_to(x+w-30, yy+20); c.set_source_rgba(0, 0, 0, 0.12); c.set_line_width(2); c.stroke()
    u = g.eback((t-0.9)/0.4)
    if u > 0:
        cor = '#2E8B57' if valido else '#D62828'
        rot = 'CA VÁLIDO' if valido else 'CA VENCIDO'
        c.save(); c.translate(x+w/2, y+h-70); c.rotate(-0.14); c.scale(max(0.01, 2.2-1.2*u), max(0.01, 2.2-1.2*u))
        g.rr(c, -170, -44, 340, 88, 10); c.set_source_rgba(*g.hexc(cor, 0.9)); c.set_line_width(8); c.stroke()
        g.text(c, rot, 0, 16, 44, cor, align='c')
        c.restore()

def gotas_mao(c, g, t, hx, hy):
    p = (math.sin(t*7)+1)/2
    for k in range(3):
        c.arc(hx, hy, 24+k*22+10*p, 0, 2*math.pi); c.set_source_rgba(0.85, 0.1, 0.1, 0.55-0.15*k); c.set_line_width(6); c.stroke()
    rnd = random.Random(8)
    for k in range(8):
        f = ((t*1.3 + rnd.random()) % 1.0)
        px = hx + rnd.uniform(-30, 30); py = hy + 10 + 120*f
        c.arc(px, py, 6, 0, 2*math.pi); c.set_source_rgba(0.45, 0.85, 0.55, 0.85*(1-f)); c.fill()

def painel_consulta(c, g, t, x, y):
    """tela de consulta do CA (sistema oficial) com resultado válido."""
    g.rr(c, x, y, 340, 230, 12); c.set_source_rgba(*g.hexc('#22313A')); c.fill()
    g.rr(c, x+14, y+14, 312, 170, 8); c.set_source_rgba(*g.hexc('#EAF4F1')); c.fill()
    g.text(c, 'CONSULTA DO CA', x+170, y+56, 26, '#1F5E6B', align='c')
    u = g.eout((t-0.6)/0.4)
    if u > 0:
        c.save(); c.translate(x+90, y+128)
        c.move_to(-26, 0); c.line_to(-8, 20); c.line_to(28, -22)
        c.set_source_rgba(*g.hexc('#2E8B57', u)); c.set_line_width(10); c.set_line_cap(1); c.stroke(); c.restore()
        g.text(c, 'VÁLIDO', x+210, y+142, 36, '#2E8B57', align='c', a=u)
    c.rectangle(x+150, y+230, 40, 60); c.set_source_rgba(*g.hexc('#22313A')); c.fill()

def selo_porque(c, g, t, cx, cy, rot, desenho, atraso):
    u = g.eback((t-0.4-atraso)/0.45)
    if u <= 0: return
    c.save(); c.translate(cx, cy); c.scale(max(0.01, u), max(0.01, u))
    c.arc(0, 0, 86, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 0.97); c.fill()
    desenho(c, g)
    c.arc(0, 0, 86, 0, 2*math.pi); c.set_source_rgba(*g.hexc('#1F5E6B')); c.set_line_width(10); c.stroke()
    c.restore()
    if u > 0.9:
        g.rr(c, cx-150, cy+100, 300, 52, 8); c.set_source_rgba(*g.hexc('#22313A')); c.fill()
        g.text(c, rot, cx, cy+136, 28, '#FFFFFF', align='c')

def _lupa(c, g):
    c.arc(-10, -10, 34, 0, 2*math.pi); c.set_source_rgba(*g.hexc('#22313A')); c.set_line_width(10); c.stroke()
    c.move_to(14, 14); c.line_to(44, 44); c.set_line_width(14); c.set_line_cap(1); c.stroke()

def _luva_icone(c, g):
    g.rr(c, -30, -40, 60, 80, 22); c.set_source_rgba(*g.hexc(LUVA_BOA)); c.fill()
    for k in range(4):
        g.rr(c, -30+k*16, -66, 13, 40, 6); c.fill()
    c.rectangle(-32, 36, 64, 14); c.fill()

def _calendario(c, g):
    g.rr(c, -42, -34, 84, 76, 8); c.set_source_rgba(*g.hexc('#22313A')); c.set_line_width(7); c.stroke()
    c.rectangle(-42, -34, 84, 20); c.fill()
    for k in range(3):
        for j in range(2):
            c.rectangle(-28+k*22, -4+j*20, 12, 12); c.fill()

# ---------------- cena ----------------
def desenhar(c, t, quadro, g):
    parede(c, g, t)
    piso(c, g)
    prateleira(c, g)
    bancada(c, g)
    bombona(c, g, 880)

    if quadro == 'correto':
        lava_olhos(c, g, 1030)
        painel_consulta(c, g, t, 330, 600)
        balde(c, g, 760, t)
        trabalhador(c, g, 560, 'puxa', t, olhar=1)
        avental(c, g, 560, 1)
        oculos(c, g, 560, 1)
        for hx, hy in maos_puxa(560, 1, t):
            luva(c, g, hx, hy, LUVA_BOA, ca=True)
        return

    if quadro == 'vazio':
        balde(c, g, 760, t)
        return
    if quadro == 'compra':
        # caixa nova chega ao almoxarifado: escolhida pelo preço
        trabalhador(c, g, 470, 'puxa', t, olhar=1)
        (h1x, h1y), (h2x, h2y) = maos_puxa(470, 1, t)
        caixa_luvas(c, g, (h1x+h2x)/2+20, h1y-10, 1.0)
        balde(c, g, 760, t)
    elif quadro == 'vencido':
        trabalhador(c, g, 820, 'normal', t, olhar=-1)
        caixa_luvas(c, g, 700, CHAO-390, 0.8, etiqueta=False)
        ficha_ca(c, g, t, 80, 560, valido=False)
    elif quadro == 'uso':
        balde(c, g, 760, t, respingo=0.4)
        trabalhador(c, g, 560, 'puxa', t, olhar=1)
        avental(c, g, 560, 1)
        oculos(c, g, 560, 1)
        for hx, hy in maos_puxa(560, 1, t):
            luva(c, g, hx, hy, LUVA_RUIM)
    elif quadro == 'falha':
        balde(c, g, 760, t, respingo=1.0)
        inc = 0.10*g.eout(t/0.5)
        trabalhador(c, g, 560, 'puxa', t, olhar=1, ang=-inc)
        avental(c, g, 560, 1)
        oculos(c, g, 560, 1)
        a = -inc; maos = []
        for hx, hy in maos_puxa(560, 1, t):
            dx, dy = hx-560, hy-CHAO
            maos.append((560+dx*math.cos(a)-dy*math.sin(a), CHAO+dx*math.sin(a)+dy*math.cos(a)))
        for i, (hx, hy) in enumerate(maos):
            luva(c, g, hx, hy, LUVA_RUIM, rasgada=(i == 1), t=t)
        gotas_mao(c, g, t, *maos[1])
    elif quadro == 'porque':
        trabalhador(c, g, 860, 'aponta', t, olhar=-1, capacete='#F2B705')
        selo_porque(c, g, t, 230, 640, 'EPI AVALIADO', _lupa, 0)
        selo_porque(c, g, t, 520, 900, 'USO INDICADO', _luva_icone, 0.25)
        selo_porque(c, g, t, 230, 1160, 'VALIDADE', _calendario, 0.5)
