---
name: dublagem-gemini
description: Dublagem e narração de vídeos com as vozes da API do Gemini (TTS), em Python, usando a chave de API da própria pessoa. Entrevista a pessoa sobre o vídeo e os personagens, sugere um elenco de vozes, gera uma prévia comparando vozes para ela escolher, gera todas as falas do roteiro, confere por transcrição que saíram no idioma e sotaque certos, e prepara os áudios para edição (Remotion, CapCut, Premiere). Use sempre que a pessoa quiser narrar, dublar, locutar ou dar voz a um vídeo, animação, Reels, tutorial, apresentação ou personagens, gerar falas a partir de um roteiro, escolher vozes, "colocar áudio no vídeo", ou mencionar Gemini TTS, text-to-speech, voz de IA ou locução, mesmo que não diga "dublagem".
---

# Dublagem com Gemini TTS

Esta skill transforma um roteiro em falas prontas para o vídeo: cada personagem com uma voz, tudo no idioma e sotaque certos, conferido antes de entregar. A pessoa usa a **própria** chave da API do Gemini. Ela decide as vozes, e você conduz o processo.

O fluxo tem seis etapas. Não pule a prévia nem a conferência: são elas que evitam que a pessoa só descubra, já com o vídeo montado, que a voz ficou com sotaque estrangeiro ou leu uma instrução em voz alta.

1. Entender o vídeo e o roteiro
2. Configurar a chave de API da pessoa
3. Montar o elenco e gerar a prévia de vozes
4. Gerar todas as falas
5. Conferir por transcrição
6. Entregar (e, se for o caso, preparar para o editor)

Os scripts ficam em `scripts/` (Python 3.10+). Instale as dependências uma vez: `pip install -r <pasta-da-skill>/requirements.txt`. O ffmpeg só é necessário na etapa 6.

## 1. Entender o vídeo e o roteiro

Antes de falar de vozes, entenda para que serve o vídeo, porque isso decide o tom de tudo. Um tutorial interno pede calma e clareza; um Reels pede energia. Descubra, perguntando só o que a conversa ainda não respondeu:

- **Para quem é e onde vai passar** (treinamento, apresentação a clientes, redes sociais, YouTube).
- **Idioma e sotaque.** Em português, confirme se é o do Brasil. O padrão desta skill é pt-BR.
- **Quem fala:** só um narrador, ou personagens? Quantos? Cada personagem tem nome, função, idade aparente e jeito de ser?
- **O roteiro:** já existe? Se existir, leia. Se não existir, ajude a escrever, e combine a duração. Em pt-BR, conte cerca de 2,3 palavras por segundo (90 s ≈ 200 palavras).

Faça uma pergunta de cada vez, ou agrupe poucas perguntas com opções, se a sua ferramenta de perguntas permitir. Não presuma nome de personagem, função ou fala: pergunte.

Ao final, monte o roteiro no formato que os scripts usam, um arquivo `elenco.tsv` (separado por TAB, uma fala por linha, na ordem do vídeo):

```
01_narrador_abertura	Charon	Todo dia chegam caminhões na empresa.
02_portaria	Orus	Sou da Portaria. Quando o caminhão chega, eu registro tudo.
```

A coluna 1 é o nome do arquivo (comece com um número, para manter a ordem), a 2 é a voz (preencha na etapa 3) e a 3 é o texto falado. Mostre o roteiro à pessoa e peça aprovação antes de gerar o áudio.

**Como escrever o texto** (o modelo lê ao pé da letra):
- Escreva só o que deve ser falado. Nada de "(fala animada)", "Narrador:" ou instruções de tom: o modelo **lê isso em voz alta**.
- Pausas e sons curtos podem ir entre sinais de menor e maior, como `<short pause>`, `<sigh>` e `<laugh>` (recurso descrito na documentação do Google; teste antes de usar no vídeo todo).
- Escreva números, siglas e nomes do jeito que devem soar, se houver dúvida ("dezoito mil e quatrocentos quilos"). Siglas comuns, como ALM, XML e NF, costumam sair bem; confira na etapa 5.
- Frases curtas soam mais naturais e facilitam a legenda.

## 2. Configurar a chave de API da pessoa

A dublagem usa a chave da API do Gemini **da própria pessoa**, que é quem paga ou consome a cota dela. Nunca use outra chave que você encontrar na máquina, a não ser que a pessoa diga para usar aquela.

1. Pergunte se a pessoa já tem uma chave. Se não tiver, explique que ela cria de graça em https://aistudio.google.com/apikey (com a conta Google dela). Quem cria a chave e quem a cola no arquivo é **a pessoa**; você só explica o caminho. Se ela pedir que você faça isso no navegador, peça a confirmação dela antes de criar qualquer chave.
2. A chave fica num arquivo `.env`, na pasta do projeto dela:
   ```
   GEMINI_API_KEY=cole_a_chave_aqui
   ```
   Os scripts procuram `GEMINI_API_KEY` ou `GOOGLE_API_KEY`: primeiro nas variáveis de ambiente, depois no `.env` da pasta atual, ou no arquivo indicado em `--env`.
3. Garanta que o `.env` esteja no `.gitignore` antes de qualquer commit. Nunca imprima, registre ou repita a chave na conversa. Se a pessoa colar a chave no chat, não a repita, e sugira que ela gere uma nova depois, já que a conversa ficou com uma cópia.
4. Teste a conexão: `python scripts/dublar.py testar`. O comando gera uma frase curta e informa qual modelo respondeu.

## 3. Montar o elenco e gerar a prévia de vozes

Leia `references/vozes.md`, que traz as 30 vozes prontas do Gemini com o estilo de cada uma e as que já foram testadas em pt-BR. Para cada personagem, sugira de 2 a 4 vozes que combinem com o que a pessoa descreveu (idade, energia, função) e explique o porquê em poucas palavras.

Então gere a **prévia**: a mesma frase do roteiro em todas as vozes candidatas, para a pessoa comparar de ouvido.

```bash
python scripts/dublar.py previa --vozes Charon,Orus,Puck,Kore,Aoede,Leda \
  --texto "Uma frase real do roteiro, de 8 a 12 segundos." --saida previa/
```

A prévia sai em `previa/<Voz>.wav`. Entregue os arquivos para a pessoa ouvir (envie os arquivos, se a sua interface permitir) e pergunte qual voz fica para cada personagem. Comece pelo narrador, que é a voz que mais aparece. Repita a prévia para um personagem se nenhuma candidata agradar.

Dicas de elenco:
- Vozes diferentes para personagens que conversam entre si; o ouvinte precisa distinguir quem fala.
- Mantenha uma mistura de vozes graves e agudas, e de energias diferentes.
- O nome da voz não diz o gênero; confie na prévia, não no nome.

Preencha a coluna de voz do `elenco.tsv` com as escolhas e mostre o elenco final.

## 4. Gerar todas as falas

```bash
python scripts/dublar.py elenco --roteiro elenco.tsv --saida falas/
```

Cada linha vira `falas/<nome>.wav`. O script grava em `falas/manifesto.json` qual modelo gerou cada fala. Para regerar só algumas falas: `--apenas 03_fiscal,05_contabil`.

**Cota e consistência de timbre.** No plano gratuito, a cota do modelo principal acaba rápido (erro 429). O script espera e tenta de novo. Por padrão, ele **não** cai em outro modelo, porque modelos diferentes mudam o timbre da mesma voz, e um personagem com dois timbres no mesmo vídeo fica estranho. Se a cota acabar:
- espere (a cota por minuto volta logo; a diária volta no dia seguinte) e rode de novo com `--apenas` só para as que faltaram; ou
- com o acordo da pessoa, use `--permitir-reserva` e, depois, refaça no modelo principal as falas que saíram no reserva (o manifesto mostra quais).

## 5. Conferir por transcrição

Ouvir tudo é o ideal, mas a transcrição pega rápido os erros mais comuns: idioma errado, sotaque estrangeiro, palavra trocada, instrução lida em voz alta.

```bash
python scripts/conferir.py --roteiro elenco.tsv --pasta falas/
```

Para cada fala, o script transcreve o áudio com um modelo do Gemini, compara com o texto esperado e pergunta o idioma e o sotaque. Ele respeita o limite de pedidos por minuto do plano gratuito. Leia o relatório (`falas/conferencia.json`) e:
- se uma fala tem similaridade baixa, ouça antes de regerar; às vezes é o transcritor que errou (ele pode ouvir "uns" onde não há). Na dúvida, transcreva de novo;
- se o sotaque não é o pedido, regere a fala; se o problema persistir, troque a voz daquele personagem;
- só diga à pessoa que as falas estão conferidas depois de ler o relatório.

## 6. Entregar

Junte as falas na ordem do vídeo num único MP3, para a pessoa ouvir o elenco em sequência:

```bash
python scripts/preparar_audio.py juntar --roteiro elenco.tsv --pasta falas/ --saida elenco_completo.mp3
```

Se o vídeo for montado em código (por exemplo, no Remotion) ou se a pessoa quiser os áudios padronizados para o editor:

```bash
python scripts/preparar_audio.py preparar --roteiro elenco.tsv --pasta falas/ --saida public/audio/ \
  --json duracoes.json --envelopes envelopes.json --fps 30
```

Esse comando:
- tira o silêncio do começo e do fim;
- iguala o volume de todas as falas (−16 LUFS);
- grava a duração de cada uma em `duracoes.json`, para o tempo das cenas sair da fala real;
- com `--envelopes`, grava o volume quadro a quadro, que serve para animar a boca dos personagens em sincronia.

No vídeo final, deixe a trilha baixa enquanto alguém fala, e entregue o volume geral perto de −15 LUFS.

## Problemas conhecidos (aprendidos na prática)

| Sintoma | Causa | O que fazer |
|---|---|---|
| Erro 400 `Unknown name "speechConfig"` | O cliente usou a versão `v1` da API | Os scripts já usam `v1beta` |
| A voz lê "Leia em português…" | Instrução de estilo junto com o texto | Mande só a fala; o modelo 3.8 lê o texto ao pé da letra |
| 429 `RESOURCE_EXHAUSTED` | Cota do plano gratuito | Espere e rode de novo com `--apenas`; veja a etapa 4 |
| O mesmo personagem muda de timbre | Falas geradas em modelos diferentes | Regere no mesmo modelo (veja o manifesto) |
| `models.list()` não mostra os modelos de TTS | Comportamento da API | Use os nomes de `references/vozes.md` |
| Sotaque de Portugal ou estrangeiro | Texto ambíguo ou voz pouco adequada | Regere; se continuar, troque a voz e confira na etapa 5 |
