# Teleprompter

Aplicativo de teleprompter para gravar vídeos lendo o roteiro na tela.
Funciona no navegador, sem internet e sem instalar nada. Os roteiros ficam
guardados no próprio aparelho.

## Como usar

1. Abra `index.html` (dois cliques) no Chrome, Edge ou Firefox.
2. Toque em **+ Novo roteiro**, cole ou escreva o texto (ou use **Importar .txt**).
3. Toque em **Iniciar**. Ajuste velocidade, tamanho da letra e largura do texto.
4. Espaço (ou um toque na tela) inicia e pausa a rolagem.

## Formatação do roteiro

| Escreva | Aparece como |
|---|---|
| `# Abertura` | Título de bloco, em destaque |
| `[pausa]`, `[sorrir]` | Marcação de cena, em itálico e cor diferente |
| Linha em branco | Novo parágrafo |

## Recursos

- Rolagem contínua com velocidade ajustável e contagem regressiva.
- Faixa-guia na altura dos olhos (posição ajustável), barra de progresso,
  tempo decorrido e tempo restante estimado.
- Espelhamento horizontal (para vidro de teleprompter) e vertical.
- Quatro combinações de cores.
- Câmera ao fundo, para olhar para a lente enquanto lê, e gravação do vídeo
  com áudio (arquivo baixado ao parar). Exige endereço `https://` ou
  Chrome/Edge no computador.
- Atalhos de teclado; controles remotos e pedais Bluetooth que enviam
  Espaço, setas ou Page Up/Page Down também funcionam.
- Tela cheia; no celular, pode ser instalado como aplicativo (PWA) quando
  publicado em endereço `https://`.

## Atalhos

| Tecla | Ação |
|---|---|
| Espaço | Iniciar / pausar |
| ↑ ↓ | Mais rápido / mais devagar |
| ← → | Voltar / avançar um trecho |
| + − | Letra maior / menor |
| Home | Voltar ao começo |
| M | Espelhar |
| F | Tela cheia |
| C / R | Câmera / gravar |
| Esc | Sair |
| Ctrl + Enter (no editor) | Abrir o prompter |
