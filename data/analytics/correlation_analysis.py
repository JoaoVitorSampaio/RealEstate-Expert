# -*- coding: utf-8 -*-
"""T4 — EDA de correlação sobre o features_matrix (chavesnamão + zapimóveis).

Objetivo (curadoria/EDA, NÃO modelo — CLAUDE.md "No ML price prediction"):
identificar atributos **redundantes** (pares muito correlacionados) e **de baixa
informação** (quase-constantes) que podem ser descartados.

Cuidados aplicados (notas do autor da base):
- `url_anuncio` é identificador, não feature -> descartado da análise.
- Duplicatas do mesmo imóvel físico enviesam a correlação -> deduplica por
  **assinatura física** (1 representante por grupo) antes de correlacionar.
- Nulos são intencionais -> NÃO imputa; correlação usa pares disponíveis.

Saídas: correlation_report.md (resumo) + correlation_matrix.csv (matriz completa).
Uso:  <venv>/python.exe data/analytics/correlation_analysis.py
"""

from __future__ import annotations

import os
import sys

import pandas as pd

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
    except Exception:  # noqa: BLE001
        pass

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "features_matrix.csv")
REPORT = os.path.join(HERE, "correlation_report.md")
MATRIX = os.path.join(HERE, "correlation_matrix.csv")

REDUNDANT_R = 0.80   # |r| acima disso => par redundante
NEAR_CONST = 0.01    # one-hot com média < 1% ou > 99% => baixa informação

# Assinatura física aproximada (a exata está no dataset.py do autor; se divergir do
# esperado 1.050 grupos / 2.328 anúncios, plugar a função original aqui).
SIG_COLS = ["_bairro", "area_util", "quartos", "banheiros", "garagens"]


def _bairro(row: pd.Series) -> str:
    for c in row.index:
        if c.startswith("bairro_") and row[c] == 1:
            return c
    return "bairro_outros"


def main() -> None:
    df = pd.read_csv(SRC)
    n0, c0 = df.shape
    print(f"Base: {n0} anúncios × {c0} colunas")

    # ── dedup por assinatura física ───────────────────────────────────────────
    bcols = [c for c in df.columns if c.startswith("bairro_")]
    df["_bairro"] = df[bcols].idxmax(axis=1) if bcols else "bairro_outros"
    sig = [c for c in SIG_COLS if c in df.columns]
    grp = df.groupby(sig, dropna=False)
    sizes = grp.size()
    multi = sizes[sizes > 1]
    dedup = df.drop_duplicates(subset=sig, keep="first")
    print(f"Dedup por assinatura {sig}:")
    print(f"  grupos multi-anúncio: {len(multi)} | anúncios neles: {int(multi.sum())}")
    print(f"  imóveis únicos após dedup: {len(dedup)} (de {n0})")

    # ── correlação ────────────────────────────────────────────────────────────
    # Calculada na base COMPLETA: a assinatura aproximada acima super-mescla
    # (7k vs ~14.9k esperados), então dedup exato fica pendente do dataset.py do autor.
    # Com ~8-15% de duplicatas, a base cheia distorce menos que o dedup errado.
    num = df.drop(columns=[c for c in ["url_anuncio", "_bairro"] if c in df.columns])
    num = num.select_dtypes(include="number")
    corr = num.corr(numeric_only=True)
    corr.to_csv(MATRIX)

    # pares redundantes
    pairs = []
    cols = list(corr.columns)
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            r = corr.iloc[i, j]
            if pd.notna(r) and abs(r) >= REDUNDANT_R:
                pairs.append((abs(r), r, cols[i], cols[j]))
    pairs.sort(reverse=True)

    # top correlações (para dar sinal mesmo abaixo do limiar de redundância)
    allpairs = []
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            r = corr.iloc[i, j]
            if pd.notna(r):
                allpairs.append((abs(r), r, cols[i], cols[j]))
    allpairs.sort(reverse=True)
    top = allpairs[:15]

    # quase-constantes (one-hot com pouca variação)
    onehot = [c for c in num.columns if set(num[c].dropna().unique()) <= {0, 1}]
    lowinfo = []
    for c in onehot:
        m = num[c].mean()
        if m < NEAR_CONST or m > (1 - NEAR_CONST):
            lowinfo.append((m, c))
    lowinfo.sort()

    # ── relatório ─────────────────────────────────────────────────────────────
    lines = []
    lines.append("# T4 — Correlação & seleção de atributos\n")
    lines.append("> EDA de curadoria (não é modelo preditivo). Fontes: chavesnamão + zapimóveis.\n")
    lines.append(f"- Base: **{n0}** anúncios × **{c0}** colunas.")
    lines.append(f"- Dedup por assinatura física **aproximada** `{sig}`: {len(dedup)} imóveis "
                 f"(super-mescla — {len(multi)} grupos / {int(multi.sum())} anúncios). "
                 f"⚠️ Assinatura exata pendente do `dataset.py` do autor (~14.9k esperados).")
    lines.append("- Correlação calculada na **base completa** (o dedup aproximado distorceria mais "
                 "que os ~8-15% de duplicatas). Refazer na base deduplicada quando o `dataset.py` chegar.\n")

    lines.append(f"## Pares redundantes (|r| ≥ {REDUNDANT_R})\n")
    if pairs:
        lines.append("| r | atributo A | atributo B | sugestão |")
        lines.append("|---:|---|---|---|")
        for _, r, a, b in pairs:
            lines.append(f"| {r:+.2f} | `{a}` | `{b}` | descartar um dos dois |")
    else:
        lines.append("_Nenhum par acima do limiar._")
    lines.append("")

    lines.append("## Top 15 correlações mais fortes (sinal geral)\n")
    lines.append("| r | atributo A | atributo B |")
    lines.append("|---:|---|---|")
    for _, r, a, b in top:
        lines.append(f"| {r:+.2f} | `{a}` | `{b}` |")
    lines.append("")

    lines.append(f"## Atributos de baixa informação (one-hot com <{NEAR_CONST:.0%} ou >{1-NEAR_CONST:.0%})\n")
    if lowinfo:
        lines.append("| frequência | atributo | sugestão |")
        lines.append("|---:|---|---|")
        for m, c in lowinfo:
            lines.append(f"| {m:.3%} | `{c}` | candidato a descarte (quase constante) |")
    else:
        lines.append("_Nenhum._")
    lines.append("")

    with open(REPORT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"\nPares redundantes (|r|≥{REDUNDANT_R}): {len(pairs)}")
    for _, r, a, b in pairs[:12]:
        print(f"  {r:+.2f}  {a}  ~  {b}")
    print(f"\nAtributos quase-constantes: {len(lowinfo)}")
    for m, c in lowinfo[:12]:
        print(f"  {m:.3%}  {c}")
    print(f"\n✅ Relatório: {os.path.relpath(REPORT)}")
    print(f"✅ Matriz completa: {os.path.relpath(MATRIX)}")


if __name__ == "__main__":
    main()
