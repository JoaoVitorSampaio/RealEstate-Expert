# Relatório final — artigo no template oficial da SBC

Artigo científico do projeto **RealEstate Expert** no modelo oficial da SBC
(*Sociedade Brasileira de Computação*), 6 páginas incluindo referências.

## Entrega

| Arquivo | Papel |
| --- | --- |
| `artigo.pdf` | **artigo final compilado** — este é o artefato de entrega |

O PDF é a versão final e fechada do artigo. As fontes LaTeX (`artigo.tex`,
`referencias.bib`) foram removidas do repositório após a entrega: o artigo não
tem mais ciclo de edição aqui, e manter fontes que exigem um template externo
não redistribuível (abaixo) só adicionava peso e instruções de build sem uso.

> **Recuperando as fontes.** Elas continuam no histórico do git — o commit
> `151a6d8` (*docs(relatorio): mover artigo para docs/relatorio e finalizar
> autores*) é a última revisão que as contém:
>
> ```bash
> git show 151a6d8:docs/relatorio/artigo.tex      > artigo.tex
> git show 151a6d8:docs/relatorio/referencias.bib > referencias.bib
> ```
>
> Para recompilar seria preciso também `sbc-template.sty` e `sbc.bst`, que
> **não são redistribuídos** neste repositório (são do pacote oficial da SBC,
> `modelosparapublicaodeartigos.zip`, em
> <https://www.sbc.org.br/documentos-da-sbc/>). Ambos seguem no `.gitignore`.

## Documentos relacionados

| Onde | O que é |
| --- | --- |
| [`docs/apresentacao/`](../apresentacao/) | slides da defesa + roteiro de falas |
| [`docs/demo-roteiro.md`](../demo-roteiro.md) | roteiro da demo ao vivo de 10 min (Doc 12 §3) |
| [`docs/`](../README.md) | índice completo da documentação |
