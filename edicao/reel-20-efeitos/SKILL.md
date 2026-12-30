---
name: reel-20-efeitos
description: Edita um vídeo de fala para a câmera no formato "20 efeitos de vídeo em 20 segundos" - a pessoa lê 20 nomes de efeitos e cada nome dispara o seu efeito na hora em que é falado (Live cursor, Clone row, Day dial, Predict keys, Orbit ring, Code body, Post wall, Letter dive, Comment drop, Layer explode, Sketch words, Blade slice, Head stack, Rack focus, Banknote, Impact frame, Dolly zoom, Press front, Paper tear), com uma lista lateral que avança a cada nome, CTA de comentário, efeitos sonoros e trilha sintetizados. Use quando pedirem esse reel, um "reel de efeitos", ou qualquer um desses efeitos pelo nome ("faça o efeito banknote / paper tear / day dial").
---

# Reel "20 efeitos em 20 segundos"

Um Reel 1080x1920, 30 fps, de uns 24 s. A pessoa fala para a câmera e lê 20 nomes de
efeitos, mais ou menos um por segundo. Cada nome dispara o próprio efeito em cima do vídeo
ao vivo, e um painel lateral ("NESTE VÍDEO") marca o efeito atual. No meio há um CTA de
comentário ("Comente EDIT").

## Arquivos

| Arquivo | O que tem |
| --- | --- |
| `effect.md` | **Comece aqui.** Os 20 efeitos em português: o que são, quando usar, como aplicar em outros vídeos, o que adaptar, som e erros comuns. |
| `examples/` | Um corte de exemplo por efeito (mp4 com som + jpg), tirado do reel final, e o reel inteiro. Veja `examples/README.md`. |
| `effects/01-running-list.md` ... `effects/20-paper-tear.md` | Uma receita por efeito: visual, linha do tempo em quadros, como construir, som, armadilhas. Cada um se sustenta sozinho. |
| `effects/00-hook-caption.md` | A legenda de gancho dos primeiros 2 s. |
| `shared.md` | Base comum: máscara da pessoa, fundo limpo, rastreio da cabeça, posicionamento dos efeitos sonoros. |
| `timeline.json` | Tempos de referência de cada efeito (quadro inicial e final, atraso em relação à palavra, curva da trilha). |
| `scripts/pipeline/` | O pipeline completo que gera o reel a partir de uma gravação (ordem abaixo). |
| `scripts/fx_stills.py`, `scripts/fx_plate_rack_dolly_blade.py` | Código de teste dos efeitos de processamento de imagem (Impact frame, gravura da cédula, meio-tom, Rack focus, Dolly zoom, Blade slice). |

Para aplicar um efeito num vídeo qualquer, leia a seção dele no `effect.md` e veja o corte em
`examples/`. Os textos das receitas em `effects/` estão em inglês; os nomes dos efeitos também, porque é assim que
eles são falados no vídeo.

## Regras de ritmo

1. **Um efeito por nome falado.** O efeito entra uns 8 quadros (0,27 s) depois do início
   da primeira palavra do nome. "Paper tear" entra 4 quadros depois de "tear".
2. **A pessoa nunca para de falar.** Todo efeito é composto sobre o vídeo ao vivo, ou sobre
   uma versão estilizada dele (meio-tom, gravura, tinta).
3. **Cortes secos** nas telas cheias (Banknote, Impact frame, Press front) e **transições
   desenhadas** no resto.
4. **Máscara da pessoa em tudo:** vários efeitos colocam algo entre a pessoa e a parede.
5. **Som em todo efeito**, mais uma trilha grave de ~81 BPM que entra no Day dial, some
   sob o CTA e chega ao pico no Impact frame e no Dolly zoom.

## Gravação

- Câmera parada, vertical, a pessoa olhando para a lente.
- Leia os 20 nomes; pode gravar cada nome várias vezes, o pipeline escolhe as tomadas.
- Grave o CTA na sua língua (ex.: "comente EDIT que eu te envio a skill").
- **Não deixe o vídeo de referência tocando alto ao fundo.** Se tocou, o
  `transcribe_front.py` separa: fica só a voz de quem olha para a câmera.

## Pipeline (`scripts/pipeline/`)

Precisa de Python 3.10 com `mediapipe`, `opencv-python`, `numpy`, `pillow`, `scipy`,
`soundfile`; `faster-whisper` (de preferência com GPU) e `ffmpeg`. Modelos do MediaPipe em
`~/.cache/fx-models/` (`selfie_multiclass.tflite` e `face_landmarker.task`).
Copie a pasta para um diretório de trabalho e rode tudo de lá, com `VIDEO=<sua gravação>`.

| Passo | Script | O que faz |
| --- | --- | --- |
| 1 | `facescan.py` | Pose do rosto (yaw) e abertura da boca em cada quadro -> `facescan.json`. |
| 2 | `transcribe_front.py` | Ilhas de fala com rosto de frente e voz alta, transcritas (inglês com os nomes como dica; português detectado sozinho) -> `front_chunks.json`. |
| 3 | você | Escolha uma tomada por nome + o CTA e escreva `segs.json` = `[[inicio, fim], ...]` em segundos, na ordem do reel. |
| 4 | `cut.py` | Corta as tomadas -> `base.mp4` (30 fps), `vo.wav`, `edit.json` (palavras com tempo no vídeo cortado). |
| 5 | `analyze.py` | Máscara da pessoa por quadro (`mattes.npy`) e caixas do rosto (`faces_raw.json`). |
| 6 | `track.py` | Caixa da cabeça por quadro -> `faces.npy`. |
| 7 | `plate.py` | Fundo limpo a partir dos momentos de frente -> `plate.png`. |
| 8 | `render.py` | Os 20 efeitos + lista + gancho + CTA. `render.py stills 20 60 ...` gera quadros de teste; sem argumentos renderiza tudo em `out/fx.mp4`. |
| 9 | `audio.py` | Efeitos sonoros e trilha sintetizados no tempo do render -> `out/mix.wav`. |

Junte e normalize (meça o volume antes: o `loudnorm` de passada única falha em clipes curtos):

```bash
I=$(ffmpeg -i out/mix.wav -af ebur128 -f null - 2>&1 | grep -A1 "Integrated loudness" | grep "I:" | awk '{print $2}')
ffmpeg -i out/fx.mp4 -i out/mix.wav -map 0:v -map 1:a -c:v copy \
  -af "volume=$(python3 -c "print(-14-($I))")dB,alimiter=limit=0.89:level=false" -c:a aac -b:a 192k -shortest final.mp4
```

### Personalizar

- **Marca:** `render.py` lê `logo.png`, `logo_white.png` e `mark.png` da pasta de trabalho.
  As cores ficam no topo (`RED`, `BLACK`, `WHITE`). Busque "Luiz Carvalho" e
  "LUIZCARVALHO.COM" no `render.py` e troque pelos seus dados.
- **Fontes:** `FONT_DIR` aponta para uma pasta com Arial, Arial Black, Consolas, Bodoni,
  Ink Free, Georgia e Segoe UI Symbol (padrão: as fontes do Windows, vistas pelo WSL).
  Em outro sistema, troque os nomes no topo do `render.py` por fontes equivalentes.
- **Textos da tela:** gancho (`HOOK`), CTA (`fx10`), cédula (`_note_plate`) e jornal
  (`_press_plate`) ficam no `render.py`, em português.
- **Números reais:** a cédula mostra quantos quadros foram gravados e o Post wall mostra
  um quadrado por segundo gravado, em vermelho os usados no reel. Troque pelos seus.

## Lições de quem já fez

- Escolha tomadas pela energia do áudio, não pelo fim das palavras do Whisper: ele erra a
  borda em até 0,3 s e corta sílabas. O Whisper também adianta o início em ~0,1 s; o
  `cut.py` ancora a primeira palavra no início real da voz.
- Retranscreva o vídeo final sem dica. Se um nome soar como outra coisa (um palavrão, por
  exemplo), troque a tomada: a legenda automática do Instagram vai ouvir igual.
- De frente, a caixa do Live cursor vai do topo da cabeça até logo abaixo do queixo.
  Desloque a pessoa sempre em pixels inteiros: deslocamento fracionado borra o rosto.
- Se a pessoa senta na frente de uma cadeira, não existe fundo limpo atrás dela: o
  `fill_behind` preenche a faixa descoberta com o entorno do próprio quadro.
