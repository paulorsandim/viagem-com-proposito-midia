# Passagem de bastão: cortes para Shorts e Reels

Canal Viagem com Propósito, versão de 05/12/2026. Complementa o arquivo "PASSAGEM - Viagem com Proposito".

Use este arquivo para produzir, publicar e acompanhar os cortes verticais de cada vídeo longo.

---

## 1. Regras que não mudam

- **Aprovação:** nada é agendado nem publicado sem o ok do Paulo. Aprovação em lote vale.
- **Exclusões:** só apagar quando ele pedir. Antes de apagar, confirmar o que vai sumir.
- **Texto:**
  - português do Brasil;
  - sem travessões;
  - sem elogio vazio;
  - frases curtas;
  - valores sempre com o mês de referência ("Valores de novembro de 2026");
  - OKX e finanças com o aviso "Cotações e taxas mudam. Não é recomendação de investimento."
- **Instagram depois da suspensão de 05/12** (apelação aprovada):
  - no máximo 1 Reel por dia;
  - nunca apagar e repostar o mesmo vídeo;
  - legendas diferentes para conteúdos parecidos;
  - nada de abrir o Instagram pela extensão do Chrome.
- **Origem:** todo corte sai do vídeo longo já publicado e sempre leva ao vídeo completo.

---

## 2. Como escolher os cortes (3 a 6 por vídeo longo)

Um bom corte responde a uma dúvida real e se sustenta sozinho, sem o vídeo longo.

**Tipos que funcionaram no canal:**
- **Dinheiro:** quanto custou, conta que mostra se vale (exemplo: "Bônus alto não é ponto barato").
- **Erro ou alerta:** o que deu errado e como evitar (exemplos: o golpe da reserva em Paris, o assento separado na TAAG). Esse tipo puxa mais views.
- **Dica prática de lugar:** onde sentar, a que horas ir, o que comprar (exemplos: Sena, Navigo).
- **Emoção do casal:** marcos e significado (exemplo: 21 anos no Arco). Funciona melhor no Instagram.

**Critérios:**
- **Duração:** de 30 a 75 s; acima de 80 s só com motivo.
- **Início:** a primeira frase já é o assunto. Nada de "Olá" nem contexto.
- **Fim:** fechar em frase completa, sem cortar no meio da fala.
- **Ritmo:** se a fala for lenta, acelerar 1,12x (`setpts=PTS/1.12` e `atempo=1.12`, multiplicando os tempos das legendas).
- **Quem aparece:** quando a fala é de uma pessoa só, manter só essa pessoa (pedido do Paulo no PM 3).

---

## 3. Layout aprovado (v2)

Detalhes completos estão no documento "padrao-cortes-reels-shorts" e no GitHub, em `ferramentas/v2`.

**Quadro de 1080 x 1920:**
- **Topo (0 a 290):** só fundo. O Instagram cobre essa faixa com o nome do perfil e o áudio.
- **Título:** tarja vermelha #A3302F, Poppins Black 60, a partir de y 300, no máximo 2 linhas.
- **Vídeo:** 4:3, 1080 x 810, de y 510 a 1320, com linha vermelha embaixo.
- **Destaques:** faixa verde-escura dentro da parte de baixo do vídeo. Ela também esconde textos que já vêm gravados no vídeo longo.
- **Legenda:** branca com contorno preto, centro em y 1395, até 720 px de largura, no máximo 2 linhas. Fica longe dos botões da direita, que começam em x 900.
- **Base (1470 a 1920):** livre. Ali entram o perfil, a legenda do post e o título do Short.
- **Card final (4,5 s):** logo + "Assista ao vídeo completo".
  - Versão IG: "link na bio".
  - Versão YT: seta para o vídeo relacionado.

**Filtro de filme:** versão sutil, em `ferramentas/v2/grade.txt`. Sem granulado, porque o Instagram transforma em borrão.

**Qualidade:**
- Intermediário: CRF 12.
- Final: x264 preset slow, CRF 17, AAC 256k, 30 fps.
- Volume normalizado em -14 LUFS.
- Teto de 100 MB por arquivo, que é o limite do GitHub.

**Proposta em teste (v3, degradê):**
- fundo em degradê, vídeo com cantos arredondados, legenda Montserrat Black Italic palavra por palavra e barra de progresso;
- script em `ferramentas/v3/render_v3.py`;
- **só usar se o Paulo aprovar.**

---

## 4. Produção, passo a passo

1. **Material:** baixar do Dropbox o vídeo FINAL publicado (pasta da série em EUROTRIP).
2. **Transcrição:** gerar com tempo por palavra (Whisper ou similar). Escolher os trechos pelo texto, não assistindo tudo.
3. **Fonte do corte (`src_<corte>.mp4`):** juntar os trechos escolhidos em um único arquivo 1920x1080.
   - Para vídeos de estúdio (PM), usar `fixed_crop`.
   - Para fontes quadradas prontas (OKX), usar `fixed_crop [0,0,1080]`.
4. **`cuts.json` da série** (exemplos em `ferramentas/series/*/cuts.json`):
   - `hook`: as 1 ou 2 linhas do título, em maiúsculas;
   - `end`: duração em segundos;
   - `subs`: lista de `[início, fim, "texto"]`, revisada à mão (nomes, valores, pontuação);
   - `callouts` + `sq_bottom: true` + `band`: destaques de valores e dicas;
   - `sq_cards`: card "DICA" com `card_pos` em `top` ou `bottom`;
   - `<corte>.shots.json`: centro horizontal de cada plano, para o recorte acompanhar a pessoa (ou `fixed_crop`).
5. **Render:** `python3 ferramentas/v2/render_v2.py <pasta_da_série> <corte>`
6. **Card final:** gerar as duas versões, uma de cada vez. Não rodar em paralelo, porque elas dividem a pasta temporária.
   - `python3 ferramentas/v2/closing_v2.py v2_<corte>.mp4 ig <saída-ig.mp4>`
   - `python3 ferramentas/v2/closing_v2.py v2_<corte>.mp4 yt <saída-yt.mp4>`
7. **Conferência visual:** antes de mostrar ao Paulo, tirar 7 quadros de cada corte e olhar:
   - nada importante acima de y 290 ou abaixo de y 1470;
   - nenhum texto do vídeo longo aparecendo sob as faixas;
   - sem marca d'água do canal na borda (recorte com x de 285 a 480);
   - rosto sem cortes;
   - legenda sem erro.
8. **Aprovação:** mandar ao Paulo os MP4 e a lista com título, data e legenda de cada um. Ajustar o que ele pedir e só depois publicar.

---

## 5. Nomes e onde guardar

- **GitHub** (paulorsandim/viagem-com-proposito-midia), pasta `reels/`:
  - `AAAA-MM-DD-<serie>-<tema>-v2-ig.mp4` e `...-v2-yt.mp4`
  - A data é a da publicação prevista.
  - É de lá que a Buffer puxa o vídeo, pela URL `https://raw.githubusercontent.com/paulorsandim/viagem-com-proposito-midia/main/reels/<arquivo>`.
  - Para trocar um vídeo já agendado, usar um nome novo e editar o post na Buffer. Não sobrescrever o arquivo antigo.
- **Dropbox:**
  - `<SÉRIE>/APROVADOS/Cortes Reels e Shorts/`
  - versões substituídas em `<SÉRIE>/DESATUALIZADOS/Cortes antigos/`.

---

## 6. Publicação

### Instagram (Reels, pela Buffer)
- **Canal:** 6b0be9b08541f09ecbe1bd75, organização 6b0be6358c20c7e32f41c2a4.
- **Post:** `create_post` com `metadata.instagram = {type: reel, shouldShareToFeed: true}`, `mode: customScheduled`, `dueAt` com fuso -03:00 e `thumbnailOffset: 1500`.
- **Fila cheia:** a Buffer aceita no máximo 10 posts agendados. O que passar disso fica como rascunho (`saveToDraft: true`). Para converter depois: `edit_post(postId, saveToDraft:false, mode:customScheduled, dueAt)`.
- **Modelo de legenda:**
  ```
  <Frase-gancho curta> <emoji>

  <2 a 4 frases com o fato, o valor e a regra prática>

  <Valores de <mês> de <ano>, se houver valor>

  <Pergunta para comentar> 👇

  🎬 <Vídeo completo / passo a passo> está no YouTube, link na bio.

  #<tema> #<tema> ... #viagememcasal #viagemcomproposito #eurotrip
  ```
  Use de 6 a 9 hashtags, sem repetir o mesmo conjunto em dias seguidos.

### YouTube Shorts (sem depender do PC no horário)
1. **Envio:** pela Buffer, canal 6b0c0ac48541f09ecbe30236, com `mode: shareNow` e `youtube {type: short, privacy: private, notifySubscribers: false, categoryId: "19", title}`.
   - **Título:** até cerca de 60 caracteres, com o tema e uma hashtag, por exemplo "Perdemos pontos por não fazer isso #milhas".
   - **Descrição:** 1 ou 2 frases + "Vídeo completo: <link do longo>" + 3 hashtags.
2. **Limite:** a Buffer aceita no máximo **3 envios ao YouTube em 24 horas corridas**, contando os privados e os agendados da própria Buffer. Conte antes de enviar.
3. **No YouTube Studio** (Chrome com a extensão do Claude, perfil logado na conta do canal):
   - abrir `studio.youtube.com/video/<ID>/edit`;
   - **Vídeo relacionado:** escolher o vídeo longo de origem;
   - **Visibilidade > Programar:**
     - clicar na data no calendário;
     - no campo da hora, selecionar o texto, digitar "20:00" e apertar Enter (clicar fora do campo grava a hora errada);
     - em Fuso horário, escolher "(GMT-0300) Horário local";
   - clicar em Concluir e depois em Salvar. A tela deve mostrar "Alterações salvas".
4. **Confirmação:** a lista de Shorts deve mostrar "Programado" na data certa.
5. **Shorts que a Buffer publica direto como públicos:** ligar o vídeo relacionado depois que sair. Hoje uma tarefa diária às 21h17 faz isso, até 18/12.

### Horários
- **Atual:** 20h todos os dias.
- **Proposta, ainda sem aprovação:**
  - cortes de segunda a sexta às 20h;
  - cortes de sábado e domingo às 11h;
  - vídeo longo no domingo às 12h.
- **Antes de decidir:** conferir no Studio (Público > "Quando seus espectadores estão no YouTube") e no Instagram (Insights > Horários mais ativos).
- **Por corte:** o mesmo corte sai no Instagram e no YouTube no mesmo dia e horário.

---

## 7. Depois de publicar

- **Relatório semanal** (skill "relatorio-semanal-canal"): compara o mesmo corte nas duas redes, visualizações por tema e se os Shorts levam gente para os vídeos longos.
- **Fonte das métricas:**
  - Shorts: confiar no YouTube Studio. A Buffer atualiza com atraso de até 1 dia.
  - Instagram: Insights do app ou a Buffer.
- **Sinal de alerta:**
  - Reel com menos de 200 views em 24 h: revisar o gancho do próximo corte do mesmo tipo;
  - Short com menos de 100 views em 24 h e retenção abaixo de 60%: o início está fraco.

---

## 8. Fila em 05/12/2026 (20h, layout v2)

**Instagram:**

| Data | Reel |
|---|---|
| 07/12 | Check-in TAAG |
| 08/12 | Comida de bordo |
| 09/12 | 21 anos (Paris) |
| 10/12 | Sena (adiado; trocar de dia se o Milão sair em 10/12) |
| 11/12 | Luanda |
| 12/12 | PM 3 |
| 13/12 | OKX |
| 15/12 | Navigo |
| 16/12 | PM 4 |
| 18/12 | Assento |

Pendências do Instagram:
- PM 2 falhou em 04/12. Reagendar para 14/12 quando abrir uma vaga na fila.
- **A Buffer precisa ser reconectada ao Instagram antes de 07/12.**

**YouTube:**
- **Pela Buffer:** check-in 07, comida 08, 21 anos 09, Luanda 11, Navigo 15, assento 18.
- **No Studio:** PM 3 12/12 (mZjjSUfuog4), OKX 13/12 (bKW3ddAzr2k), PM 4 16/12 (H4AtCyCiHT8).

**Próximos cortes:** Bernina e Milão, assim que os vídeos FINAIS estiverem no Dropbox e publicados.
