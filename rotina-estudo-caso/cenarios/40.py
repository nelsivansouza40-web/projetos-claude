"""Cenário do caso 40 – O buraco sem tampa (NR-8).
Interior de galpão de manutenção no fim da tarde: parede de blocos, janelas altas com luz alaranjada,
porta-pallet com caixas ao fundo, piso de concreto com faixa de circulação amarela e uma caixa de
inspeção no piso cuja tampa de chapa xadrez foi retirada.
Quadros: vazio, abriu, saiu, visao, queda, correto.
"""
import math

ETIQUETA_Y = 330
CHAO = 1460
X1, X2 = 520, 760          # bordas da abertura no piso
FUNDO = 1880               # fundo da caixa de inspeção (corte)
ESC = 0.72

def parede(c, g, t):
    import cairo
    grad = cairo.LinearGradient(0, 0, 0, CHAO)
    grad.add_color_stop_rgb(0, *g.hexc('#B9B2A6')[:3]); grad.add_color_stop_rgb(1, *g.hexc('#D9D3C7')[:3])
    c.rectangle(0, 0, g.W, CHAO); c.set_source(grad); c.fill()
    # blocos
    c.set_source_rgba(0, 0, 0, 0.07); c.set_line_width(2)
    for i, y in enumerate(range(620, CHAO, 60)):
        c.move_to(0, y); c.line_to(g.W, y); c.stroke()
        off = 60 if i % 2 else 0
        for x in range(off, g.W, 120):
            c.move_to(x, y); c.line_to(x, y+60); c.stroke()
    # tesouras do telhado
    c.rectangle(0, 0, g.W, 90); c.set_source_rgba(*g.hexc('#6E6A63')); c.fill()
    c.set_source_rgba(*g.hexc('#5A5650')); c.set_line_width(8)
    for x in range(0, g.W+1, 180):
        c.move_to(x, 90); c.line_to(x+90, 30); c.line_to(x+180, 90); c.stroke()
    # janelas altas com luz de fim de tarde
    for x in (120, 470, 820):
        g.rr(c, x, 430, 200, 150, 6); c.set_source_rgba(*g.hexc('#F6B66A')); c.fill()
        c.set_source_rgba(*g.hexc('#7A746B')); c.set_line_width(6)
        g.rr(c, x, 430, 200, 150, 6); c.stroke()
        c.move_to(x+100, 430); c.line_to(x+100, 580); c.stroke()
        c.move_to(x, 505); c.line_to(x+200, 505); c.stroke()
        # feixe de luz
        a = 0.10+0.03*math.sin(t*1.3+x)
        c.move_to(x, 580); c.line_to(x+200, 580); c.line_to(x+420, CHAO); c.line_to(x+150, CHAO); c.close_path()
        c.set_source_rgba(1, 0.80, 0.5, a); c.fill()
    # pilares metálicos
    for x in (40, 1040):
        c.rectangle(x-22, 90, 44, CHAO-90); c.set_source_rgba(*g.hexc('#2F5D8A')); c.fill()
        c.rectangle(x-22, 90, 10, CHAO-90); c.set_source_rgba(1, 1, 1, 0.15); c.fill()

def rack(c, g):
    """porta-pallet ao fundo com caixas."""
    x0, x1 = 90, 430
    for y in (1050, 1250, CHAO):
        c.rectangle(x0, y-14, x1-x0, 14); c.set_source_rgba(*g.hexc('#E06A1B')); c.fill()
    for x in (x0, x1-16):
        c.rectangle(x, 860, 16, CHAO-860); c.set_source_rgba(*g.hexc('#2F5D8A')); c.fill()
    for (bx, by, bw, bh) in ((110, 940, 140, 96), (260, 960, 150, 76), (110, 1150, 110, 86), (230, 1130, 180, 106), (110, 1330, 300, 116)):
        c.rectangle(bx, by, bw, bh); c.set_source_rgba(*g.hexc('#C99A5B')); c.fill()
        c.rectangle(bx, by+bh*0.45, bw, 10); c.set_source_rgba(*g.hexc('#A87D44')); c.fill()

def placa_epi(c, g):
    g.rr(c, 820, 760, 200, 120, 10); c.set_source_rgba(*g.hexc('#1E5AA8')); c.fill()
    g.text(c, 'USE', 920, 812, 34, '#FFFFFF', align='c')
    g.text(c, 'EPI', 920, 856, 34, '#FFFFFF', align='c')

def piso(c, g, aberto=True):
    c.rectangle(0, CHAO, g.W, g.H-CHAO); c.set_source_rgba(*g.hexc('#8D8F92')); c.fill()
    c.rectangle(0, CHAO, g.W, 8); c.set_source_rgba(*g.hexc('#A9ABAE')); c.fill()
    # faixa de circulação amarela (vista em corte, na superfície)
    c.rectangle(0, CHAO+8, g.W, 10); c.set_source_rgba(*g.hexc('#E8C547')); c.fill()
    if aberto:
        # corte da caixa de inspeção
        c.rectangle(X1, CHAO, X2-X1, FUNDO-CHAO); c.set_source_rgba(*g.hexc('#2A2B2E')); c.fill()
        c.rectangle(X1, CHAO, 18, FUNDO-CHAO); c.set_source_rgba(*g.hexc('#4A4C50')); c.fill()
        c.rectangle(X2-18, CHAO, 18, FUNDO-CHAO); c.set_source_rgba(*g.hexc('#4A4C50')); c.fill()
        c.rectangle(X1, FUNDO-30, X2-X1, 30); c.set_source_rgba(*g.hexc('#3C3E42')); c.fill()
        # tubos dentro da caixa
        c.rectangle(X1+18, 1700, X2-X1-36, 26); c.set_source_rgba(*g.hexc('#7A828B')); c.fill()
        # quina da abertura
        c.rectangle(X1-6, CHAO, 6, 30); c.rectangle(X2, CHAO, 6, 30); c.set_source_rgba(*g.hexc('#5C5E62')); c.fill()

def tampa_encostada(c, g):
    """tampa de chapa xadrez apoiada na parede ao lado da abertura."""
    c.save(); c.translate(880, CHAO); c.rotate(-0.22)
    c.rectangle(0, -230, 26, 230); c.set_source_rgba(*g.hexc('#8A9098')); c.fill()
    c.set_source_rgba(*g.hexc('#6B7179')); c.set_line_width(3)
    for y in range(-220, 0, 26):
        c.move_to(4, y); c.line_to(22, y+12); c.stroke()
    c.restore()

def tampa_fechada(c, g):
    c.rectangle(X1-14, CHAO-14, X2-X1+28, 22); c.set_source_rgba(*g.hexc('#8A9098')); c.fill()
    c.set_source_rgba(*g.hexc('#6B7179')); c.set_line_width(3)
    for x in range(X1, X2, 26):
        c.move_to(x, CHAO-10); c.line_to(x+12, CHAO+4); c.stroke()

def caixa_ferramentas(c, g, x):
    g.rr(c, x, CHAO-70, 130, 70, 8); c.set_source_rgba(*g.hexc('#C62F2F')); c.fill()
    c.rectangle(x, CHAO-46, 130, 6); c.set_source_rgba(0, 0, 0, 0.25); c.fill()
    c.move_to(x+35, CHAO-70); c.line_to(x+35, CHAO-96); c.line_to(x+95, CHAO-96); c.line_to(x+95, CHAO-70)
    c.set_source_rgba(*g.hexc('#3A3D42')); c.set_line_width(7); c.stroke()

def manutencao(c, g, x, pose, t, olhar=1):
    g.trabalhador(c, x, CHAO, ESC, pose, t, cinto=False, uniforme='#3D4A5C', calca='#243042', colete='#FF7A1A', olhar=olhar)

def colega(c, g, x, y, pose, t, ang=0, olhar=-1, caixa=True, caixa_dx=0, caixa_dy=0, caixa_ang=0):
    g.trabalhador(c, x, y, ESC, pose, t, cinto=False, capacete='#1E5AA8', uniforme='#4E6B3A', calca='#2E3B2A', colete='#E8E23A', ang=ang, olhar=olhar)
    if caixa:
        # caixa de papelão segura à frente do peito, cobrindo a visão do chão
        c.save(); c.translate(x, y); c.rotate(ang); c.scale(olhar, 1)
        c.translate(150*ESC+caixa_dx, -430*ESC+caixa_dy); c.rotate(caixa_ang)
        c.rectangle(-70, -80, 160, 150); c.set_source_rgba(*g.hexc('#C99A5B')); c.fill()
        c.rectangle(-70, -18, 160, 12); c.set_source_rgba(*g.hexc('#A87D44')); c.fill()
        c.restore()

def icone_sem(c, g, t, cx, cy, desenho):
    """ícone riscado (o que faltou) que surge sobre a abertura."""
    u = g.eback((t-0.6)/0.5)
    if u <= 0: return
    c.save(); c.translate(cx, cy); c.scale(max(0.01, u), max(0.01, u))
    c.arc(0, 0, 80, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 0.95); c.fill()
    desenho(c, g)
    c.arc(0, 0, 80, 0, 2*math.pi); c.set_source_rgba(*g.hexc('#D62828')); c.set_line_width(14); c.stroke()
    c.move_to(-56, -56); c.line_to(56, 56); c.stroke()
    c.restore()

def _cone(c, g):
    c.move_to(-34, 44); c.line_to(0, -50); c.line_to(34, 44); c.close_path(); c.set_source_rgba(*g.hexc('#FF7A1A')); c.fill()
    c.rectangle(-22, 0, 44, 12); c.set_source_rgba(1, 1, 1, 1); c.fill()
    c.rectangle(-46, 40, 92, 12); c.set_source_rgba(*g.hexc('#2B2E33')); c.fill()

def _tampa(c, g):
    c.rectangle(-48, -10, 96, 22); c.set_source_rgba(*g.hexc('#8A9098')); c.fill()
    c.set_source_rgba(*g.hexc('#2B2E33')); c.set_line_width(4)
    c.rectangle(-48, -10, 96, 22); c.stroke()

def seta_abertura(c, g, t):
    """pulso vermelho marcando a abertura."""
    p = (math.sin(t*5)+1)/2
    c.set_source_rgba(*g.hexc('#D62828', 0.5+0.4*p)); c.set_line_width(8)
    c.set_dash([22, 14], t*40)
    c.rectangle(X1-20, CHAO-40, X2-X1+40, 70); c.stroke()
    c.set_dash([])

def visao(c, g, t, x, y_olho):
    """linha de visão bloqueada pela caixa."""
    a = g.cl((t-0.5)/0.5)
    c.set_source_rgba(1, 1, 1, 0.85*a); c.set_line_width(5); c.set_dash([16, 12])
    c.move_to(x, y_olho); c.line_to(X2-20, CHAO-10); c.stroke(); c.set_dash([])
    # "X" onde a visão é cortada
    cx, cy = x-118, y_olho+55
    c.set_source_rgba(*g.hexc('#D62828', a)); c.set_line_width(10)
    c.move_to(cx-22, cy-22); c.line_to(cx+22, cy+22); c.move_to(cx+22, cy-22); c.line_to(cx-22, cy+22); c.stroke()

def protecao(c, g, t):
    """jeito certo: guarda-corpo com rodapé ao redor da abertura, cones, fita e placa."""
    amarelo = g.hexc('#F2B705')
    # postes e travessas
    for x in (X1-40, (X1+X2)/2, X2+40):
        c.rectangle(x-9, CHAO-300, 18, 300); c.set_source_rgba(*amarelo); c.fill()
    for y in (CHAO-300, CHAO-160):
        c.rectangle(X1-49, y, X2-X1+98, 16); c.set_source_rgba(*amarelo); c.fill()
    # rodapé
    c.rectangle(X1-49, CHAO-60, X2-X1+98, 60); c.set_source_rgba(*amarelo); c.fill()
    c.set_source_rgba(*g.hexc('#1F1F1F'));
    for k in range(0, X2-X1+98, 40):
        c.move_to(X1-49+k, CHAO); c.line_to(X1-49+k+20, CHAO); c.line_to(X1-49+k+40, CHAO-60); c.line_to(X1-49+k+20, CHAO-60); c.close_path(); c.fill()
    # placa de aviso no guarda-corpo
    g.rr(c, X1+10, CHAO-275, X2-X1-20, 95, 8); c.set_source_rgba(1, 1, 1, 1); c.fill()
    g.rr(c, X1+10, CHAO-275, X2-X1-20, 95, 8); c.set_source_rgba(*g.hexc('#D62828')); c.set_line_width(6); c.stroke()
    g.text(c, 'ABERTURA', (X1+X2)/2, CHAO-236, 30, '#D62828', align='c')
    g.text(c, 'NO PISO', (X1+X2)/2, CHAO-196, 30, '#D62828', align='c')
    # cones nas laterais
    for x in (X1-110, X2+110):
        c.save(); c.translate(x, CHAO-48); c.scale(1.0, 1.0); _cone(c, g); c.restore()

def desenhar(c, t, quadro, g):
    parede(c, g, t); rack(c, g); placa_epi(c, g)
    piso(c, g, aberto=True)
    if quadro == 'correto':
        tampa_encostada(c, g)
        protecao(c, g, t)
        manutencao(c, g, 940, 'aponta', t, olhar=-1)
        return
    tampa_encostada(c, g)
    if quadro == 'abriu':
        caixa_ferramentas(c, g, 330)
        manutencao(c, g, 420, 'aponta', t)
    elif quadro == 'saiu':
        u = g.eout(t/3.0)
        caixa_ferramentas(c, g, 330)
        manutencao(c, g, 300-200*u, 'normal', t, olhar=-1)
        icone_sem(c, g, t, 560, 1110, _cone)
        icone_sem(c, g, t-0.35, 760, 1110, _tampa)
        seta_abertura(c, g, t)
    elif quadro == 'visao':
        u = g.eout(t/3.2)
        x = 1010-150*u
        colega(c, g, x, CHAO, 'puxa', t)
        visao(c, g, t, x-18*ESC, CHAO-525*ESC)
        seta_abertura(c, g, t)
    elif quadro == 'queda':
        u = g.cl((t-0.2)/1.3)
        if u < 0.45:
            v = u/0.45; x = 860-170*v; y = CHAO; ang = 0
        else:
            v = g.eout((u-0.45)/0.55); x = 690-50*v; y = CHAO+110*v; ang = -0.55*v
        if 0.45 < u < 0.98:
            c.set_source_rgba(1, 1, 1, 0.7); c.set_line_width(5)
            for k in range(4):
                c.move_to(x-60+k*30, y-480+k*20); c.line_to(x-60+k*30, y-560+k*20); c.stroke()
        if u < 0.45:
            colega(c, g, x, y, 'puxa', t, ang=ang)
        else:
            colega(c, g, x, y, 'bracos', t, ang=ang, caixa_dx=-80*v, caixa_dy=-160*v, caixa_ang=0.8*v)
