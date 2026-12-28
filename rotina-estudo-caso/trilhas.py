"""Trilhas e dinâmicas de câmera da rotina 'Estudo de Caso'.

ESTILOS DE MÚSICA (roteiro["musica"]):
  pulso        eletrônica, bumbo em todos os tempos, pad e pluck (o padrão antigo)
  tensao       cinematográfica: drone grave, tambores graves, relógio, sem melodia alegre
  lofi         lo-fi lento: piano elétrico, caixa suave no 2 e no 4, chimbal com swing, chiado de vinil
  piano        piano solo em arpejo com cordas suaves, sem bateria
  trap         meio-tempo, 808 grave com glide, chimbal em rajadas, caixa no 3
  marimba      corporativo animado: ostinato de marimba, palmas no 2 e no 4, shaker
  noticia      telejornal: cordas em staccato, tímpano, tique-taque em semicolcheias
  investigacao suspense: baixo caminhando, vassourinha na caixa, vibrafone

DINÂMICAS DE CÂMERA (roteiro["dinamica"]):
  aproxima  zoom lento para dentro em todas as cenas (o padrão antigo)
  afasta    começa perto e abre devagar
  deriva    deslize lateral, alternando o lado a cada cena
  diagonal  Ken Burns: zoom com deslocamento diagonal, cantos alternados
  batida    a imagem "pulsa" no tempo da música
  impacto   entra com soco de zoom e assenta parada; transições curtas
"""
import math, wave
import numpy as np

ESTILOS = ['pulso', 'tensao', 'lofi', 'piano', 'trap', 'marimba', 'noticia', 'investigacao']
DINAMICAS = ['aproxima', 'afasta', 'deriva', 'diagonal', 'batida', 'impacto']
TRANS_TEMPO = {'aproxima': 0.5, 'afasta': 0.55, 'deriva': 0.6, 'diagonal': 0.6, 'batida': 0.4, 'impacto': 0.3}

_BPM = {'pulso': [104, 112, 120], 'tensao': [70, 76, 84], 'lofi': [76, 82, 88], 'piano': [72, 80, 88],
        'trap': [140, 150], 'marimba': [108, 116, 124], 'noticia': [100, 110, 120], 'investigacao': [88, 96, 104]}
_MODO = {'pulso': None, 'tensao': 'menor', 'lofi': 'maior', 'piano': None, 'trap': 'menor', 'marimba': 'maior',
         'noticia': 'menor', 'investigacao': 'menor'}

def escolher(id_, rot):
    """estilo e dinâmica do vídeo: campo do roteiro ou rotação pelo id."""
    est = rot.get('musica') or ESTILOS[(id_ * 3) % len(ESTILOS)]
    din = rot.get('dinamica') or DINAMICAS[(id_ * 5 + 1) % len(DINAMICAS)]
    if est not in ESTILOS: raise SystemExit(f'musica desconhecida: {est} (use {ESTILOS})')
    if din not in DINAMICAS: raise SystemExit(f'dinamica desconhecida: {din} (use {DINAMICAS})')
    return est, din

def bpm_de(estilo, seed):
    return int(np.random.default_rng(seed).choice(_BPM[estilo]))

# ---------------- câmera ----------------
def camera(cc, din, lt, d, idx, bpm, W, H, cl, eout):
    """aplica o movimento de câmera da cena (chamar depois de cc.save())."""
    u = cl(lt/d); lado = 1 if idx % 2 == 0 else -1
    if din == 'aproxima':
        k = 1+0.035*u; dx = dy = 0
    elif din == 'afasta':
        k = 1.07-0.06*eout(u); dx = dy = 0
    elif din == 'deriva':
        k = 1.06; dx = lado*(-28+56*u); dy = 0
    elif din == 'diagonal':
        k = 1.05+0.03*u; dx = lado*(-22+44*u); dy = (-18+36*u)*(1 if idx % 3 else -1)
    elif din == 'batida':
        b = 60/bpm; f = (lt % b)/b
        k = 1.012+0.022*math.exp(-f*7)+0.02*cl(1-lt/0.3); dx = dy = 0
    else:  # impacto
        k = 1+0.14*(1-eout(lt/0.35)); dx = dy = 0
    cc.translate(W/2+dx, H/2+dy); cc.scale(k, k); cc.translate(-W/2, -H/2)

# ---------------- música ----------------
def musica(dur, seed, path, cortes=(), estilo='pulso', bpm=None):
    from scipy.signal import butter, lfilter
    rng = np.random.default_rng(seed+7); sr = 44100; N = int(sr*dur); out = np.zeros((N, 2))
    bpm = bpm or bpm_de(estilo, seed); beat = 60/bpm; bar = 4*beat
    base = int(rng.choice([55, 57, 60, 62, 64]))
    modo = _MODO[estilo] or rng.choice(['maior', 'menor'])
    esc = [0, 2, 4, 5, 7, 9, 11] if modo == 'maior' else [0, 2, 3, 5, 7, 8, 10]
    progs = {'maior': [[0, 4, 5, 3], [0, 5, 3, 4], [3, 4, 0, 5], [0, 3, 4, 4]],
             'menor': [[0, 5, 2, 6], [0, 3, 4, 0], [0, 5, 3, 4], [0, 6, 5, 4]]}[modo]
    prog = progs[rng.integers(len(progs))]
    f = lambda m: 440*2**((m-69)/12)
    T = lambda d: np.arange(max(1, int(sr*d)))/sr
    def flt(x, lo=None, hi=None):
        if lo and hi: b, a = butter(2, [lo/(sr/2), hi/(sr/2)], 'band')
        elif lo: b, a = butter(2, lo/(sr/2), 'high')
        else: b, a = butter(2, hi/(sr/2), 'low')
        return lfilter(b, a, x)
    def add(sig, t0, g=1.0, pan=0.5):
        i = int(t0*sr)
        if i < 0 or i >= N: return
        j = min(N, i+len(sig)); out[i:j, 0] += sig[:j-i]*g*(1-pan)*2*0.5; out[i:j, 1] += sig[:j-i]*g*pan*2*0.5
    def acorde(k):
        g = prog[k % 4]
        return [base+esc[(g+s) % 7]+12*((g+s)//7) for s in (0, 2, 4)]
    # ---- instrumentos ----
    def pad(m, d, br=0.003):
        t = T(d); s = sum(np.sin(2*np.pi*f(m)*(1+x)*t) for x in (-br, 0, br))/3
        return s*np.minimum(1, t/0.4)*np.minimum(1, (d-t)/0.4)
    def pluck(m, d): t = T(d); return np.sin(2*np.pi*f(m)*t+np.sin(2*np.pi*f(m)*2*t)*np.exp(-t*8))*np.exp(-t*5)
    def piano(m, d):
        t = T(d); s = sum(np.sin(2*np.pi*f(m)*h*t)/h**1.3*np.exp(-t*(1.6+h*0.9)) for h in (1, 2, 3, 4))
        return s*np.minimum(1, t/0.004)
    def epiano(m, d):
        t = T(d); return (np.sin(2*np.pi*f(m)*t+0.8*np.sin(2*np.pi*f(m)*t)*np.exp(-t*3))*np.exp(-t*2.2))*(1+0.15*np.sin(2*np.pi*5*t))
    def marimba(m, d):
        t = T(d); return (np.sin(2*np.pi*f(m)*t)+0.35*np.sin(2*np.pi*f(m)*3.93*t)*np.exp(-t*30))*np.exp(-t*9)
    def vibra(m, d):
        t = T(d); return (np.sin(2*np.pi*f(m)*t)+0.25*np.sin(2*np.pi*f(m)*4*t)*np.exp(-t*6))*np.exp(-t*1.8)*(1+0.35*np.sin(2*np.pi*6*t))
    def cordas_st(m, d):
        t = T(d); s = sum(((2*(f(m)*(1+x)*t % 1))-1) for x in (-0.004, 0.004))/2
        return flt(s, hi=3000)*np.exp(-t*14)*np.minimum(1, t/0.01)
    def baixo(m, d, dec=3): t = T(d); return np.sin(2*np.pi*f(m)*t)*np.exp(-t*dec)*np.minimum(1, t/0.005)
    def b808(m, d, glide=0):
        t = T(d); fr = f(m)*(1+glide*np.minimum(1, t/0.12)); ph = 2*np.pi*np.cumsum(fr)/sr
        return np.tanh(1.6*np.sin(ph))*np.exp(-t*1.4)*np.minimum(1, t/0.005)
    def drone(m, d):
        t = T(d); s = np.sin(2*np.pi*f(m)*t)+0.5*np.sin(2*np.pi*f(m)*1.5*t)+0.3*np.sin(2*np.pi*f(m)*0.5*t)
        return s*(0.7+0.3*np.sin(2*np.pi*0.15*t))*np.minimum(1, t/1.5)*np.minimum(1, (d-t)/1.0)
    def kick(dec=18, f0=90): t = T(0.3); return np.sin(2*np.pi*(f0-50*t/0.3)*t)*np.exp(-t*dec)
    def taiko(): t = T(0.7); return (np.sin(2*np.pi*(70-25*t)*t)*0.9+flt(rng.standard_normal(len(t)), hi=600)*0.25)*np.exp(-t*6)
    def timpano(m): t = T(1.2); return (np.sin(2*np.pi*f(m)*t)+0.4*np.sin(2*np.pi*f(m)*1.5*t))*np.exp(-t*3.5)
    def caixa(dec=22, hi=None):
        t = T(0.25); n = flt(rng.standard_normal(len(t)), lo=1200, hi=hi) if hi else flt(rng.standard_normal(len(t)), lo=1200)
        return (n*0.8+np.sin(2*np.pi*190*t)*0.4)*np.exp(-t*dec)
    def palma():
        t = T(0.2); n = flt(rng.standard_normal(len(t)), lo=900, hi=5000); env = sum(np.exp(-np.maximum(0, t-o)*60)*(t >= o) for o in (0, 0.01, 0.022))
        return n*env*0.8
    def hat(dec=80): t = T(0.06); return flt(rng.standard_normal(len(t)), lo=7000)*np.exp(-t*dec)
    def shaker(): t = T(0.09); return flt(rng.standard_normal(len(t)), lo=5000)*np.sin(np.pi*t/0.09)**2
    def tique(): t = T(0.03); return np.sin(2*np.pi*3200*t)*np.exp(-t*220)
    def vassoura(d): t = T(d); return flt(rng.standard_normal(len(t)), lo=2500, hi=8000)*np.sin(np.pi*t/d)*0.6
    nota = lambda k, grau, oit=0: base+esc[(prog[k % 4]+grau) % 7]+12*((prog[k % 4]+grau)//7)+12*oit

    t0 = 0.0; k = 0
    while t0 < dur:
        ac = acorde(k)
        if estilo == 'pulso':
            for m in ac: add(pad(m, bar), t0, 0.10)
            for b in range(4):
                add(baixo(nota(k, 0, -1), beat*0.9), t0+b*beat, 0.30); add(kick(), t0+b*beat, 0.45)
                add(hat(), t0+b*beat+beat/2, 0.10, 0.6)
            if k >= 1:
                for b in range(8):
                    if rng.random() < 0.7: add(pluck(base+12+esc[rng.integers(7)], beat*1.2), t0+b*beat/2, 0.20, 0.3+0.4*rng.random())
        elif estilo == 'tensao':
            add(drone(nota(k, 0, -2), bar+0.6), t0, 0.22)
            for m in ac[:2]: add(pad(m-12, bar, 0.006), t0, 0.07)
            add(taiko(), t0, 0.55); add(taiko(), t0+2.5*beat, 0.35); add(taiko(), t0+3*beat, 0.45)
            for b in range(8): add(tique(), t0+b*beat/2, 0.10 if b % 2 else 0.16, 0.7)
            if k % 2 == 1:
                for b in range(4): add(cordas_st(nota(k, 0, 0), beat*0.4), t0+b*beat, 0.12, 0.35)
        elif estilo == 'lofi':
            for i, m in enumerate(ac): add(epiano(m, bar*0.95), t0+i*0.03, 0.12, 0.4+0.1*i)
            add(epiano(ac[1]+12, beat*1.5), t0+2.5*beat, 0.06, 0.6)
            add(baixo(nota(k, 0, -1), beat*1.8, 2), t0, 0.28); add(baixo(nota(k, 2, -1), beat*1.2, 2), t0+2.5*beat, 0.22)
            add(kick(14, 70), t0, 0.35); add(kick(14, 70), t0+2.5*beat, 0.28)
            add(caixa(30, 6000), t0+beat, 0.15); add(caixa(30, 6000), t0+3*beat, 0.15)
            for b in range(4):
                add(hat(90), t0+b*beat, 0.06, 0.65); add(hat(90), t0+b*beat+beat*0.62, 0.04, 0.65)
        elif estilo == 'piano':
            seq = [ac[0]-12, ac[1], ac[2], ac[1]+12, ac[2], ac[1], ac[0]+12, ac[2]]
            for i, m in enumerate(seq): add(piano(m, beat*2.2), t0+i*beat/2, 0.22 if i == 0 else 0.15, 0.35+0.04*i)
            for m in ac: add(pad(m, bar, 0.004), t0, 0.05)
            if k % 2 == 1: add(piano(nota(k, 4, 1), beat*2), t0+3*beat, 0.10, 0.7)
        elif estilo == 'trap':
            add(pad(ac[0], bar, 0.008), t0, 0.06); add(pad(ac[2], bar, 0.008), t0, 0.05)
            add(b808(nota(k, 0, -2), beat*2.5, 0), t0, 0.45)
            add(b808(nota(k, 0, -2), beat*1.4, 0.06 if k % 2 else 0), t0+2.5*beat, 0.35)
            add(kick(16, 80), t0, 0.40); add(kick(16, 80), t0+2.75*beat, 0.30)
            add(caixa(18), t0+2*beat, 0.28); add(palma(), t0+2*beat, 0.15)
            for b in range(8):
                if b in (3, 7) and rng.random() < 0.6:
                    for r in range(3): add(hat(110), t0+b*beat/2+r*beat/6, 0.07, 0.65)
                else: add(hat(110), t0+b*beat/2, 0.08, 0.65)
            if k >= 1:
                for b in (0, 3, 6): add(pluck(nota(k, b % 3*2, 1), beat), t0+b*beat/2, 0.09, 0.3)
        elif estilo == 'marimba':
            pat = [0, 2, 4, 2, 0, 4, 2, 4]
            for i, gr in enumerate(pat): add(marimba(nota(k, gr, 1), beat*0.8), t0+i*beat/2, 0.20, 0.3+0.05*i)
            for m in ac: add(pad(m, bar), t0, 0.05)
            for b in range(4):
                add(baixo(nota(k, 0, -1), beat*0.6, 6), t0+b*beat, 0.26); add(shaker(), t0+b*beat+beat/2, 0.08, 0.7)
                add(shaker(), t0+b*beat, 0.05, 0.7)
            add(kick(20), t0, 0.35); add(kick(20), t0+2*beat, 0.35); add(palma(), t0+beat, 0.20); add(palma(), t0+3*beat, 0.20)
        elif estilo == 'noticia':
            for b in range(4):
                for m in ac: add(cordas_st(m, beat*0.35), t0+b*beat, 0.10, 0.4)
                add(cordas_st(ac[0]+12, beat*0.3), t0+b*beat+beat*0.5, 0.06, 0.6)
            for b in range(16): add(tique(), t0+b*beat/4, 0.09 if b % 4 else 0.15, 0.65)
            add(timpano(nota(k, 0, -2)), t0, 0.40)
            if k % 2 == 1: add(timpano(nota(k, 4, -2)), t0+3*beat, 0.25)
            add(baixo(nota(k, 0, -1), bar*0.9, 1), t0, 0.22)
        elif estilo == 'investigacao':
            camin = [0, 2, 4, 5] if k % 2 == 0 else [4, 2, 1, 0]
            for b, gr in enumerate(camin): add(baixo(nota(k, gr, -1), beat*0.9, 4), t0+b*beat, 0.32)
            for b in range(4): add(vassoura(beat*0.9), t0+b*beat, 0.03, 0.6)
            add(caixa(28, 7000), t0+beat, 0.10); add(caixa(28, 7000), t0+3*beat, 0.10)
            add(vibra(ac[2]+12, beat*2.5), t0+0.5*beat, 0.12, 0.35)
            if rng.random() < 0.6: add(vibra(ac[1]+12, beat*2), t0+2.5*beat, 0.09, 0.65)
            for m in ac[:2]: add(pad(m-12, bar, 0.005), t0, 0.05)
        t0 += bar; k += 1
    out /= np.abs(out).max()*1.25 + 1e-9
    # efeito nas trocas de cena, próprio de cada estilo
    for tc in cortes:
        if estilo in ('piano', 'lofi'):
            n = int(sr*0.25); tt = np.arange(n)/sr; w = np.sin(2*np.pi*f(base+24)*tt)*np.exp(-tt*10)*0.10
            i = int((tc-0.05)*sr)
        elif estilo in ('tensao', 'noticia'):
            n = int(sr*0.6); tt = np.arange(n)/sr; w = (np.sin(2*np.pi*(55-15*tt)*tt)*0.5+flt(rng.standard_normal(n), hi=400)*0.2)*np.exp(-tt*6)*0.6
            i = int((tc-0.02)*sr)
        elif estilo == 'trap':
            n = int(sr*0.5); tt = np.arange(n)/sr; w = flt(rng.standard_normal(n), lo=2000)*(tt/0.5)**3*0.25
            i = int((tc-0.5)*sr)
        else:
            n = int(sr*0.45); tt = np.arange(n)/sr; w = flt(rng.standard_normal(n), lo=800, hi=6000)*np.sin(np.pi*tt/0.45)**2*0.30
            i = int((tc-0.3)*sr)
        if 0 <= i and i+n < N: out[i:i+n, 0] += w; out[i:i+n, 1] += w
    if estilo == 'lofi':  # chiado de vinil
        cr = (rng.random(N) < 0.0006)*rng.standard_normal(N)*0.25+flt(rng.standard_normal(N), lo=3000)*0.002
        out[:, 0] += cr; out[:, 1] += cr
    out = np.tanh(out*1.1)/np.tanh(1.1)
    fi = int(sr*0.8); out[:fi] *= np.linspace(0, 1, fi)[:, None]; fo = int(sr*1.5); out[-fo:] *= np.linspace(1, 0, fo)[:, None]
    data = (np.clip(out, -1, 1)*32767).astype(np.int16)
    with wave.open(path, 'wb') as wv:
        wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(sr); wv.writeframes(data.tobytes())
    return bpm
