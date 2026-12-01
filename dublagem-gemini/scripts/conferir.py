"""Confere as falas geradas: transcreve cada áudio com um modelo do Gemini, compara com o texto do roteiro
e pergunta o idioma e o sotaque. Grava o relatório em <pasta>/conferencia.json.

Uso: python conferir.py --roteiro elenco.tsv --pasta falas/ [--sotaque "português do Brasil"]
     [--apenas id1,id2] [--modelo gemini-2.5-flash] [--intervalo 13] [--env caminho/.env]

O intervalo padrão (13 s entre pedidos) respeita o limite de 5 pedidos por minuto do plano gratuito.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from dublar import carregar_chave, espera_sugerida, ler_roteiro  # noqa: E402


def normalizar(t: str) -> list[str]:
    t = unicodedata.normalize("NFKD", t.lower())
    t = "".join(ch for ch in t if not unicodedata.combining(ch))
    t = re.sub(r"<[^>]+>", " ", t)  # tags de pausa/som não são faladas
    return re.findall(r"[a-z0-9]+", t)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--roteiro", required=True)
    ap.add_argument("--pasta", required=True)
    ap.add_argument("--sotaque", default="português do Brasil")
    ap.add_argument("--apenas")
    ap.add_argument("--modelo", default="gemini-2.5-flash")
    ap.add_argument("--intervalo", type=float, default=13.0)
    ap.add_argument("--env")
    a = ap.parse_args()

    from google import genai
    from google.genai import types

    c = genai.Client(api_key=carregar_chave(a.env), http_options=types.HttpOptions(api_version="v1beta"))
    pasta = Path(a.pasta)
    apenas = {x.strip() for x in a.apenas.split(",")} if a.apenas else None
    pergunta = (
        "Transcreva palavra por palavra exatamente o que é falado neste áudio, sem corrigir nada. "
        "Responda só em JSON, neste formato: "
        '{"transcricao": "...", "idioma": "...", "sotaque": "...", '
        f'"sotaque_confere": true|false, "observacao": "..."}}. '
        f'O sotaque esperado é: {a.sotaque}. "sotaque_confere" é true só se soar claramente assim.'
    )
    relatorio = {}
    linhas = [l for l in ler_roteiro(Path(a.roteiro)) if not apenas or l[0] in apenas]
    for n, (ident, voz, texto) in enumerate(linhas):
        audio = pasta / f"{ident}.wav"
        if not audio.exists():
            relatorio[ident] = {"erro": "arquivo não encontrado"}
            print(f"{ident}: arquivo não encontrado")
            continue
        if n:
            time.sleep(a.intervalo)
        for tentativa in range(3):
            try:
                r = c.models.generate_content(
                    model=a.modelo,
                    contents=[types.Part.from_bytes(data=audio.read_bytes(), mime_type="audio/wav"), pergunta],
                    config=types.GenerateContentConfig(response_mime_type="application/json"),
                )
                dados = json.loads(r.text)
                break
            except Exception as e:  # noqa: BLE001
                if ("429" in str(e) or "RESOURCE_EXHAUSTED" in str(e)) and tentativa < 2:
                    time.sleep(min(espera_sugerida(e, 30), 90))
                    continue
                dados = {"erro": str(e)[:200]}
                break
        if "erro" not in dados:
            sim = SequenceMatcher(None, normalizar(texto), normalizar(dados.get("transcricao", ""))).ratio()
            dados["similaridade"] = round(sim, 2)
            dados["ok"] = sim >= 0.9 and bool(dados.get("sotaque_confere"))
        dados.update({"voz": voz, "esperado": texto})
        relatorio[ident] = dados
        estado = "OK " if dados.get("ok") else "VER"
        print(f"[{estado}] {ident} ({voz}) similaridade={dados.get('similaridade')} "
              f"sotaque={dados.get('sotaque')!s:.40}  {dados.get('erro', '')}")

    (pasta / "conferencia.json").write_text(json.dumps(relatorio, ensure_ascii=False, indent=1), encoding="utf-8")
    ver = [k for k, v in relatorio.items() if not v.get("ok")]
    print(f"\n{len(relatorio) - len(ver)}/{len(relatorio)} conferidas sem problema."
          + (f" Ouça ou regere: {','.join(ver)}" if ver else ""))


if __name__ == "__main__":
    main()
