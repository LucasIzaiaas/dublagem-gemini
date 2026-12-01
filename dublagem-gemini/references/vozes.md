# Vozes prontas do Gemini TTS

Fonte: documentação oficial (https://ai.google.dev/gemini-api/docs/speech-generation, consultada em dezembro de 2026). O Google descreve cada voz com uma palavra; o gênero e a idade **não** são informados, por isso a prévia de ouvido (etapa 3) é obrigatória antes de escolher.

## Modelos
- `gemini-3.8-flash-tts`: o principal; lê o texto ao pé da letra.
- `gemini-3.8-flash-lite-tts`: mais leve.
- Antigos (preview): `gemini-3.1-flash-tts-preview`, `gemini-2.5-pro-preview-tts`. O `gemini-2.5-flash-preview-tts` também respondeu nos nossos testes e é o reserva padrão dos scripts.
- A API detecta o idioma pelo texto. Na lista oficial de idiomas aparece "Portuguese", sem separar Brasil e Portugal. Nos nossos testes, textos escritos em português do Brasil saíram com sotaque brasileiro.

## As 30 vozes

| Voz | Estilo (Google) | Bom para |
|---|---|---|
| Zephyr | Bright (vibrante) | chamadas animadas, publicidade |
| Puck | Upbeat (animada) | personagem jovem e simpático |
| Charon | Informative (informativa) | narrador de tutorial ou institucional |
| Kore | Firm (firme) | personagem segura, profissional |
| Fenrir | Excitable (empolgada) | personagem enérgico, ação |
| Leda | Youthful (jovem) | personagem jovem |
| Orus | Firm (firme) | personagem seguro, liderança |
| Aoede | Breezy (leve) | tom descontraído |
| Callirrhoe | Easy-going (tranquila) | conversa casual |
| Autonoe | Bright (vibrante) | apresentação animada |
| Enceladus | Breathy (soprada) | tom íntimo, suave |
| Iapetus | Clear (clara) | instruções, explicações |
| Umbriel | Easy-going (tranquila) | narração casual |
| Algieba | Smooth (suave) | narração calma |
| Despina | Smooth (suave) | narração calma |
| Erinome | Clear (clara) | instruções |
| Algenib | Gravelly (rouca) | personagem marcante, mais velho |
| Rasalgethi | Informative (informativa) | narrador, documentário |
| Laomedeia | Upbeat (animada) | personagem alegre |
| Achernar | Soft (macia) | tom acolhedor |
| Alnilam | Firm (firme) | autoridade |
| Schedar | Even (equilibrada) | narração neutra |
| Gacrux | Mature (madura) | personagem experiente |
| Pulcherrima | Forward (direta) | chamadas para ação |
| Achird | Friendly (amigável) | atendimento, boas-vindas |
| Zubenelgenubi | Casual (casual) | conversa informal |
| Vindemiatrix | Gentle (gentil) | tom carinhoso |
| Sadachbia | Lively (viva) | personagem animado |
| Sadaltager | Knowledgeable (sábia) | especialista, professor |
| Sulafat | Warm (calorosa) | narração acolhedora |

A coluna "Bom para" é sugestão, não regra: ouça a prévia.

## Testadas em português do Brasil
Testadas em dezembro de 2026, num vídeo de treinamento sobre o recebimento de materiais. As 9 falas foram transcritas e saíram em português com sotaque brasileiro.

| Voz | Papel no teste | Observação |
|---|---|---|
| Charon | narrador | escolhida como a melhor narração (clara, calma) |
| Orus | porteiro | voz masculina firme |
| Kore | fiscal | voz feminina firme |
| Puck | comprador | voz masculina animada |
| Leda | contábil | voz feminina jovem |
| Fenrir | almoxarife | voz masculina enérgica |
| Aoede | qualidade | voz feminina leve |
