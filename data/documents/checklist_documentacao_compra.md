# Checklist de Documentação para Compra de Imóvel

> Guia didático da equipe para uso acadêmico (RealEstate Expert). Lista de verificação
> de boas práticas; **não é aconselhamento jurídico**. Confirme exigências com cartório
> e agente financeiro. Provenance em `data/SOURCES.md`.

Documentos e verificações recomendadas **antes de assinar** e ao financiar.

## 1. Do imóvel

- [ ] **Matrícula atualizada** (Cartório de Registro de Imóveis), emitida nos últimos 30 dias.
- [ ] **Certidão de ônus reais** — verificar hipotecas, penhoras, usufruto ou alienação fiduciária.
- [ ] **Certidão negativa de IPTU** e nada consta de tributos municipais.
- [ ] **Declaração de quitação de condomínio** (nada consta de taxas em atraso).
- [ ] **Habite-se** / regularidade da construção junto à prefeitura.
- [ ] Conferir **área, confrontações e nº de vagas** na matrícula vs. anúncio.

## 2. Do vendedor

- [ ] Documento de identidade, CPF e **certidão de estado civil**.
- [ ] **Certidões negativas** (cíveis, trabalhistas, fiscais e de protesto) para afastar risco de
      fraude contra credores.
- [ ] Se pessoa jurídica: contrato social e certidões da empresa.

## 3. Do comprador (e do financiamento)

- [ ] Identidade, CPF e comprovante de estado civil.
- [ ] **Comprovante de renda** e de residência.
- [ ] Extrato do **FGTS** (se for usar) e simulação aprovada do banco.
- [ ] Verificar enquadramento no programa: **MCMV** (`price_sale <= 350.000`) ou **SBPE**
      (`price_sale <= 1.500.000`, entrada ~20%) — ver `mcmv_regras.md` e `sbpe_regras.md`.

## 4. Fechamento

- [ ] **Contrato / promessa de compra e venda** revisado (valores, prazos, multas, condição do imóvel).
- [ ] **ITBI** (Imposto de Transmissão) recolhido junto à prefeitura.
- [ ] **Escritura pública** (ou contrato do financiamento com força de escritura) e
      **registro na matrícula** — a propriedade só se transfere com o **registro**.
- [ ] Guardar comprovantes de pagamento e recibos.

> Regra do sistema: dúvidas sobre elegibilidade de financiamento são respondidas cruzando o
> grafo (`ACCEPTS`, `price_sale`) com estes documentos; se o grafo e o texto divergirem,
> **o grafo prevalece** e a resposta aponta a divergência (regra 7, Doc 01 §5).
