# -*- coding: utf-8 -*-
"""Junta os arquivos-parte do scrape paralelo no arquivo canônico (dedup por URL).

Depois de rodar os workers (`scraper.py --shard i/N`), cada um deixa um
`imoveis_joao_pessoa.parteXdeN.json`. Este script funde todos eles — mais o que já
existir no canônico — em `imoveis_joao_pessoa.json`, sem duplicar (chave = url_anuncio).

Uso (dentro de scrap/):
    python src/scrapping/chaves_na_mao/merge_parts.py
Idempotente: pode rodar quantas vezes quiser. Não apaga as partes (segurança).
"""

from __future__ import annotations

import glob
import json
import os
import sys

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
    except Exception:  # noqa: BLE001
        pass

MAIN = "imoveis_joao_pessoa.json"


def _load(path: str) -> list[dict]:
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return []


def main() -> None:
    by_url: dict[str, dict] = {}
    files = ([MAIN] if os.path.exists(MAIN) else []) + sorted(glob.glob("imoveis_joao_pessoa.parte*.json"))
    if not files:
        print("Nenhum arquivo encontrado para fundir.")
        return

    for f in files:
        recs = _load(f)
        novos = 0
        for o in recs:
            u = o.get("url_anuncio")
            if u and u not in by_url:
                by_url[u] = o
                novos += 1
        print(f"  {f}: {len(recs)} registros (+{novos} novos)")

    merged = list(by_url.values())
    tmp = MAIN + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(merged, f, ensure_ascii=False, indent=4)
    os.replace(tmp, MAIN)  # escrita atômica
    print(f"\n✅ Total unificado em {MAIN}: {len(merged)} anúncios únicos.")
    print("   (as partes foram mantidas; apague-as manualmente quando quiser.)")


if __name__ == "__main__":
    main()
