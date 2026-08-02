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

IDENTIFICADOR = "url_anuncio"


def assinatura_imovel(df: pd.DataFrame) -> pd.Series:
    """Assinatura física do imóvel — réplica fiel de `dataset.assinatura_imovel`.

    (Não importamos o dataset.py do autor porque ele depende de `imoveis_jp.config`
    e sklearn, ausentes aqui; a lógica de assinatura usa só pandas.)

    Agrupa anúncios do mesmo apartamento por preço (arredondado ao milhar) + área útil
    + quartos + banheiros + garagens. Anúncio sem preço/área utilizável vira grupo
    próprio (a url), para nulos não colapsarem num grupo gigante.
    """
    partes = [
        df["preco_venda"].round(-3).astype("string"),
        df["area_util"].round(0).astype("string"),
        df["quartos"].astype("string"),
        df["banheiros"].astype("string"),
        df["garagens"].astype("string"),
    ]
    bruta = partes[0].str.cat(partes[1:], sep="|", na_rep="?")
    utilizavel = df["preco_venda"].notna() & df["area_util"].notna()
    return bruta.where(utilizavel, df[IDENTIFICADOR]).astype(str)


def main() -> None:
    df = pd.read_csv(SRC)
    n0, c0 = df.shape
    print(f"Base: {n0} anúncios × {c0} colunas")

    # ── dedup por assinatura física (espelha dataset.carregar: só preço válido) ─
    base = df[df["preco_venda"].notna() & (df["preco_venda"] > 0)].copy()
    base["_sig"] = assinatura_imovel(base)
    sizes = base.groupby("_sig").size()
    multi = sizes[sizes > 1]
    dedup = base.drop_duplicates(subset="_sig", keep="first")
    print(f"Anúncios com preço válido: {len(base)} (de {n0})")
    print("Dedup por assinatura física (preço|área|quartos|banheiros|garagens):")
    print(f"  grupos multi-anúncio: {len(multi)} | anúncios neles: {int(multi.sum())}")
    print(f"  imóveis únicos após dedup: {len(dedup)}")

    # ── correlação (na base DEDUPLICADA — 1 imóvel físico, evita memorização) ──
    num = dedup.drop(columns=[c for c in ["url_anuncio", "_sig"] if c in dedup.columns])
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
    lines.append(f"- Dedup por **assinatura física** (idêntica a `dataset.py`): **{len(dedup)}** imóveis "
                 f"únicos — {len(multi)} grupos multi-anúncio cobrindo {int(multi.sum())} anúncios "
                 f"(base com preço válido = {len(base)}).")
    lines.append("- Correlação calculada na **base deduplicada** (1 imóvel físico → evita viés de memorização).\n")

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
