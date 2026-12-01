"""Gera falas com o Gemini TTS usando a chave de API da própria pessoa.

Comandos:
  testar                                   gera uma frase curta e mostra qual modelo respondeu
  previa  --vozes A,B,C --texto "..." [--saida previa/]
  elenco  --roteiro elenco.tsv [--saida falas/] [--apenas id1,id2] [--permitir-reserva]
  fala    --voz Charon --texto "..." --arquivo saida.wav

Opções gerais: --env caminho/.env   --modelo gemini-3.8-flash-tts   --reserva gemini-2.5-flash-preview-tts   --idioma pt-BR

A chave vem de GEMINI_API_KEY ou GOOGLE_API_KEY (variável de ambiente, .env da pasta atual ou --env).
Ela nunca é impressa nem gravada pelos scripts.

O roteiro (elenco.tsv) tem uma fala por linha, separada por TAB:  id <TAB> voz <TAB> texto
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import wave
from pathlib import Path

MODELO_PADRAO = "gemini-3.8-flash-tts"
RESERVA_PADRAO = "gemini-2.5-flash-preview-tts"


def carregar_chave(env: str | None) -> str:
    """Procura a chave sem nunca imprimi-la: variável de ambiente, depois .env."""
    for nome in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
        if os.environ.get(nome):
            return os.environ[nome]
    caminhos = [Path(env)] if env else [Path.cwd() / ".env"]
    for caminho in caminhos:
        if caminho.is_file():
            for linha in caminho.read_text(encoding="utf-8").splitlines():
                m = re.match(r"\s*(GEMINI_API_KEY|GOOGLE_API_KEY)\s*=\s*['\"]?([^'\"\s#]+)", linha)
                if m:
                    return m.group(2)
    sys.exit("Chave não encontrada. Crie a sua em https://aistudio.google.com/apikey e coloque "
             "GEMINI_API_KEY=... no arquivo .env da pasta do projeto (ou passe --env caminho/.env).")


def cliente(env: str | None):
    try:
        from google import genai
        from google.genai import types
    except ImportError:
        sys.exit("Falta a biblioteca: pip install google-genai")
    # A geração de fala só existe na v1beta; na v1 a API recusa o campo speechConfig.
    return genai.Client(api_key=carregar_chave(env), http_options=types.HttpOptions(api_version="v1beta")), types


def salvar_wav(destino: Path, dados: bytes, mime: str | None) -> None:
    """A API devolve WAV completo ou PCM cru (16 bits, mono, 24 kHz); grava sempre como WAV."""
    destino.parent.mkdir(parents=True, exist_ok=True)
    if dados[:4] == b"RIFF":
        destino.write_bytes(dados)
        return
    taxa = 24000
    if mime and "rate=" in mime:
        taxa = int(mime.split("rate=")[1].split(";")[0])
    with wave.open(str(destino), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(taxa)
        w.writeframes(dados)


def espera_sugerida(erro: Exception, padrao: float) -> float:
    m = re.search(r"retry in ([\d.]+)s", str(erro)) or re.search(r"retryDelay['\"]?:\s*['\"]?(\d+)", str(erro))
    return float(m.group(1)) + 1 if m else padrao


def gerar(c, types, voz: str, texto: str, destino: Path, modelo: str, reserva: str | None,
          tentativas: int = 4, idioma: str | None = None) -> str:
    """Gera uma fala. Insiste no modelo principal (esperando a cota) antes de usar o reserva, se permitido."""
    ultimo = None
    fila = [modelo] * tentativas + ([reserva] if reserva else [])
    for i, m in enumerate(fila):
        try:
            r = c.models.generate_content(
                model=m,
                contents=texto,  # só a fala: o modelo lê o texto ao pé da letra
                config=types.GenerateContentConfig(
                    response_modalities=["AUDIO"],
                    speech_config=types.SpeechConfig(
                        **({"language_code": idioma} if idioma else {}),
                        voice_config=types.VoiceConfig(
                            prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=voz))),
                ),
            )
            for parte in r.candidates[0].content.parts:
                if parte.inline_data:
                    salvar_wav(destino, parte.inline_data.data, parte.inline_data.mime_type)
                    return m
            ultimo = RuntimeError("a resposta veio sem áudio")
        except Exception as e:  # noqa: BLE001 - mostramos o erro da API para a pessoa decidir
            ultimo = e
            texto_erro = str(e)
            if "429" in texto_erro or "RESOURCE_EXHAUSTED" in texto_erro:
                if i + 1 < len(fila) and fila[i + 1] == modelo:
                    pausa = min(espera_sugerida(e, 20 * (i + 1)), 90)
                    print(f"  cota atingida; esperando {pausa:.0f} s…", file=sys.stderr)
                    time.sleep(pausa)
                continue
            if "404" in texto_erro or "not found" in texto_erro.lower():
                continue  # modelo indisponível para esta conta: tenta o próximo
            raise
    raise RuntimeError(f"não foi possível gerar a fala: {str(ultimo)[:300]}")


def duracao(caminho: Path) -> float:
    with wave.open(str(caminho)) as w:
        return w.getnframes() / w.getframerate()


def ler_roteiro(caminho: Path) -> list[tuple[str, str, str]]:
    linhas = []
    for n, linha in enumerate(caminho.read_text(encoding="utf-8").splitlines(), 1):
        if not linha.strip() or linha.startswith("#"):
            continue
        partes = linha.split("\t")
        if len(partes) != 3 or not all(p.strip() for p in partes):
            sys.exit(f"{caminho}:{n}: use 3 colunas separadas por TAB (id, voz, texto)")
        linhas.append(tuple(p.strip() for p in partes))
    return linhas


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("comando", choices=["testar", "previa", "elenco", "fala"])
    ap.add_argument("--env")
    ap.add_argument("--modelo", default=MODELO_PADRAO)
    ap.add_argument("--reserva", default=RESERVA_PADRAO)
    ap.add_argument("--idioma", help="código de idioma, ex.: pt-BR (opcional; o modelo também detecta pelo texto)")
    ap.add_argument("--permitir-reserva", action="store_true",
                    help="usa o modelo reserva quando a cota do principal acabar (pode mudar o timbre)")
    ap.add_argument("--vozes")
    ap.add_argument("--voz")
    ap.add_argument("--texto")
    ap.add_argument("--arquivo")
    ap.add_argument("--roteiro")
    ap.add_argument("--saida")
    ap.add_argument("--apenas", help="ids separados por vírgula, para regerar só essas falas")
    a = ap.parse_args()

    c, types = cliente(a.env)
    reserva = a.reserva if a.permitir_reserva else None

    if a.comando == "testar":
        destino = Path(a.saida or ".") / "teste_conexao.wav"
        m = gerar(c, types, a.voz or "Charon", a.texto or "Teste de voz. Um, dois, três.", destino, a.modelo, reserva, idioma=a.idioma)
        print(f"ok: {destino} ({duracao(destino):.1f} s, modelo {m})")

    elif a.comando == "previa":
        if not (a.vozes and a.texto):
            sys.exit("use --vozes A,B,C e --texto \"frase do roteiro\"")
        pasta = Path(a.saida or "previa")
        for voz in [v.strip() for v in a.vozes.split(",") if v.strip()]:
            destino = pasta / f"{voz}.wav"
            try:
                m = gerar(c, types, voz, a.texto, destino, a.modelo, reserva, idioma=a.idioma)
                print(f"{voz}: {destino} ({duracao(destino):.1f} s, modelo {m})")
            except Exception as e:  # noqa: BLE001
                print(f"{voz}: FALHOU -> {str(e)[:200]}")

    elif a.comando == "fala":
        if not (a.voz and a.texto and a.arquivo):
            sys.exit("use --voz, --texto e --arquivo")
        m = gerar(c, types, a.voz, a.texto, Path(a.arquivo), a.modelo, reserva, idioma=a.idioma)
        print(f"ok: {a.arquivo} ({duracao(Path(a.arquivo)):.1f} s, modelo {m})")

    elif a.comando == "elenco":
        if not a.roteiro:
            sys.exit("use --roteiro elenco.tsv")
        pasta = Path(a.saida or "falas")
        pasta.mkdir(parents=True, exist_ok=True)
        manifesto_arq = pasta / "manifesto.json"
        manifesto = json.loads(manifesto_arq.read_text(encoding="utf-8")) if manifesto_arq.exists() else {}
        apenas = {x.strip() for x in a.apenas.split(",")} if a.apenas else None
        falhas = []
        for ident, voz, texto in ler_roteiro(Path(a.roteiro)):
            if apenas and ident not in apenas:
                continue
            destino = pasta / f"{ident}.wav"
            try:
                m = gerar(c, types, voz, texto, destino, a.modelo, reserva, idioma=a.idioma)
                manifesto[ident] = {"voz": voz, "modelo": m, "duracao": round(duracao(destino), 3), "texto": texto}
                aviso = "  <- modelo reserva: refaça no principal depois" if m != a.modelo else ""
                print(f"{ident} ({voz}): {manifesto[ident]['duracao']} s, {m}{aviso}")
            except Exception as e:  # noqa: BLE001
                falhas.append(ident)
                print(f"{ident} ({voz}): FALHOU -> {str(e)[:200]}")
            manifesto_arq.write_text(json.dumps(manifesto, ensure_ascii=False, indent=1), encoding="utf-8")
        modelos = {v["modelo"] for v in manifesto.values()}
        if len(modelos) > 1:
            print(f"\natenção: as falas usam modelos diferentes ({', '.join(sorted(modelos))}); o timbre pode variar.")
        if falhas:
            print(f"\nfaltaram: {','.join(falhas)}  (rode de novo com --apenas {','.join(falhas)})")
            sys.exit(1)


if __name__ == "__main__":
    main()
