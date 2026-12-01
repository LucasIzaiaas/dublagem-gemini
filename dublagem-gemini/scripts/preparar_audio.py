"""Prepara as falas para ouvir ou editar. Precisa do ffmpeg no PATH.

  juntar    --roteiro elenco.tsv --pasta falas/ --saida elenco_completo.mp3 [--pausa 0.7]
            junta as falas na ordem do roteiro, com uma pausa entre elas, para ouvir o elenco inteiro

  preparar  --roteiro elenco.tsv --pasta falas/ --saida public/audio/ [--lufs -16]
            [--json duracoes.json] [--envelopes envelopes.json --fps 30]
            tira o silêncio das pontas, iguala o volume, grava as durações e, se pedido,
            o volume quadro a quadro (para animar a boca dos personagens)
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from dublar import ler_roteiro  # noqa: E402


def ffmpeg(*args: str) -> None:
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg não encontrado. Instale: https://ffmpeg.org/download.html")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


def juntar(a) -> None:
    linhas = ler_roteiro(Path(a.roteiro))
    with tempfile.TemporaryDirectory() as tmp:
        pausa = Path(tmp) / "pausa.wav"
        ffmpeg("-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", str(a.pausa), str(pausa))
        lista = Path(tmp) / "lista.txt"
        partes = []
        for ident, _, _ in linhas:
            arq = (Path(a.pasta) / f"{ident}.wav").resolve()
            if not arq.exists():
                sys.exit(f"falta {arq}")
            # normaliza para o mesmo formato antes de concatenar
            norm = Path(tmp) / f"{ident}.wav"
            ffmpeg("-i", str(arq), "-ar", "24000", "-ac", "1", str(norm))
            partes += [f"file '{norm.as_posix()}'", f"file '{pausa.as_posix()}'"]
        lista.write_text("\n".join(partes), encoding="utf-8")
        ffmpeg("-f", "concat", "-safe", "0", "-i", str(lista), "-b:a", "160k", a.saida)
    print(f"ok: {a.saida}")


def preparar(a) -> None:
    filtro = ("silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
              "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
              f"loudnorm=I={a.lufs}:TP=-1.5:LRA=11")
    saida = Path(a.saida)
    saida.mkdir(parents=True, exist_ok=True)
    duracoes, envelopes = {}, {}
    for ident, voz, texto in ler_roteiro(Path(a.roteiro)):
        destino = saida / f"{ident}.wav"
        ffmpeg("-i", str(Path(a.pasta) / f"{ident}.wav"), "-af", filtro, "-ar", "48000", "-ac", "1", str(destino))
        with wave.open(str(destino)) as w:
            taxa, quadros = w.getframerate(), w.readframes(w.getnframes())
        duracoes[ident] = {"arquivo": destino.as_posix(), "voz": voz, "texto": texto,
                           "duracao": round(len(quadros) / 2 / taxa, 3)}
        if a.envelopes:
            import array
            import math
            amostras = array.array("h", quadros)
            passo = taxa // a.fps
            rms = [math.sqrt(sum(x * x for x in amostras[i:i + passo]) / max(1, len(amostras[i:i + passo]))) / 32768
                   for i in range(0, len(amostras), passo)]
            teto = sorted(rms)[int(len(rms) * 0.95)] or 1
            envelopes[ident] = [round(min(1.0, r / teto), 2) for r in rms]
        print(f"{ident}: {duracoes[ident]['duracao']} s")
    if a.json:
        Path(a.json).write_text(json.dumps(duracoes, ensure_ascii=False, indent=1), encoding="utf-8")
    if a.envelopes:
        Path(a.envelopes).write_text(json.dumps(envelopes), encoding="utf-8")
    print(f"total: {sum(d['duracao'] for d in duracoes.values()):.1f} s")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("comando", choices=["juntar", "preparar"])
    ap.add_argument("--roteiro", required=True)
    ap.add_argument("--pasta", required=True)
    ap.add_argument("--saida", required=True)
    ap.add_argument("--pausa", type=float, default=0.7)
    ap.add_argument("--lufs", type=float, default=-16)
    ap.add_argument("--json")
    ap.add_argument("--envelopes")
    ap.add_argument("--fps", type=int, default=30)
    a = ap.parse_args()
    juntar(a) if a.comando == "juntar" else preparar(a)


if __name__ == "__main__":
    main()
