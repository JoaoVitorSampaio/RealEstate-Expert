# Roteiro de Demonstração Interativa (Live Demo Script)

> **RealEstate Expert** — Sistema Especialista Imobiliário (João Pessoa-PB)
> **Duração Total:** ~10 minutos
> **Público-alvo:** Banca de Avaliação / Defesa do Projeto Final

---

## 1. Preparação Prévia (Minuto -2 a 0)

1. Garanta que o Docker Desktop está ativo.
2. Execute o comando de inicialização única (bootstrap):
   ```bash
   make demo
   ```
3. Verifique se os serviços subiram:
   - Interface Web (Streamlit): `http://localhost:8501`
   - API Backend (FastAPI Docs): `http://localhost:8000/docs`
   - Memgraph Lab Inspector (Profile Dev): `http://localhost:3000`

---

## 2. Roteiro Passo a Passo (~10 Minutos)

### Bloco 1: Apresentação da Arquitetura e Conectividade (0:00 - 1:30)
- **Ação:** Abra a página `http://localhost:8501`.
- **Falar:** "Este é o RealEstate Expert, um sistema especialista imobiliário híbrido para João Pessoa-PB. Ele combina GraphRAG (Knowledge Graph em Memgraph) com RAG Tradicional de Documentos (ChromaDB) e um fluxo orquestrado via LangGraph."
- **Mostrar:**
  - Pílulas de status na barra lateral: **🟢 API Conectada | Memgraph OK**
  - Botão **Ver Schema do Grafo** na sidebar → clique para exibir a estrutura de Labels (`Property`, `Neighborhood`, `University`, etc.) e Relacionamentos (`NEAR`, `IN_NEIGHBORHOOD`).

---

### Bloco 2: Pergunta 1 — Busca de Proximidade e Orçamento (1:30 - 3:30)
- **Ação:** Clique no botão de exemplo 1 na sidebar:
  > *"Quais apartamentos estão disponíveis perto da UFPB com orçamento de até R$ 300 mil?"*
- **Falar:** "Aqui o sistema identifica a intenção `search_near_poi`, extrai os slots `poi_name="UFPB"` e `budget=300000`, e consulta o grafo buscando nós de propriedades conectadas à UFPB pelo relacionamento `NEAR`."
- **Mostrar:**
  - Resposta em linguagem natural formatada em Markdown.
  - Badge **Nível de Confiança: 🟢 Alto** com justificativa factual.
  - Expander **🧩 Entidades Utilizadas**: imóveis encontrados (ex: `prop-012`).
  - Expander **🔗 Relacionamentos Utilizados**: `(prop-012)-[:NEAR]->(UFPB)`.
  - Expander **🛤️ Caminhos no Grafo**: a travessia realizada.
  - Expander **🔍 Trace Técnico**: mostre o código Cypher exato gerado e executado em tempo de execução sem risco de escrita no banco.

---

### Bloco 3: Pergunta 2 — Recomendação Familiar e Proximidade de Infraestrutura (3:30 - 5:00)
- **Ação:** Clique no botão de exemplo 5:
  > *"Preciso de um imóvel para família com 2 filhos perto de escola boa."*
- **Falar:** "Neste cenário de perfil familiar, o sistema pontua as propriedades considerando índices de segurança do bairro e proximidade de POIs de educação e saúde."
- **Mostrar:**
  - O ranking ordenado de opções familiares.
  - As referências cruzadas no painel de Entidades e Relacionamentos.

---

### Bloco 4: Pergunta 3 — Document RAG (MCMV e Regras Contratuais) (5:00 - 6:30)
- **Ação:** Clique no botão de exemplo 4:
  > *"Esse imóvel na Cidade Universitária aceita financiamento pelo MCMV?"*
- **Falar:** "Quando a pergunta envolve regras regulatórias ou contratuais, a ramificação de Document RAG entra em ação de forma intent-aware, buscando na base vetorial (ChromaDB) os trechos relevantes dos documentos Markdown indexados."
- **Mostrar:**
  - Expander **📄 Fontes Documentais**: exibe o trecho do documento `mcmv_regras.md` e a seção correspondente.

---

### Bloco 5: Pergunta 4 — Personalização por Persona (6:30 - 8:00)
- **Ação:** Na barra lateral, altere o seletor **Perfil do Usuário** para **"Ana (Aluguel R$ 2.5k)"**.
- **Ação:** Clique no botão de exemplo 7:
  > *"Recomende imóveis para o perfil da Ana"*
- **Falar:** "O sistema lê as preferências gravadas no perfil da Ana no grafo de conhecimento (orçamento de R$ 2.500 para aluguel, trabalho presencial) e personaliza as justificativas e o ranking final."
- **Mostrar:**
  - Resposta personalizada com referências às linhas de ônibus e limites de orçamento do perfil de Ana.

---

### Bloco 6: Pergunta 5 — Resposta Adversarial e Anti-alucinação (8:00 - 9:00)
- **Ação:** Digite no chat:
  > *"Quais imóveis estão disponíveis em Campina Grande?"*
- **Falar:** "Nossa base de conhecimento é restrita a João Pessoa-PB. O validador de respostas do Expert Agent detecta que nenhuma evidência de grafo ou documento foi recuperada para Campina Grande."
- **Mostrar:**
  - Resposta honesta de recusa em alucinar.
  - Badge **Nível de Confiança: 🔴 Baixo** com explicação explícita de ausência de evidências na base.

---

### Bloco 7: Encerramento e Tour pelo Código/Testes (9:00 - 10:00)
- **Ação:** Mostre o terminal e execute:
  ```bash
  poetry run pytest tests -v
  ```
- **Falar:** "O projeto possui cobertura de testes automatizados unitários, de arquitetura e de integração, garantindo o isolamento das camadas segundo a Clean Architecture e os contratos definidos."

---

## 3. Plano de Contingência (Backup Plan)

Caso haja falha de conexão de rede ou indisponibilidade de API de LLM comercial durante a apresentação ao vivo:
1. Altere o `.env` para usar Ollama local:
   ```env
   LLM_PROVIDER=ollama
   LLM_MODEL=llama3.2
   EMBEDDING_PROVIDER=ollama
   EMBEDDING_MODEL=nomic-embed-text
   ```
2. Utilize as mídias de demonstração pré-gravadas disponíveis no repositório em `docs/assets/demo_backup.mp4`.
