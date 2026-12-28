"""Cenário do caso 39 – A queda do caminhão (NR-35).
Pátio de carga ao amanhecer, galpão ao fundo, caminhão de carroceria com carga coberta por lona.
Quadros: vazio, em_cima, sem_ancoragem, queda, altura, correto.
"""
import math

ETIQUETA_Y = 330
CHAO = 1460
TOPO_CARGA = 1000      # onde o motorista pisa em cima da carga
ESC = 0.62             # escala do motorista (cabe com a carroceria no quadro)

def ceu(c, g, t):
    import cairo
    grad = cairo.LinearGradient(0, 0, 0, CHAO)
    grad.add_color_stop_rgb(0, *g.hexc('#F3B27A')[:3]); grad.add_color_stop_rgb(0.55, *g.hexc('#F8D9A8')[:3]); grad.add_color_stop_rgb(1, *g.hexc('#FBEAD0')[:3])
    c.rectangle(0, 0, g.W, CHAO); c.set_source(grad); c.fill()
    c.arc(820, 560, 90, 0, 2*math.pi); c.set_source_rgba(1, 0.93, 0.75, 0.9); c.fill()
    for k, (x0, y0) in enumerate(((120, 330), (640, 250))):
        x = (x0+t*10*(k+1)) % (g.W+300)-150
        c.set_source_rgba(1, 1, 1, 0.55)
        for dx, dy, r in ((0, 0, 40), (46, -14, 50), (96, 0, 38)):
            c.arc(x+dx, y0+dy, r, 0, 2*math.pi); c.fill()
    # mata ao fundo (Paragominas)
    c.set_source_rgba(*g.hexc('#5E8C4A'))
    for k in range(14):
        x = k*85-20; r = 70+(k*37 % 40)
        c.arc(x, 960, r, 0, 2*math.pi); c.fill()
    c.rectangle(0, 960, g.W, 120); c.fill()

def galpao(c, g):
    c.rectangle(-10, 900, 640, CHAO-900); c.set_source_rgba(*g.hexc('#C7CCD3')); c.fill()
    c.move_to(-10, 900); c.line_to(310, 820); c.line_to(630, 900); c.close_path(); c.set_source_rgba(*g.hexc('#A9B0B9')); c.fill()
    c.set_source_rgba(*g.hexc('#B3B9C1')); c.set_line_width(3)
    for x in range(0, 630, 30): c.move_to(x, 900); c.line_to(x, CHAO); c.stroke()
    # porta de enrolar e placa
    c.rectangle(80, 1080, 300, 380); c.set_source_rgba(*g.hexc('#8E969F')); c.fill()
    c.set_source_rgba(*g.hexc('#7A828B')); c.set_line_width(4)
    for y in range(1090, CHAO, 22): c.move_to(80, y); c.line_to(380, y); c.stroke()
    g.rr(c, 150, 975, 160, 70, 6); c.set_source_rgba(*g.hexc('#1E5AA8')); c.fill()
    g.text(c, 'DOCA 2', 230, 1023, 32, '#FFFFFF', align='c')

def patio(c, g):
    c.rectangle(0, CHAO, g.W, g.H-CHAO); c.set_source_rgba(*g.hexc('#4B4E54')); c.fill()
    c.rectangle(0, CHAO, g.W, 10); c.set_source_rgba(*g.hexc('#6B6F76')); c.fill()
    c.set_source_rgba(*g.hexc('#E8C547'));
    for x in range(-40, g.W, 180): c.rectangle(x, 1520, 100, 12); c.fill()

def roda(c, g, x):
    c.arc(x, 1390, 70, 0, 2*math.pi); c.set_source_rgba(*g.hexc('#202226')); c.fill()
    c.arc(x, 1390, 32, 0, 2*math.pi); c.set_source_rgba(*g.hexc('#9AA0A8')); c.fill()
    c.arc(x, 1390, 10, 0, 2*math.pi); c.set_source_rgba(*g.hexc('#5C6168')); c.fill()

def caminhao(c, g, t, corda_solta=False):
    # chassi
    c.rectangle(130, 1290, 920, 44); c.set_source_rgba(*g.hexc('#2B2E33')); c.fill()
    # cabine
    g.rr(c, 850, 880, 200, 420, 26); c.set_source_rgba(*g.hexc('#C62F2F')); c.fill()
    g.rr(c, 880, 915, 140, 125, 12); c.set_source_rgba(*g.hexc('#A8D5F0')); c.fill()
    c.move_to(890, 1020); c.line_to(1000, 925); c.set_source_rgba(1, 1, 1, 0.5); c.set_line_width(8); c.stroke()
    c.rectangle(862, 1070, 4, 200); c.set_source_rgba(0, 0, 0, 0.25); c.fill()
    g.rr(c, 990, 1090, 40, 14, 6); c.set_source_rgba(0.1, 0.1, 0.1, 0.6); c.fill()
    g.rr(c, 1020, 1210, 40, 50, 8); c.set_source_rgba(*g.hexc('#FFE28A')); c.fill()
    c.rectangle(856, 800, 18, 110); c.set_source_rgba(*g.hexc('#6B7078')); c.fill()  # escapamento
    # assoalho e guardas laterais de madeira
    c.rectangle(110, 1195, 740, 34); c.set_source_rgba(*g.hexc('#5A5F66')); c.fill()
    c.rectangle(110, 1085, 740, 112); c.set_source_rgba(*g.hexc('#9C6B3C')); c.fill()
    c.set_source_rgba(*g.hexc('#7A512B')); c.set_line_width(4)
    for y in (1112, 1140, 1168): c.move_to(110, y); c.line_to(850, y); c.stroke()
    for x in (110, 290, 470, 650, 830):
        c.rectangle(x, 1075, 20, 125); c.set_source_rgba(*g.hexc('#6B4422')); c.fill()
    # carga coberta com lona
    g.rr(c, 130, TOPO_CARGA-6, 700, 110, 34); c.set_source_rgba(*g.hexc('#1F5FA8')); c.fill()
    c.set_source_rgba(*g.hexc('#174A85')); c.set_line_width(4)
    for x in (230, 380, 540, 690): c.move_to(x, TOPO_CARGA); c.curve_to(x+20, 1040, x-20, 1070, x+10, 1100); c.stroke()
    # cordas de amarração até os ganchos
    c.set_source_rgba(*g.hexc('#E9DDB0')); c.set_line_width(6)
    for i, x in enumerate((200, 360, 520, 680, 810)):
        if corda_solta and i == 0:
            sw = math.sin(t*7)*30
            c.move_to(x, TOPO_CARGA+4); c.curve_to(x-60, 1060, x-90+sw, 1150, x-70+sw, 1260); c.stroke()
        else:
            c.move_to(x, TOPO_CARGA+4); c.line_to(x, 1190); c.stroke()
        c.rectangle(x-8, 1185, 16, 14); c.set_source_rgba(*g.hexc('#3A3D42')); c.fill(); c.set_source_rgba(*g.hexc('#E9DDB0'))
    for x in (250, 430, 960): roda(c, g, x)

def motorista(c, g, x, y, pose, t, cinto=False, ang=0, olhar=1):
    g.trabalhador(c, x, y, ESC, pose, t, cinto=cinto, uniforme='#3D4A5C', calca='#243042', colete='#FF7A1A', ang=ang, olhar=olhar)

def sem_ancora(c, g, t):
    """gancho cortado: não existe ponto de ancoragem."""
    u = g.eback((t-0.6)/0.5)
    if u <= 0: return
    c.save(); c.translate(760, 700); c.scale(max(0.01, u), max(0.01, u))
    c.arc(0, 0, 80, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 0.95); c.fill()
    c.set_source_rgba(*g.hexc('#2B2E33')); c.set_line_width(12); c.set_line_cap(1)
    c.move_to(0, -48); c.line_to(0, 10); c.stroke()
    c.arc(-22, 10, 22, 0, math.pi); c.stroke()
    c.arc(0, 0, 80, 0, 2*math.pi); c.set_source_rgba(*g.hexc('#D62828')); c.set_line_width(14); c.stroke()
    c.move_to(-56, -56); c.line_to(56, 56); c.stroke()
    c.restore()

def cota(c, g, t):
    """cota de altura do chão ao topo da carga."""
    u = g.eout((t-0.4)/0.6); x = 160; y1 = CHAO; y2 = CHAO-(CHAO-TOPO_CARGA)*u
    c.set_source_rgba(1, 1, 1, 1); c.set_line_width(10); c.move_to(x, y1); c.line_to(x, y2); c.stroke()
    c.set_source_rgba(*g.hexc('#D62828')); c.set_line_width(6); c.move_to(x, y1); c.line_to(x, y2); c.stroke()
    for yy, sgn in ((y1, 1), (y2, -1)):
        c.move_to(x-22, yy); c.line_to(x+22, yy); c.stroke()
    if u > 0.95:
        a = g.cl((t-1.0)/0.3)
        g.rr(c, 200, 880, 330, 80, 14); c.set_source_rgba(*g.hexc('#D62828', a)); c.fill()
        g.text(c, 'acima de 2 m', 365, 935, 42, '#FFFFFF', align='c', a=a)

def linha_de_vida(c, g, t):
    for x in (70, 1065):
        c.rectangle(x-14, 560, 28, CHAO-560); c.set_source_rgba(*g.hexc('#F2B705')); c.fill()
        c.rectangle(x-14, 560, 28, CHAO-560); c.set_source_rgba(0, 0, 0, 0.2); c.set_line_width(2); c.stroke()
        c.rectangle(x-30, CHAO-20, 60, 20); c.set_source_rgba(*g.hexc('#7A828B')); c.fill()
    c.move_to(70, 590); c.line_to(1065, 590); c.set_source_rgba(*g.hexc('#6E7681')); c.set_line_width(8); c.stroke()

def corda_mao(c, g, x1, y1, x2, y2, t):
    sw = math.sin(t*2.2)*2*ESC
    c.move_to(x1, y1+sw); c.curve_to(x1+(x2-x1)*0.4, y1+60, x2, y2-80, x2, y2)
    c.set_source_rgba(*g.hexc('#E9DDB0')); c.set_line_width(6); c.stroke()

def desenhar(c, t, quadro, g):
    ceu(c, g, t); galpao(c, g); patio(c, g)
    if quadro == 'correto': linha_de_vida(c, g, t)
    caminhao(c, g, t, corda_solta=quadro in ('vazio', 'queda', 'sem_ancoragem'))
    if quadro == 'em_cima':
        corda_mao(c, g, 460+228*ESC, TOPO_CARGA-326*ESC, 690, TOPO_CARGA+4, t)
        motorista(c, g, 460, TOPO_CARGA, 'puxa', t)
    elif quadro == 'sem_ancoragem':
        corda_mao(c, g, 300-228*ESC, TOPO_CARGA-326*ESC, 200, TOPO_CARGA+4, t)
        motorista(c, g, 300, TOPO_CARGA, 'puxa', t, olhar=-1)
        sem_ancora(c, g, t)
    elif quadro == 'queda':
        u = g.eout((t-0.35)/1.0)
        x = 230-90*u; y = TOPO_CARGA+(1505-TOPO_CARGA)*u*u; ang = 1.5*u
        if 0.05 < u < 0.95:
            c.set_source_rgba(1, 1, 1, 0.7); c.set_line_width(5)
            for k in range(4):
                c.move_to(x+40+k*24, y-260+k*40); c.line_to(x+40+k*24, y-360+k*40); c.stroke()
        motorista(c, g, x, y, 'bracos', t, ang=ang, olhar=-1)
    elif quadro == 'altura':
        motorista(c, g, 70, CHAO, 'normal', t)
        cota(c, g, t)
    elif quadro == 'correto':
        x = 460
        c.move_to(x, TOPO_CARGA-ESC*430); c.curve_to(x+10, 760, x-10, 680, x, 596)
        c.set_source_rgba(*g.hexc('#2E7D32')); c.set_line_width(7); c.stroke()
        c.arc(x, 596, 12, 0, 2*math.pi); c.set_source_rgba(*g.hexc('#9AA3AD')); c.set_line_width(5); c.stroke()
        motorista(c, g, x, TOPO_CARGA, 'puxa', t, cinto=True)
