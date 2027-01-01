# Rotina "Estudo de Caso" – Prevenção Ativa

## Qual tema usar
Fuso America/Belem. dias = (data de hoje - 2026-12-13) em dias. turno = 0 se for manhã, 1 se for tarde/noite.
id = ((dias*2 + turno + 8) mod 60) + 1   (lote manual cobriu os temas 3 a 9)  -> pegar em temas.json o item com esse id.

## Regra visual (pedido do Nelsi, 01/01/2027 – substitui os "modelos" antigos)
O Nelsi reclamou que os vídeos pareciam todos iguais: o boneco vetorial chapado, os cartões e a legenda
saíam sempre com a mesma cara. Agora cada vídeo sai num ESTILO VISUAL completo, em rodízio:
- estilo = ["hq", "blueprint", "neon", "giz"][id mod 4]  -> campo "estilo" do roteiro (NÃO use mais o campo "modelo").
  hq        = história em quadrinhos: contorno preto grosso, cores chapadas, retícula, quadro de HQ na página,
              balão de explosão nos alertas, legenda em caixa amarela (fonte Bangers).
  blueprint = planta técnica: cena em linhas brancas sobre papel azul quadriculado, carimbo de prancha,
              letra de desenhista (Architects Daughter).
  neon      = fundo preto, cena em contorno neon com brilho, legenda cinética em blocos grandes (Orbitron).
  giz       = quadro-negro de sala de aula: traço de giz na lousa verde, moldura de madeira, letra à mão (Kalam).
- O estilo é aplicado pelo gerador (estilos.py) sobre o cenário e em todos os elementos: abertura, etiquetas,
  legenda, listas, checklist, norma e transições. As fontes ficam em assets/fontes e são instaladas sozinhas.
- Nunca repita o estilo do vídeo anterior (id-1). Só troque o estilo da fórmula se houver motivo forte.
- Na mensagem ao Nelsi, informe o estilo usado (em vez de "modelo").
- O cenário continua sendo desenhado em vetor (cenarios/<id>.py): o filtro do estilo transforma esse desenho.
  Por isso desenhe formas bem definidas, com contraste entre as áreas (o contorno nasce das bordas de cor).
- cenário = arquivo NOVO cenarios/<id>.py, desenhado para o caso do tema (local, equipamento,
  roupa do personagem, hora do dia). Use cenarios/39.py como referência de estrutura.
  Ele precisa definir desenhar(c, t, quadro, g) e, se quiser, ETIQUETA_Y.
  "g" dá acesso às funções do gerador: g.trabalhador(c, x, y, escala, pose, t, cinto=, uniforme=, calca=,
  colete=, capacete=, ang=, olhar=), g.rr, g.text, g.hexc, g.eout, g.eback, g.cl, g.W, g.H.
  Poses: normal, aponta, pare, bracos, puxa. cinto=True desenha o cinto tipo paraquedista.
  Cada cena do roteiro escolhe um "quadro" (ex.: vazio, em_cima, queda, correto) que o cenário desenha.
  O mesmo cenário aparece nítido nas cenas do caso e desfocado atrás de abertura, listas, norma e fechamento.
- Mude o cenário de verdade a cada tema: hospital, subestação, obra, mina, frigorífico, oficina, campo etc.
  Cores do céu/ambiente, chão, equipamentos e uniforme devem combinar com o local do caso.
- O jeito certo (quadro do checklist) mostra a proteção correta desenhada (ancoragem, bloqueio, EPC etc.).
- Personagem sempre com capacete e uniforme. Nos quadros do erro, desenhe só o que faltou de fato no caso.

## Música e dinâmica (pedido do Nelsi, 28/12/2026)
Os vídeos não podem repetir o mesmo padrão de música nem de movimento. O gerador tem 8 estilos de trilha
e 6 dinâmicas de câmera (veja a lista no topo de trilhas.py).
- musica: pulso, tensao, lofi, piano, trap, marimba, noticia, investigacao
- dinamica: aproxima, afasta, deriva, diagonal, batida, impacto
- Por padrão: musica = ESTILOS[(id*3) mod 8] e dinamica = DINAMICAS[(id*5+1) mod 6], então vídeos seguidos
  (manhã e tarde) nunca saem iguais. Pode trocar pelo campo "musica"/"dinamica" do roteiro quando outro estilo
  combinar melhor com o caso (ex.: tensao ou piano em caso com morte, marimba em vídeo de boas práticas),
  desde que não repita a combinação do vídeo anterior (id-1).
- O gerador imprime no início: estilo, musica (bpm) e dinamica. Informe os três na mensagem ao Nelsi.

## Como gerar
1. pip install --break-system-packages pycairo numpy scipy  (se faltar)
2. Escrever cenarios/<id>.py (cenário exclusivo do caso) e roteiros/<id>.json no formato de roteiros/39.json
   (campos: "id", "estilo", "cenario": "cenarios/<id>.py", "quadro_fim", "quadro" em cada cena; opcionais "musica" e "dinamica")
3. python3 gerar_video.py roteiros/<id>.json Estudo_de_Caso_<id>.mp4
   Teste rápido: renderize e extraia quadros com ffmpeg; confira se o personagem não sai do quadro,
   se nada fica atrás da legenda (faixa de y 1560 a 1840) ou dos cartões, e se a cena conta o caso sem texto.

## Formato do roteiro (JSON)
- titulo, nr (aparece na etiqueta do topo, ex.: "NR-35 · ANCORAGEM")
- cenas: lista de 8 a 9 cenas, duração total da lista entre 33 e 38 s. Cada cena tem "tipo", "duracao" (3,2 a 4,8 s), "legenda" (até 9 palavras) e "destaques" (1-2 palavras da legenda, em amarelo).
  - abertura: titulo, sub  (sempre a primeira, sem legenda)
  - personagem: quadro (desenhado pelo cenário do caso), alerta (true/false), etiqueta (texto curto em maiúsculas)
  - barras: titulo, barras [{rotulo, valor (número), texto, cor}], quadro
  - numero: valor (ex. "60%"), texto (com fonte entre parênteses). SÓ use número com fonte real e conhecida; sem fonte segura, não use esta cena.
  - lista: modo "x" (erros) ou "ok", titulo, itens (3 a 5, curtos)
  - checklist: titulo, itens (3 a 4) – a forma correta
  - norma: norma (ex. "NR-35"), texto (até 30 palavras, fiel à norma, sem citar item numérico se não tiver certeza)
- fechamento: frase ("Antes de ..., pergunte:") e destaque (pergunta em amarelo)
- legenda_post: texto para Instagram/TikTok (gancho, explicação, exigência da NR, pergunta para comentários, 5-7 hashtags). Sem emojis.

Estrutura narrativa: abertura -> 2-3 cenas do caso (o que aconteceu) -> cena do porquê (barras/numero) -> lista do que faltou -> checklist do jeito certo -> norma -> fechamento.
Todos os personagens aparecem com EPI (capacete e uniforme). Nome do mascote: Nelsi.
