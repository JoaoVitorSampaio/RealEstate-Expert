# Relatório final — artigo no template oficial da SBC

Artigo científico do projeto **RealEstate Expert** no modelo oficial da SBC
(*Sociedade Brasileira de Computação*), até 6 páginas incluindo referências.

## Arquivos

| Arquivo | Papel |
|---|---|
| `artigo.tex` | fonte LaTeX do artigo (5 seções + resumo/abstract) |
| `referencias.bib` | bibliografia (BibTeX) |
| `artigo.pdf` | **saída compilada** (entrega) |

> **Modelo da SBC não versionado.** Os arquivos `sbc-template.sty` e `sbc.bst`
> pertencem ao pacote oficial da SBC e **não são redistribuídos** neste
> repositório (estão no `.gitignore`). Para compilar, baixe
> `modelosparapublicaodeartigos.zip` em
> <https://www.sbc.org.br/documentos-da-sbc/> e copie `sbc-template.sty` e
> `sbc.bst` para esta pasta (ou faça o upload deles junto no Overleaf).

## Como compilar

### Opção A — Overleaf (mais fácil, 1 clique)
1. Novo projeto → *Upload Project* → envie os 4 arquivos-fonte
   (`artigo.tex`, `referencias.bib`, `sbc-template.sty`, `sbc.bst`).
2. Em *Menu → Compiler*, deixe **pdfLaTeX** (padrão). Documento principal: `artigo.tex`.
3. *Recompile*. O Overleaf roda LaTeX + BibTeX automaticamente.

### Opção B — LaTeX local (pdflatex)
```bash
pdflatex artigo.tex
bibtex   artigo
pdflatex artigo.tex
pdflatex artigo.tex   # resolve referências cruzadas e citações
```

### Opção C — Tectonic (binário único, sem instalar TeX Live)
```bash
tectonic -X compile artigo.tex
```
O `artigo.pdf` deste repositório foi gerado assim.

## Notas de tipografia

- O `artigo.tex` compila tanto em **pdfLaTeX** (Times via o próprio template — o
  caminho recomendado para a submissão) quanto em **XeLaTeX/Tectonic** (um bloco
  `\ifxetex` carrega *Times New Roman* do sistema para manter a fonte exigida).
- Antes de entregar, confira que o PDF tem **no máximo 6 páginas** (referências
  incluídas) e que autores/afiliação estão corretos no preâmbulo (`\author`,
  `\address`) — adicione coautores ali se houver.
