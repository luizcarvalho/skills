# Os 20 efeitos: o que são e como aplicar em outros vídeos

Este guia explica cada efeito do reel de um jeito que serve para **qualquer vídeo de
fala para a câmera**, não só para este reel. Cada efeito pode ser usado sozinho para
destacar uma palavra num vídeo comum.

Cada efeito tem um corte de exemplo em [`examples/`](examples/README.md), tirado do reel
final (com som). As receitas originais, com medidas quadro a quadro, ficam em
`effects/NN-*.md` (em inglês). O código de cada efeito é a função `fxNN` em
`scripts/pipeline/render.py`.

## Como ler este guia

Para cada efeito você encontra:

- **O que é:** o que o público vê.
- **Quando usar:** em que tipo de vídeo ou frase ele funciona melhor.
- **Precisa de:** as camadas de base (veja abaixo).
- **Como aplicar:** o passo a passo, com os tempos em quadros a 30 fps (`k` = quadros
  desde o início do efeito, `n` = duração do efeito).
- **Adapte:** o que trocar para a sua marca e o seu vídeo.
- **Som:** o efeito sonoro que acompanha.
- **Cuidado:** os erros que já aconteceram.
- **Exemplo:** o corte em `examples/`.

## Base comum (vale para todos)

Quase todo efeito depende de quatro coisas, geradas uma vez por vídeo:

| Camada | O que é | Script |
| --- | --- | --- |
| **Máscara da pessoa** (`A`) | Um mapa 0-1 por quadro dizendo onde está a pessoa. Permite pôr coisas **atrás** dela. | `analyze.py` (MediaPipe selfie multiclass) |
| **Caixa do rosto** (`f`) | Centro (`cx`, `cy`), largura e altura do rosto, topo da cabeça (`crown`), queixo (`y1`). Ancora textos e cortes na cabeça. | `analyze.py` + `track.py` (suavizado) |
| **Fundo limpo** (`plate.png`) | A sala sem a pessoa. Usado quando a pessoa sai do lugar. | `plate.py` |
| **Tempo das palavras** | Início de cada palavra falada (Whisper), com a primeira palavra ancorada no início real da voz. | `transcribe_front.py` + `cut.py` |

Regras que valem para todos os efeitos:

1. **Gatilho na palavra.** O efeito entra **8 quadros (0,27 s) depois do início da
   primeira palavra** do nome. Antes disso a pessoa ainda não "disse" nada, e o efeito
   parece adiantado. Exceção: efeitos de destruição (Paper tear) entram 4 quadros depois da
   palavra-ação ("tear").
2. **Efeito acaba quando o próximo começa.** Num vídeo comum, dê a cada efeito de 1 a 1,5 s
   (30 a 45 quadros). Mais que isso e ele vira cenário.
3. **A pessoa continua falando.** Nunca congele o quadro. Até os efeitos de tela cheia
   (Banknote, Impact frame, Press front) são refeitos a cada quadro a partir do vídeo ao
   vivo, então a boca mexe.
4. **Deslocamento em pixel inteiro.** Mover a pessoa por frações de pixel borra o rosto.
   Arredonde o deslocamento e use `np.roll`.
5. **Máscara endurecida** quando a pessoa vai na frente de algo: `clip((A - 0,35) / 0,3)`.
   A máscara crua deixa um halo de sala em volta do cabelo.
6. **Som em todo efeito.** Um efeito sem som parece erro de edição.
7. **Três cores.** Todo o reel usa só as cores da marca (aqui: vermelho `#FB0101`, preto,
   branco) mais o papel creme dos efeitos impressos. Troque `RED`, `BLACK`, `WHITE` e
   `PAPER` no topo do `render.py`.

### Duas categorias

- **Sobreposições** (a pessoa e a sala continuam na tela, algo é desenhado por cima ou
  por trás): Live cursor, Day dial, Predict keys, Orbit ring, Post wall, Comment drop,
  Sketch words, Head stack, Rack focus, Dolly zoom, Blade slice, Clone row, Code body.
  O painel lateral fica visível.
- **Telas cheias** (o quadro inteiro vira outra coisa): Letter dive, Layer explode,
  Banknote, Impact frame, Press front, Paper tear. O painel lateral some. Entram com
  **corte seco**, sem transição.

Para um vídeo comum, alterne as duas: depois de uma tela cheia, volte ao vídeo ao vivo
por pelo menos 1 s antes da próxima.

---

## 00 - Hook caption (legenda de gancho)

- **O que é:** uma linha simples ("Feito com uma skill do Claude") sobre três caixas
  brancas com texto preto ("20 efeitos de vídeo / em 20 segundos, / feitos pelo Claude"),
  na metade de baixo da tela, nos primeiros 2 s.
- **Quando usar:** em qualquer Reel ou Short. É a promessa do vídeo em até 3 linhas, para
  quem assiste sem som.
- **Precisa de:** nada.
- **Como aplicar:**
  1. Escreva a promessa em 3 linhas curtas (até ~22 caracteres cada).
  2. Cada linha em uma caixa branca arredondada (raio 12 px), justa ao texto (margem de
     18 px), fonte sans negrito ~62 px, entrelinha de ~91 px.
  3. A linha simples acima vai em branco com contorno preto de 4 px, ~46 px.
  4. Posição: o centro das caixas fica um pouco à direita do meio (x ≈ 690) para não
     cobrir o painel lateral; topo em y ≈ 1250.
  5. Mostre do quadro 0 ao 58 (~2 s) e corte seco.
- **Adapte:** o texto e a posição (deixe livre a área do rosto e a faixa de baixo, onde o
  Instagram põe a legenda e os botões).
- **Som:** nenhum próprio.
- **Cuidado:** não deixe a legenda sobre o queixo ou a boca; quem assiste lê o rosto.
- **Exemplo:** [`examples/00-hook-caption.mp4`](examples/00-hook-caption.mp4)

## 01 - Running list (lista lateral)

- **O que é:** um cartão preto à esquerda ("NESTE VÍDEO", contador "06 / 20") com os 20
  nomes. Uma pílula branca desliza até o efeito atual; os já vistos ficam brancos, os que
  vêm ficam cinza. No rodapé, "+ 40 efeitos extras" ganha um fundo vermelho no fim.
- **Quando usar:** qualquer vídeo de lista ("5 ferramentas", "7 erros", "10 dicas"). Mostra
  onde a pessoa está e segura até o fim quem quer ver o resto.
- **Precisa de:** o início de cada item (tempo das palavras).
- **Como aplicar:**
  1. Cartão em x 16-332, y 224-1126, preto com 93% de opacidade, borda da cor da marca.
  2. Logo pequeno no topo, título e contador `NN / total` em fonte mono.
  3. Uma linha a cada 38 px: número (mono, cor da marca) + nome (sans negrito 23 px).
  4. A pílula branca anda até a linha nova em 3 quadros (curva suave), no mesmo quadro em
     que o efeito entra. O contador e as cores trocam na metade do movimento.
  5. O cartão some nas telas cheias e volta junto com o vídeo ao vivo.
- **Adapte:** os nomes, o título, o rodapé (use para uma promessa extra: "+ bônus no
  link", "lista completa no post").
- **Som:** nenhum próprio; o som de cada efeito marca a troca. Se quiser, um "tic" bem
  baixo (−24 dB) a cada troca.
- **Cuidado:** a pílula deve trocar junto com o efeito, nunca antes da palavra.
- **Exemplo:** [`examples/01-running-list.mp4`](examples/01-running-list.mp4) (8 s,
  mostra 6 trocas seguidas)

## 02 - Live cursor

- **O que é:** um cursor de mouse com a etiqueta "Claude" chega da direita, desenha uma
  caixa de seleção (estilo Figma) em volta da cabeça com a medida ao vivo ("largura × altura") e **arrasta a
  pessoa** para os lados. A sala fica parada.
- **Quando usar:** para falar de design, edição, ferramentas, IA que "mexe" em algo; ou
  para apresentar uma pessoa ("este aqui sou eu").
- **Precisa de:** máscara, caixa do rosto, preenchimento do fundo (`fill_behind`).
- **Como aplicar:**
  1. Caixa: largura = 1,3 × largura do rosto, do topo da cabeça − 30 px até o queixo
     + 40 px. Contorno de 3 px da cor da marca e 8 alças brancas de 14 px.
  2. k 0-4: o cursor entra pela direita (x 1080 → canto da caixa), curva de saída.
  3. k 5-9: a caixa cresce do canto superior esquerdo até o tamanho final; a etiqueta com
     a medida `L × A` mostra o tamanho atual.
  4. k 10-24: o cursor "pega" a alça inferior esquerda e arrasta a pessoa: deslocamento
     0 → −48 px → +40 px → +32 px. Recorte a pessoa com a máscara endurecida, desloque em
     pixel inteiro e preencha o buraco com o entorno do quadro (`fill_behind`). Borre na
     horizontal **só enquanto** a velocidade for ≥ 3 px/quadro.
  5. k 25-32: a caixa respira (a medida oscila uns pixels), o cursor balança.
  6. k 33: tudo some (corte seco).
- **Adapte:** o nome na etiqueta do cursor (o nome da ferramenta ou o seu), as cores.
- **Som:** 5 cliques de mouse, um em cada ação (chegada, início da caixa, pega, solta,
  pega de novo).
- **Cuidado:** use a caixa da cabeça e do peito, não a da máscara inteira (os braços a
  deixam larga demais). Se a pessoa sentar na frente de uma cadeira, não existe fundo
  limpo: use o `fill_behind` em vez do `plate.png`.
- **Exemplo:** [`examples/02-live-cursor.mp4`](examples/02-live-cursor.mp4)

## 03 - Clone row

- **O que é:** corte seco para um plano mais aberto; seis cópias da pessoa saem de trás
  dela, menores e mais escuras quanto mais longe, todas falando juntas.
- **Quando usar:** "multiplicar", "escalar", "time", "agentes", "fazer o trabalho de 5
  pessoas".
- **Precisa de:** máscara, caixa do rosto, fundo limpo (borrado).
- **Como aplicar:**
  1. Fundo: o `plate` com desfoque gaussiano (σ 9) e 80% do brilho.
  2. A pessoa principal em escala 0,66, apoiada na base do quadro, um pouco à direita do
     centro (x ≈ 590).
  3. Seis clones em três pares: escala relativa 0,60 / 0,73 / 0,86, brilho 55% / 68% / 82%,
     deslocamento lateral de ±190 a ±560 px. Os mais distantes ficam mais altos.
  4. Cada par sai de trás da pessoa em 6 quadros (primeiro os mais próximos, um quadro de
     diferença entre os pares), com borrão horizontal proporcional à velocidade.
  5. Nos últimos 5 quadros os clones voltam para trás dela.
  6. Desenhe do mais distante para o mais próximo; a pessoa principal por último.
- **Adapte:** o número de clones (2 a 8), o espaçamento.
- **Som:** um "whoosh" grave curto no corte.
- **Cuidado:** todos os clones vêm do mesmo quadro ao vivo, então a boca de todos mexe
  igual. Isso é proposital.
- **Exemplo:** [`examples/03-clone-row.mp4`](examples/03-clone-row.mp4)

## 04 - Day dial

- **O que é:** um ponteiro de relógio gira em volta da cabeça e, por onde passa, a sala
  vira um mostrador impresso (números 1-12, "day" entre eles, a palavra "dial" girando na
  ponta). A pessoa fica na frente.
- **Quando usar:** tempo, rotina, "em 24 h", "todo dia", prazos, produtividade.
- **Precisa de:** máscara, caixa do rosto.
- **Como aplicar:**
  1. Centro do mostrador = na cabeça (x = centro do rosto − 30, y = topo do rosto + 15%
     da altura). Raio 285 px.
  2. Desenhe o mostrador uma vez (sprite): círculo, 60 marcas, números serifados, o 12 na
     cor da marca, "day" em itálico entre os números, sobre papel creme.
  3. k 0-8: o ponteiro dá uma volta e revela o mostrador por onde passa (máscara angular
     `ângulo do pixel < ângulo do ponteiro`).
  4. Meio: o ponteiro segue girando; uma sombra em cunha acompanha o ponteiro.
  5. Últimos 8 quadros: o ponteiro dá outra volta e "apaga" o mostrador, devolvendo a sala.
  6. Ponha a pessoa na frente com a máscara endurecida.
- **Adapte:** as palavras ("day" → "hora", "semana"), as cores do ponteiro.
- **Som:** tique-taque a cada ~4 quadros durante o giro. Bom lugar para a trilha entrar.
- **Cuidado:** se o centro cair fora da tela (pessoa muito à direita), limite o x a ~700.
- **Exemplo:** [`examples/04-day-dial.mp4`](examples/04-day-dial.mp4)

## 05 - Predict keys

- **O que é:** um teclado de celular sobe de baixo; o nome é digitado tecla por tecla (a
  tecla aparece ampliada), com três sugestões de autocompletar em cima. No fim, a caixa fica
  vermelha (enviado).
- **Quando usar:** escrever, prompts, mensagens, "o que eu digitei", buscas, IA que
  completa o texto.
- **Precisa de:** só o tempo da palavra.
- **Como aplicar:**
  1. Teclado de 700 px de largura em x 190, y 1250, fundo escuro translúcido.
  2. k 0-6: sobe 400 px com um pequeno salto no fim.
  3. A partir de k 4: uma letra a cada 2 quadros. A tecla da letra atual aparece ampliada
     acima do teclado, com a letra na cor da marca. Cursor piscando a cada 4 quadros.
  4. Sugestões: palavras reais para o que já foi digitado; a sugestão "certa" fica com
     fundo da cor da marca.
  5. Quando termina (k 27): texto e botão de enviar na cor da marca; as sugestões mudam
     para as próximas palavras.
  6. Últimos 4 quadros: o teclado desce.
- **Adapte:** a frase digitada (pode ser uma busca, um prompt real), as sugestões.
- **Som:** um clique de tecla por letra e um "ding" ao enviar.
- **Cuidado:** a digitação deve acabar antes do próximo efeito; frases longas pedem 1
  letra por quadro.
- **Exemplo:** [`examples/05-predict-keys.mp4`](examples/05-predict-keys.mp4)

## 06 - Orbit ring

- **O que é:** o texto "ORBIT RING ·" gira em elipse em volta da cabeça. Na metade de trás
  as letras são brancas, menores, borradas e passam **atrás** da cabeça; na metade da
  frente são maiores, da cor da marca, e passam na frente.
- **Quando usar:** um conceito "em volta" de alguém ou de algo: "tudo gira em torno de",
  marca pessoal, foco, nomes de produtos.
- **Precisa de:** máscara, caixa do rosto.
- **Como aplicar:**
  1. Elipse centrada na cabeça: semieixo vertical = (queixo + 110 − topo) / 2, horizontal
     = 1,45 × o vertical. Limite o centro para a elipse caber na tela.
  2. Para cada letra: ângulo = posição na frase + rotação (π/30 por quadro, meia volta por
     segundo). Profundidade = (sen + 1) / 2 → tamanho de 66 a 130 px.
  3. Duas camadas: as letras de trás vão sob a pessoa (camada → pessoa por cima com a
     máscara), as da frente por cima de tudo.
  4. k 0-6: o anel encolhe de 2× para 1× enquanto aparece. Últimos 4 quadros: abre para
     1,6× e some.
- **Adapte:** o texto (curto, repetido 2×), a fonte (serifada negrito fica bem).
- **Som:** um "whoosh" curto quando o anel se forma.
- **Cuidado:** sem a camada de trás passando atrás da cabeça, parece só texto girando por
  cima. É a máscara que vende o 3D.
- **Exemplo:** [`examples/06-orbit-ring.mp4`](examples/06-orbit-ring.mp4)

## 07 - Code body

- **O que é:** uma linha da cor da marca desce pela tela (varredura); por onde passa, a sala
  fica escura e coberta de código, e o corpo da pessoa vira código: pele em branco, roupa
  na cor da marca. A pessoa continua falando.
- **Quando usar:** programação, IA, "por trás", "o código que fez isso", automação.
- **Precisa de:** máscara.
- **Como aplicar:**
  1. Fundo: a sala em cinza com 22% do brilho + texto de código rolando 2 px por quadro.
  2. Corpo: monte um mapa de texto mono pequeno (13 px) e use-o como textura sobre a
     pessoa; troque o mapa a cada 3 quadros (o código "pisca").
  3. Cor do corpo: luminância normalizada da pessoa × cor (branco na pele, cor da marca na
     roupa). Detecte a roupa por matiz/saturação (aqui camisa azul e calça preta).
  4. k 0-4: a linha de varredura desce do topo à base revelando o efeito. Últimos 4
     quadros: sobe devolvendo o vídeo. A linha tem 6 px da cor da marca com brilho em volta.
- **Adapte:** o texto do código (o reel usa o próprio `render.py`), o filtro de cor da
  roupa para a roupa da sua gravação.
- **Som:** um impacto médio na varredura e um "glitch" curto de 10 ms perto do fim.
- **Cuidado:** use o código de verdade, legível de perto: quem pausa o vídeo lê.
- **Exemplo:** [`examples/07-code-body.mp4`](examples/07-code-body.mp4)

## 08 - Post wall

- **O que é:** um painel escuro desce do topo com uma grade de quadrados. Cada quadrado é
  um segundo de gravação bruta: cinza escuro = sem fala, claro = tomada, cor da marca =
  usado no vídeo final. Um contador de segundos e de tomadas sobe enquanto a grade enche.
- **Quando usar:** bastidores, "quanto trabalho deu", métricas, "275 segundos para 25 de
  vídeo", qualquer dado que caiba numa grade.
- **Precisa de:** os dados (aqui: os trechos usados e as tomadas transcritas).
- **Como aplicar:**
  1. Painel de 700 × 470 px em (360, 1120), 25 colunas × 11 linhas.
  2. k 0-3: o painel cai do topo.
  3. k 3-20: os quadrados acendem em ordem (curva de saída), cada um "estoura" do centro.
     O contador `SEC 000` e o número de tomadas acompanham.
  4. k 20: os quadrados usados ficam na cor da marca, junto com os números.
  5. Últimos 4 quadros: o painel sobe.
  6. Legenda no pé: "1 quadrado = 1 segundo gravado" e "■ usado neste reel".
- **Adapte:** **use dados reais.** Troque `RAW_SEC` e a origem dos estados pelos seus.
- **Som:** tiques rápidos enquanto a grade enche e um "ding" quando acende a cor.
- **Cuidado:** número inventado tira o valor do efeito; se não tiver dado, use outro.
- **Exemplo:** [`examples/08-post-wall.mp4`](examples/08-post-wall.mp4)

## 09 - Letter dive

- **O que é:** tela cheia de papel. A palavra "dive." é digitada em serifa gigante, e as
  letras são janelas para o vídeo ao vivo. A câmera mergulha na haste do "i" até o vídeo
  voltar a ocupar a tela.
- **Quando usar:** "mergulhar", "ir fundo", "dentro de", transições para outro assunto.
- **Precisa de:** só o vídeo ao vivo.
- **Como aplicar:**
  1. Ajuste o tamanho da fonte para a palavra ocupar ~1010 px de largura; base em y 1247.
  2. k 0-2: o papel cobre a tela de cima para baixo (wipe).
  3. k 3-11: uma letra a cada ~1,4 quadro. Cada letra é uma máscara que mostra o vídeo ao
     vivo; o ponto final é um quadrado da cor da marca.
  4. k 12-20: zoom exponencial (até 40×) centrado na haste do "i", que se move para o
     centro da tela. A haste enche a tela com o vídeo ao vivo.
  5. k 21: volta o vídeo normal (corte seco).
- **Adapte:** a palavra (escolha uma com uma letra de haste alta: i, l, t, d), a fonte.
- **Som:** cliques de tecla na digitação e um "whoosh" que sobe no mergulho, com um
  impacto grave ao chegar.
- **Cuidado:** calcule a posição da haste pela máscara da letra, não "a olho", senão o zoom
  cai no papel.
- **Exemplo:** [`examples/09-letter-dive.mp4`](examples/09-letter-dive.mp4)

## 10 - Comment drop (CTA)

- **O que é:** a chamada para comentar. As letras "EDIT" aparecem gigantes na cor da marca,
  caem numa caixa de comentário do Instagram, a caixa vira um comentário publicado (com o
  avatar e o nome) e chega uma resposta "você · agora · EDIT". Embaixo, três caixas de
  legenda aparecem no ritmo da fala: "Comente EDIT / que eu te envio a skill / com todas
  essas edições".
- **Quando usar:** em qualquer vídeo com automação de DM por comentário ("comente QUERO").
  É o efeito mais longo (~6 s) porque é o momento que gera resultado.
- **Precisa de:** o tempo das palavras da frase do CTA ("comente", "envio", "todas").
- **Como aplicar:**
  1. Caixa de comentário branca em x 358-1037, y 1100-1256, com avatar e "Adicione um
     comentário...".
  2. k 2-5: as 4 letras saltam acima da caixa, uma por quadro.
  3. k 17-21: as letras caem dentro da caixa e o texto é digitado; o botão "Publicar" fica
     da cor da marca.
  4. k 27: a caixa vira comentário publicado (nome, "· agora", palavra-chave na cor da
     marca, coração com curtidas subindo).
  5. Na palavra "comente": a resposta aparece abaixo e entra a 1ª legenda. Em "envio" a
     2ª, em "todas" a 3ª.
  6. O rodapé da lista lateral fica da cor da marca algumas palavras depois.
- **Adapte:** a palavra-chave (tem que ser a mesma da automação de DM), o nome, o avatar,
  a promessa.
- **Som:** "pop" na entrada de cada letra, impactos leves na queda, "ding" ao publicar,
  "pop" a cada legenda. **Baixe a trilha** durante a frase do CTA, para a voz ficar limpa.
- **Cuidado:** a palavra na tela tem que ser a palavra falada e a da automação. Se a
  pessoa disser "edit", a automação responde "edit".
- **Exemplo:** [`examples/10-comment-drop.mp4`](examples/10-comment-drop.mp4)

## 11 - Layer explode

- **O que é:** o quadro inclina em 3D e se separa nas suas camadas reais: SALA, TEXTO,
  PESSOA, LISTA e SOM (a onda da voz), cada uma com o nome e um contorno. Depois se juntam
  de novo e o quadro volta reto.
- **Quando usar:** "por trás", "como é feito", "camadas", explicar um processo, bastidores
  de edição.
- **Precisa de:** máscara, `fill_behind`, o áudio da voz (para a onda).
- **Como aplicar:**
  1. Monte 5 camadas RGBA: sala sem a pessoa, texto grande ("layer explode"), pessoa
     recortada, painel lateral, forma de onda da voz (os últimos 1,5 s em branco, o que vem
     em cor da marca).
  2. k 0-6: o quadro inteiro inclina para uma perspectiva média (homografia).
  3. k 6-10: as camadas se separam em profundidade (frente à esquerda, fundo à direita).
  4. k 10-20: tudo flutua de leve (±12 px). Os nomes das camadas são digitados.
  5. k 20-24: as camadas se juntam; k 24-28: o quadro volta reto.
  6. Fundo preto atrás de tudo; o painel lateral normal some.
- **Adapte:** os nomes das camadas (podem ser em português), o texto da camada TEXTO.
- **Som:** um "whoosh" grave de 0,3 s na inclinação.
- **Cuidado:** as camadas precisam ser reais (a sala sem a pessoa de verdade), senão a
  separação mostra a pessoa duas vezes.
- **Exemplo:** [`examples/11-layer-explode.mp4`](examples/11-layer-explode.mp4)

## 12 - Sketch words

- **O que é:** a sala vira papel pautado; a pessoa fica na frente com uma sombra suave. A
  palavra "sketch" é escrita à mão e "words" aparece em letras grandes com hachura a lápis
  na cor da marca, com um sublinhado ondulado no fim.
- **Quando usar:** ideias, rascunho, planejamento, "anotei", escrita, criatividade.
- **Precisa de:** máscara.
- **Como aplicar:**
  1. Fundo: papel creme com linhas horizontais a cada 70 px; sombra da pessoa (máscara
     deslocada 14 px para baixo e borrada, 35%).
  2. k 1-9: "sketch" (fonte manuscrita) é revelada da esquerda para a direita.
  3. k 9-18: o contorno de "words" aparece da esquerda para a direita; 2 quadros depois,
     a hachura cruzada da cor da marca preenche as letras. A hachura muda a cada 3 quadros
     (efeito de lápis vivo).
  4. Um halo branco em volta das letras separa o texto da pessoa.
  5. k 18-22: sublinhado ondulado de 10 px da cor da marca.
- **Adapte:** as palavras, a fonte manuscrita (Ink Free, ou outra parecida).
- **Som:** rabisco de lápis durante a escrita.
- **Cuidado:** coloque o texto onde não cobre o rosto (aqui, sobre o peito e a barriga).
- **Exemplo:** [`examples/12-sketch-words.mp4`](examples/12-sketch-words.mp4)

## 13 - Blade slice

- **O que é:** um fio branco cruza a tela na diagonal, passando pela boca; no quadro
  seguinte, a imagem se parte em duas ao longo dele, as metades escorregam em sentidos
  opostos com uma fenda da cor da marca, e a pessoa continua falando, partida.
- **Quando usar:** "cortar", "dividir", "antes e depois", "corte de custos", contraste.
- **Precisa de:** caixa do rosto.
- **Como aplicar:**
  1. Linha de corte pela boca (centro do rosto, 72% da altura do rosto), inclinada
     (direção 1080, −293: sobe para a direita).
  2. k 11: só o fio branco de 3 px (um quadro).
  3. k 12-22: metade de cima desliza para cima e para a esquerda pela linha; a de baixo para
     o lado oposto. Deslize de 55 a 85 px, fenda de 6 a 12 px pintada da cor da marca.
  4. Depois de k 23: o vídeo volta inteiro (corte seco).
- **Adapte:** a inclinação e a altura da linha (pelo pescoço também funciona).
- **Som:** um "shing" agudo de 70 ms exatamente no quadro do fio. Baixe a trilha um pouco
  antes.
- **Cuidado:** o efeito começa só no quadro 11. Os primeiros quadros são vídeo limpo para
  a palavra "Blade" ser ouvida antes do corte.
- **Exemplo:** [`examples/13-blade-slice.mp4`](examples/13-blade-slice.mp4)

## 14 - Head stack

- **O que é:** etiquetas com nomes de efeitos caem do topo e empilham na cabeça (três) e
  no ombro (cinco), tortas. No fim, a pilha desaba para a direita.
- **Quando usar:** "acumular", "tarefas demais", "tudo na cabeça", listas de ferramentas,
  sobrecarga.
- **Precisa de:** caixa do rosto (o topo da cabeça).
- **Como aplicar:**
  1. Cada etiqueta: retângulo branco (uma na cor da marca) de 228 × 66 px, contorno preto
     de 2 px, sombra, palavra grande mono + palavra pequena.
  2. Cabeça: 3 etiquetas, uma a cada 2,5 quadros, caem do topo em 4 quadros (curva de
     entrada, com borrão vertical na queda) e param no topo da cabeça, com 1-2° de
     inclinação.
  3. Ombro: 5 etiquetas, uma a cada 2 quadros a partir de k 3, empilhadas de baixo para
     cima ao lado da cabeça.
  4. k 20+: a pilha tomba: cada etiqueta gira até −120° e cai para a direita (curva
     quadrática), com atraso de cima para baixo.
- **Adapte:** os textos das etiquetas (tarefas, ferramentas, apps).
- **Som:** batidinhas leves a cada etiqueta que pousa e um baque grave no tombo.
- **Cuidado:** as etiquetas seguem o topo da cabeça a cada quadro; se a pessoa mexe a
  cabeça, a pilha mexe junto.
- **Exemplo:** [`examples/14-head-stack.mp4`](examples/14-head-stack.mp4)

## 15 - Rack focus

- **O que é:** a sala desfoca aos poucos, como uma lente abrindo; a pessoa fica nítida.
- **Quando usar:** "foco", "o que importa", destacar quem fala, separar uma frase importante.
  É o efeito mais discreto: bom para respirar entre dois efeitos fortes.
- **Precisa de:** máscara, `fill_behind`.
- **Como aplicar:**
  1. Pegue a sala sem a pessoa (`fill_behind` com raio 41).
  2. Desfoque de disco (bokeh), não gaussiano, em espaço linear (eleve a 2,2, desfoque,
     volte), em meia resolução. O raio sobe de 0 a 28 px do quadro 4 ao 26.
  3. Componha a pessoa nítida por cima com a máscara.
- **Adapte:** o raio máximo (mais forte em salas com luzes pontuais, que viram bolas).
- **Som:** só um crescendo grave; a trilha sobe aqui.
- **Cuidado:** sem o espaço linear, as luzes ficam apagadas em vez de virar bolas de luz.
- **Exemplo:** [`examples/15-rack-focus.mp4`](examples/15-rack-focus.mp4)

## 16 - Banknote

- **O que é:** corte seco para uma cédula de dinheiro: bordas guilhochê (linhas onduladas),
  um oval com o retrato da pessoa **gravado ao vivo** (linhas de gravura que seguem o rosto
  e mexem com a boca), microtexto em volta, selo com o logo e um número digitado ("8.254.")
  com a legenda "QUADROS GRAVADOS PARA ESTE REEL".
- **Quando usar:** dinheiro, preço, faturamento, "quanto vale", um número real que você quer
  que pareça valioso.
- **Precisa de:** máscara, caixa do rosto.
- **Como aplicar:**
  1. Faça a cédula uma vez (é estática): fundo papel, 14 linhas guilhochê em cada borda
     (uma em cinco da cor da marca), oval com 40 linhas onduladas, microtexto girando no
     oval, selo com o logo, cantos com o número.
  2. A cada quadro: recorte o retrato (rosto em 40% da altura), contraste local (CLAHE),
     e gere a gravura: duas famílias de senoides (horizontal e a 30°), deformadas pelo
     brilho; pinte de tinta onde a senoide < escuridão. Aplique dentro do oval.
  3. k 1-12: o número é digitado, um caractere por vez, no centro e nos 4 cantos.
  4. k 12+: zoom lento de 2% até o fim.
  5. O painel lateral some (tela cheia).
- **Adapte:** **o número precisa ser real** (aqui, quadros gravados). Troque o microtexto,
  o selo, a frase de rodapé ("ESTA NOTA NÃO É DINHEIRO. O NÚMERO É REAL.").
- **Som:** cinco cliques de caixa registradora / máquina de escrever, um por dígito.
- **Cuidado:** gravura em resolução cheia fica serrilhada: calcule em 2× e reduza.
- **Exemplo:** [`examples/16-banknote.mp4`](examples/16-banknote.mp4)

## 17 - Impact frame

- **O que é:** 24 quadros (0,8 s) em estilo mangá: a pessoa em tinta preta com contorno
  grosso, linhas de velocidade saindo do rosto e a palavra "IMPACT" gigante. Alterna entre
  um negativo vermelho com tremida (N) e um positivo branco (P), no padrão
  `L N N P P N N P P P P P P P P P N N P P P P P P` (L = vídeo ao vivo).
- **Quando usar:** o ponto alto do vídeo: um número chocante, uma revelação, "isso muda
  tudo". Use **uma vez** por vídeo.
- **Precisa de:** máscara, caixa do rosto.
- **Como aplicar:**
  1. Zoom de 1,45× no rosto (rosto um pouco à direita, topo da cabeça perto do topo).
  2. Tinta: filtro bilateral 2×, limiar adaptativo para as linhas, tudo abaixo de 55 de
     brilho vira preto; corpo abaixo do queixo todo preto; contorno de 5 px na silhueta.
  3. Linhas de velocidade: 240 cunhas finas partindo de 150-260 px do centro do rosto,
     só fora de um halo de 41 px em volta da pessoa. Sorteie de novo a cada 2 quadros.
  4. "IMPACT" em fonte black, ~1000 px de largura, em y 1400, com contorno preto grosso.
  5. Quadros N: fundo da cor da marca, palavra branca, imagem tremida até ±7 px. Quadros P:
     fundo branco, palavra da cor da marca.
- **Adapte:** a palavra (curta, em caixa alta: "UAU", "10X", "GRÁTIS").
- **Som:** os dois sons mais altos do vídeo: impactos graves nos negativos. A trilha chega
  ao pico.
- **Cuidado:** são exatamente 24 quadros; o próximo efeito começa logo depois, mesmo que a
  palavra seguinte ainda não tenha sido dita.
- **Exemplo:** [`examples/17-impact-frame.mp4`](examples/17-impact-frame.mp4)

## 18 - Dolly zoom

- **O que é:** o efeito "Vertigo": a parede atrás avança e cresce (até 1,9×) enquanto a
  pessoa mantém o mesmo tamanho, com borrão radial e vinheta.
- **Quando usar:** tensão, "percebi que", choque, virada na história.
- **Precisa de:** máscara, `fill_behind`.
- **Como aplicar:**
  1. Ponto de fuga um pouco acima e à esquerda do rosto (centro − 80, topo + 80).
  2. Escala do fundo de 1 a 1,9 entre k 10 e k 40 (curva suave). Os primeiros 10 quadros
     são o vídeo limpo, logo depois do Impact frame.
  3. Borrão radial proporcional à velocidade: média de 6 cópias levemente mais ampliadas.
  4. Vinheta de até 35% nas bordas.
  5. Pessoa nítida por cima com a máscara.
- **Adapte:** a força (1,5× é mais sutil), o ponto de fuga.
- **Som:** um impacto grave no começo do movimento e um crescendo.
- **Cuidado:** o fundo precisa estar sem a pessoa (`fill_behind`), senão aparece uma
  "sombra" ampliada dela atrás.
- **Exemplo:** [`examples/18-dolly-zoom.mp4`](examples/18-dolly-zoom.mp4)

## 19 - Press front

- **O que é:** corte seco para a capa de um jornal ("O Diário do Reel"): manchete, data,
  colunas com a lista de efeitos em texto, índice com os tempos reais de cada efeito, e no
  centro a foto da pessoa **em meio-tom ao vivo** (pontos que mexem com a boca).
- **Quando usar:** "notícia", "saiu na imprensa", anúncios, lançamentos, resumo do vídeo.
- **Precisa de:** máscara, caixa do rosto, os tempos de cada efeito (para o índice).
- **Como aplicar:**
  1. Monte a página uma vez (estática): papel jornal `#F2F0EA`, cabeçalho em serifa
     condensada, linhas de divisão (uma da cor da marca), manchete, 3 colunas, índice,
     citação, errata, expediente, logo. Adicione ruído leve (σ 4) para parecer impresso.
  2. Furos de margem à esquerda da foto (detalhe de jornal antigo).
  3. A cada quadro: recorte o retrato (rosto em 36% da altura), converta em meio-tom de
     pontos a 45° (passo 9 px; raio = √(1 − brilho)) e cole na área da foto (576 × 875).
  4. O painel lateral some.
- **Adapte:** todo o texto, em português: nome do jornal, data, manchete, as colunas.
  **Calcule o índice dos tempos** a partir do cronograma real, não escreva à mão.
- **Som:** um impacto grave de prensa ou obturador no corte.
- **Cuidado:** textos em 15-17 px ficam ilegíveis no celular, mas aparecem em quem pausa.
  Escreva coisas que valham a pausa.
- **Exemplo:** [`examples/19-press-front.mp4`](examples/19-press-front.mp4)

## 20 - Paper tear

- **O que é:** a página de jornal rasga ao meio na palavra "tear": a metade esquerda sai
  para a esquerda, a direita gira e cai para a direita, com fibras brancas na borda do
  rasgo e sombra, revelando o vídeo ao vivo.
- **Quando usar:** encerramento, "rasgar o roteiro", "jogar fora", sair de uma tela cheia
  para o vídeo. Combina com qualquer tela cheia antes (não só jornal).
- **Precisa de:** a tela cheia anterior (aqui, o Press front) refeita a cada quadro.
- **Como aplicar:**
  1. Entra 4 quadros depois do início de "tear".
  2. Linha de rasgo: caminho aleatório vertical a partir de x ≈ 520 (65 pontos, desvio de
     9 px).
  3. Fibras: faixa branca de 6 a 10 px ao longo do rasgo, nas duas metades.
  4. Em 9 quadros: a esquerda anda até −1400 px; a direita até +1500 px girando até 40°
     em volta do canto superior direito. A partir do quadro 4, borrão horizontal.
  5. Sombra borrada das metades sobre o vídeo (35%). O painel lateral volta no quadro 4.
- **Adapte:** a posição do rasgo, a direção.
- **Som:** papel rasgando, 0,35 s, **depois** da palavra e baixo (−20 dB), senão cobre a
  palavra "tear". A trilha cai até o fim.
- **Cuidado:** o rasgo com som alto em cima da palavra faz a legenda automática ouvir
  outra coisa.
- **Exemplo:** [`examples/20-paper-tear.mp4`](examples/20-paper-tear.mp4)

---

## Aplicando em outro vídeo (passo a passo)

1. **Escolha de 1 a 5 efeitos** para um vídeo normal de 30 a 60 s, um para cada ideia
   forte. Use 20 só no formato "lista de efeitos".
2. **Combine o efeito com a palavra**: o efeito tem que ilustrar o que está sendo dito
   naquele segundo (Day dial em "todo dia", Banknote em "faturei", Blade slice em
   "cortei"). Sem a palavra, o efeito é enfeite.
3. **Rode a base** (`facescan.py` → `cut.py` → `analyze.py` → `track.py` → `plate.py`)
   no seu vídeo.
4. **Monte o cronograma**: para cada efeito, quadro inicial = início da palavra × 30 + 8, e
   final = início do próximo − 1 (ou +30 a +45 quadros se for só um). No `render.py`,
   troque `firsts` em `_schedule()` pelas palavras que disparam os seus efeitos.
5. **Troque textos e cores** (veja "Adapte" em cada efeito).
6. **Teste com quadros soltos**: `python render.py stills 10 20 30 ...` gera uma folha
   com os quadros escolhidos, sem renderizar tudo.
7. **Renderize, faça o som** (`audio.py`) e **normalize em −14 LUFS** (comando no
   `SKILL.md`).
8. **Confira**: retranscreva o vídeo final sem dicas. Se alguma palavra-gatilho virou outra
   coisa, o som do efeito está alto demais ou a tomada é ruim.

## Ordem que funciona (do reel)

A sequência alterna intensidade, para o olho não cansar:

| # | Efeito | Tipo | Intensidade |
| --- | --- | --- | --- |
| 02 | Live cursor | sobreposição | média |
| 03 | Clone row | sobreposição | média |
| 04 | Day dial | sobreposição | média (trilha entra) |
| 05 | Predict keys | sobreposição | baixa |
| 06 | Orbit ring | sobreposição | baixa |
| 07 | Code body | sobreposição | alta |
| 08 | Post wall | sobreposição | baixa |
| 09 | Letter dive | tela cheia | alta |
| 10 | Comment drop (CTA) | sobreposição | baixa (trilha some) |
| 11 | Layer explode | tela cheia | alta (trilha volta) |
| 12 | Sketch words | sobreposição | média |
| 13 | Blade slice | sobreposição | alta |
| 14 | Head stack | sobreposição | média |
| 15 | Rack focus | sobreposição | baixa (respiro) |
| 16 | Banknote | tela cheia | alta |
| 17 | Impact frame | tela cheia | máxima (pico) |
| 18 | Dolly zoom | sobreposição | alta |
| 19 | Press front | tela cheia | alta |
| 20 | Paper tear | tela cheia → vídeo | encerramento |

O CTA fica no meio (~11 s), quando quem chegou até ali já decidiu ficar, e a trilha some
para ele ser ouvido.
