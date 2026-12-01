# dublagem-gemini

Skill para agentes de IA (Claude Code e compatíveis) que **dubla e narra vídeos com as vozes do Gemini**, usando a **sua** chave da API do Google.

O agente conduz o processo como um diretor de dublagem:

1. pergunta sobre o vídeo, o público, o idioma e os personagens;
2. ajuda a escrever ou organizar o roteiro (uma fala por linha);
3. sugere vozes para cada personagem e gera uma **prévia** da mesma frase em várias vozes, para você escolher de ouvido;
4. gera todas as falas do roteiro;
5. **confere por transcrição** se cada fala saiu no idioma e no sotaque certos e sem palavras trocadas;
6. entrega um MP3 com o elenco em sequência e, se você quiser, os áudios padronizados (volume, duração e sincronia da boca) para Remotion, CapCut, Premiere etc.

Foi criada e testada na produção de um vídeo de treinamento em português do Brasil, com narrador e seis personagens.

## Requisitos
- Python 3.10 ou mais recente
- `pip install -r dublagem-gemini/requirements.txt`
- ffmpeg (só para juntar e preparar os áudios): https://ffmpeg.org/download.html
- Uma chave da API do Gemini, **sua**: crie de graça em https://aistudio.google.com/apikey

## Instalação

Copie a pasta `dublagem-gemini/` para a pasta de skills do seu agente. No Claude Code:

```bash
# só para você (todos os projetos)
cp -r dublagem-gemini ~/.claude/skills/
# ou só para um projeto
cp -r dublagem-gemini <seu-projeto>/.claude/skills/
```

Depois é só pedir, por exemplo: *"quero narrar o meu vídeo de apresentação com vozes de IA"*.

## Sua chave de API

Crie um arquivo `.env` na pasta do seu projeto:

```
GEMINI_API_KEY=sua_chave_aqui
```

- Os scripts também aceitam `GOOGLE_API_KEY`, uma variável de ambiente ou `--env caminho/.env`.
- **Nunca** faça commit do `.env`; o `.gitignore` deste repositório já o ignora.
- Os scripts nunca imprimem nem gravam a chave.
- O uso consome a cota da **sua** conta. No plano gratuito, ela é limitada por minuto e por dia: se aparecer o erro 429, espere e rode de novo só as falas que faltaram.

## Formas de usar

### 1. Conversando com o agente (recomendado)
Com a skill instalada, peça em linguagem natural. Exemplos:

- *"Quero narrar o vídeo de apresentação do meu sistema, uns 90 segundos, com um narrador e três personagens."*
- *"Tenho este roteiro em `roteiro.md`, dubla ele com vozes diferentes para cada personagem."*
- *"Preciso de uma locução animada para um Reels de 30 segundos da minha loja."*
- *"Gera uma prévia de vozes masculinas calmas para um narrador de tutorial."*

O agente vai:
1. perguntar o que falta (público, idioma, personagens, tom);
2. mostrar o roteiro, uma fala por linha, para você aprovar;
3. pedir que você configure a **sua** chave no `.env`;
4. gerar a prévia de vozes e perguntar qual você prefere para cada personagem;
5. gerar todas as falas, conferir e entregar.

Você aprova cada etapa: nada de vozes ou textos escolhidos sem você ouvir e confirmar.

### 2. Direto pelos scripts (sem agente)

```bash
cd meu-video
python <skill>/scripts/dublar.py testar
python <skill>/scripts/dublar.py previa --vozes Charon,Orus,Kore,Puck --texto "Uma frase do roteiro."
python <skill>/scripts/dublar.py elenco --roteiro elenco.tsv --saida falas/
python <skill>/scripts/conferir.py --roteiro elenco.tsv --pasta falas/
python <skill>/scripts/preparar_audio.py juntar --roteiro elenco.tsv --pasta falas/ --saida elenco.mp3
```

Cada script mostra a ajuda completa com `--help`.

### 3. Em vídeos feitos com código (Remotion e similares)
`preparar_audio.py preparar` gera:
- os áudios com volume igual;
- `duracoes.json`, para o tempo de cada cena sair da fala real;
- `envelopes.json`, com o volume quadro a quadro, para animar a boca dos personagens em sincronia com a voz.

O formato do roteiro está em [`dublagem-gemini/exemplo/elenco.tsv`](dublagem-gemini/exemplo/elenco.tsv) (id, voz e texto, separados por TAB). A lista de vozes fica em [`dublagem-gemini/references/vozes.md`](dublagem-gemini/references/vozes.md).

## Lições que a skill já aplica
- A geração de fala exige a versão `v1beta` da API.
- O modelo lê o texto **ao pé da letra**: instruções como "fale animado" vão parar no áudio. Mande só a fala.
- Modelos diferentes mudam o timbre da mesma voz. Por isso, o script não troca de modelo sem você permitir, e registra qual modelo gerou cada fala.
- Transcrever cada fala pega sotaque errado e palavras trocadas antes de você montar o vídeo.

## Termos de uso
O áudio gerado segue os termos da API do Gemini da sua conta Google. Leia esses termos antes de usar o áudio em material comercial.

## Créditos
- **Criação:** Lucas Izaias, Engenheiro de Software ([@LucasIzaiaas](https://github.com/LucasIzaiaas)).
- **Desenvolvido com:** [Claude Code](https://claude.com/claude-code), a partir do processo real de dublagem de um vídeo de treinamento.
- **Vozes:** [Gemini TTS](https://ai.google.dev/gemini-api/docs/speech-generation), do Google. Os nomes e as descrições das vozes vêm da documentação oficial.

Encontrou um problema ou tem uma ideia? Abra uma *issue*. Contribuições são bem-vindas.

## Licença
MIT. Veja [LICENSE](LICENSE).
