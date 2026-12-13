# Rotina "Estudo de Caso" – Prevenção Ativa

## Qual tema usar
Fuso America/Belem. dias = (data de hoje - 2026-12-13) em dias. turno = 0 se for manhã, 1 se for tarde/noite.
id = ((dias*2 + turno + 8) mod 60) + 1   (lote manual cobriu os temas 3 a 9)  -> pegar em temas.json o item com esse id.

## Como gerar
1. pip install --break-system-packages pycairo numpy scipy  (se faltar)
2. Escrever roteiros/<id>.json no formato do exemplo roteiros/exemplo_nr33.json
3. python3 gerar_video.py roteiros/<id>.json Estudo_de_Caso_<id>.mp4

## Formato do roteiro (JSON)
- titulo, nr (aparece na etiqueta do topo, ex.: "NR-35 · ANCORAGEM")
- cenas: lista de 8 a 9 cenas, duração total da lista entre 33 e 38 s. Cada cena tem "tipo", "duracao" (3,2 a 4,8 s), "legenda" (até 9 palavras) e "destaques" (1-2 palavras da legenda, em amarelo).
  - abertura: titulo, sub  (sempre a primeira, sem legenda)
  - personagem: fundo ("ceu" ou "interno"), prop (tanque, telhado, painel, andaime, escada, maquina, quimico, escavacao ou omitir), pose (normal, aponta, pare, bracos), alerta (true/false), etiqueta (texto curto em maiúsculas)
  - barras: titulo, barras [{rotulo, valor (número), texto, cor}], pose
  - numero: valor (ex. "60%"), texto (com fonte entre parênteses). SÓ use número com fonte real e conhecida; sem fonte segura, não use esta cena.
  - lista: modo "x" (erros) ou "ok", titulo, itens (3 a 5, curtos)
  - checklist: titulo, itens (3 a 4) – a forma correta
  - norma: norma (ex. "NR-35"), texto (até 30 palavras, fiel à norma, sem citar item numérico se não tiver certeza)
- fechamento: frase ("Antes de ..., pergunte:") e destaque (pergunta em amarelo)
- legenda_post: texto para Instagram/TikTok (gancho, explicação, exigência da NR, pergunta para comentários, 5-7 hashtags). Sem emojis.

Estrutura narrativa: abertura -> 2-3 cenas do caso (o que aconteceu) -> cena do porquê (barras/numero) -> lista do que faltou -> checklist do jeito certo -> norma -> fechamento.
Todos os personagens aparecem com EPI (capacete e uniforme). Nome do mascote: Nelsi.
