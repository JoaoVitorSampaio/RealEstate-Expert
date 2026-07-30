# scrap/ — coleta de dados (ADR-009)

Ferramenta de **curadoria de dados**, fora do quality gate do app. Coleta anúncios
reais de imóveis para servir de base ao Knowledge Graph.

> **robots.txt do chavesnamao (verificado):** páginas de anúncio são permitidas.
> O `Content-Signal` do site declara **`ai-train=no`** (⚠️ **não** usar o conteúdo
> para treinar/fine-tunar modelos), `search=yes` e **`ai-input=yes`** (RAG/grounding
> permitido). Este projeto só usa os dados para *grounding* — compatível.
> **Não reutilize o corpus para treinar modelos.**

---

## 1. Setup (uma vez só)

Já deixei o ambiente pronto nesta máquina (`scrap/.venv` com tudo instalado).
Se algum dia precisar recriar do zero, no **PowerShell**:

```powershell
cd "c:\Users\João Vitor\Desktop\RealEstate Expert\scrap"
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m playwright install chromium
```

---

## 2. Rodar o scrape (Tarefa 1 — chavesnamao)

Domínio do projeto: **apartamentos à venda em João Pessoa (~10.755 anúncios)**.

No **PowerShell**, dentro de `scrap`:

```powershell
.\.venv\Scripts\python.exe src\scrapping\chaves_na_mao\scraper.py
```

Isso usa os padrões: `apartamento` / `venda` / `pb-joao-pessoa`, salvando em
`imoveis_joao_pessoa.json`, com sleeps educados de 3–7 s entre anúncios.

### Para deixar rodando a noite toda

- **Deixe a janela do PowerShell aberta** e **desative a suspensão** do Windows
  (Configurações → Sistema → Energia → "Tela e suspensão" → Suspensão = Nunca
  quando na tomada). Se o PC dormir, o scrape pausa.
- Quer salvar um log? Acrescente `| Tee-Object scrape.log` no fim do comando.

### ⏱️ Quanto demora

Com sleeps de 3–7 s + carga da página, dá **~8–10 s por anúncio** →
**~10,7k anúncios ≈ 24–30 h** (mais de uma noite). Não tem problema: é **resumível**.

---

## 2b. Rodar em PARALELO (mais rápido) 🚀

Divide o trabalho em N workers, cada um numa janela do PowerShell. Cada worker pega
uma **fatia disjunta** e escreve no **seu próprio arquivo** (`...parteXdeN.json`),
pulando o que já está no `imoveis_joao_pessoa.json`. No fim você **funde** tudo.

Recomendo **3 workers** (~0,5 req/s no total, tranquilo). Corta o tempo de ~14h → **~5h**.

**Confira a divisão primeiro (sem baixar nada):**
```powershell
.\.venv\Scripts\python.exe src\scrapping\chaves_na_mao\scraper.py --shard 0/3 --dry-run
```

**Abra 3 janelas do PowerShell** e rode uma em cada (só muda o número antes da `/3`):

```powershell
# janela 1
cd "c:\Users\João Vitor\Desktop\RealEstate Expert\scrap"
.\.venv\Scripts\python.exe src\scrapping\chaves_na_mao\scraper.py --shard 0/3
```
```powershell
# janela 2
cd "c:\Users\João Vitor\Desktop\RealEstate Expert\scrap"
.\.venv\Scripts\python.exe src\scrapping\chaves_na_mao\scraper.py --shard 1/3
```
```powershell
# janela 3
cd "c:\Users\João Vitor\Desktop\RealEstate Expert\scrap"
.\.venv\Scripts\python.exe src\scrapping\chaves_na_mao\scraper.py --shard 2/3
```

**Quando os 3 terminarem (ou você parar todos com Ctrl+C), funda:**
```powershell
.\.venv\Scripts\python.exe src\scrapping\chaves_na_mao\merge_parts.py
```
Isso junta as partes no `imoveis_joao_pessoa.json` (sem duplicar). É idempotente.

> Cada worker é **resumível** igual ao modo simples: `Ctrl+C` salva, mesmo comando
> retoma. Quer 4 workers? Use `--shard 0/4 … 3/4`. Se notar páginas vindo vazias
> (bloqueio), reduza pra 2 workers ou aumente `--min-sleep/--max-sleep`.

---

## 3. Parar e retomar (o pulo do gato)

- **Parar:** `Ctrl+C` na janela. Ele salva o progresso antes de sair.
- **Retomar:** rode **exatamente o mesmo comando** de novo. Ele relê o JSON,
  **pula tudo que já foi salvo** e continua de onde parou. Pode fazer isso quantas
  noites forem necessárias.

O arquivo é salvo a cada 25 anúncios novos (escrita atômica — não corrompe se cair).

---

## 4. Acompanhar o progresso

- No console aparece um checkpoint a cada 25: `💾 checkpoint: N salvos | i/total | ETA h:mm:ss`.
- Para contar a qualquer momento (outra janela):

```powershell
cd "c:\Users\João Vitor\Desktop\RealEstate Expert\scrap"
.\.venv\Scripts\python.exe -c "import json; print(len(json.load(open('imoveis_joao_pessoa.json',encoding='utf-8'))), 'anuncios salvos')"
```

---

## 5. Ajustes úteis (opcionais)

| Flag | Para quê |
|---|---|
| `--max 500` | Testar / fatiar: pega só os 500 primeiros. |
| `--min-sleep 1.5 --max-sleep 3` | Mais rápido (~metade do tempo), porém mais risco de bloqueio. |
| `--min-sleep 6 --max-sleep 12` | Mais devagar e seguro. |
| `--out novo.json` | Começar um arquivo novo em vez de continuar o atual. |
| `--transacao aluguel` / `--tipo casa` | Mudar o escopo (fora do domínio do projeto). |
| `--refresh-links` | Recoletar a lista de links do sitemap (ignora o cache). |
| `--headful` | Mostrar o navegador (debug). |

Ver todas: `.\.venv\Scripts\python.exe src\scrapping\chaves_na_mao\scraper.py --help`

---

## 6. Depois do scrape (próximas tarefas)

1. **Limpeza/tratamento** da base (Tarefa 5).
2. **Extração via LLM** das características que faltam na descrição (Tarefa 3 —
   plugável em `enrich_from_description.py`).
3. **One-hot + matriz de correlação** para enxugar atributos (Tarefa 4 — análise/EDA).
4. **Normalização** para os CSVs do Doc 05: `python src\scrapping\normalize_to_csv.py`.

> Se o bloco de anúncios do site mudar de layout, os campos podem vir vazios —
> nesse caso é ajustar os seletores em `chaves_na_mao/scrapping.py`.
