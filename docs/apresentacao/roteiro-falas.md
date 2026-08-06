# Roteiro de falas — Defesa RealEstate Expert

> Apresentação de **15 minutos + 5 de perguntas** (07/08/2026). Todos os quatro
> integrantes apresentam. Os slides estão em [`slides.html`](slides.html) (abrir no
> navegador, `F` para tela cheia, `←`/`→` para navegar) e em [`slides.pdf`](slides.pdf).

## Divisão por apresentador

| Bloco | Slides | Apresentador | Tempo |
| --- | --- | --- | --- |
| Abertura, domínio e motivação | 1 – 3 | **Allan** | ~3 min · 0:00–3:00 |
| A ideia e o pipeline | 4 – 5 | **João Vitor** | ~3 min · 3:00–6:00 |
| Modelagem, arquitetura e fundamentação | 6 – 8 | **Luiz Filipe** | ~4 min · 6:00–10:00 |
| Demonstração, resultados e conclusão | 9 – 12 | **Vinicius** | ~5 min · 10:00–15:00 |

> A divisão é uma sugestão equilibrada — troquem os nomes à vontade. A **demonstração
> ao vivo** (slide 9) é o ponto central da nota; deixem o sistema já rodando (`make demo`)
> antes de começar, ou tenham um vídeo curto de backup.

---

## Allan — Slides 1 a 3 (abertura + o problema)

### Slide 1 · Capa

> "Boa tarde. Nós somos o Allan, o João Vitor, o Luiz Filipe e o Vinicius, e vamos
> apresentar o **RealEstate Expert** — um sistema especialista para o mercado
> imobiliário que combina Grafo de Conhecimento, GraphRAG e um modelo de linguagem.
> A ideia central, que vocês vão ver repetida, é uma só: **toda resposta é fundamentada
> no grafo, e o LLM nunca inventa**."

### Slide 2 · Domínio escolhido

> "O domínio que escolhemos é o mercado imobiliário residencial de João Pessoa.
> Escolher um imóvel é uma **decisão multifatorial** — orçamento, localização,
> segurança, financiamento, pets, amenidades — e, mais importante, é um domínio
> **rico em relações**: um imóvel fica perto de uma universidade, pertence a um
> condomínio, foi feito por uma construtora, se encaixa no perfil de um cliente.
> É exatamente esse tipo de conhecimento que um grafo modela bem. Trabalhamos com
> bairros reais de João Pessoa: Cabo Branco, Manaíra, Bancários, Tambaú e outros."

### Slide 3 · Motivação

> "Por que não usar só um LLM? Por três motivos. Primeiro: um **LLM puro alucina** —
> ele responde a partir da memória e inventa imóveis e preços com uma fluência que
> convence. Segundo: um **filtro de tabela não basta** — uma pergunta como 'perto da
> UFPB, no orçamento, que aceite o Minha Casa Minha Vida' exige raciocínio sobre
> várias relações encadeadas, não uma busca por palavra-chave. E terceiro: o usuário
> precisa de **confiança e explicação** — saber *por que* aquela recomendação, e não
> uma caixa-preta. Passo para o João Vitor, que mostra a nossa solução."

---

## João Vitor — Slides 4 a 5 (a ideia e como funciona)

### Slide 4 · Ideia geral

> "Nossa solução é **graph-first**: toda resposta é ancorada no grafo de conhecimento.
> A regra de ouro é esta — o LLM é a **interface** e o **motor de síntese**, mas nunca
> a fonte da verdade. O caminho é sempre fixo: a pergunta vira uma **intenção**, essa
> intenção dispara uma **recuperação no grafo**, expandimos a vizinhança, opcionalmente
> buscamos documentos, montamos um **contexto**, e só então o LLM redige a resposta.
> Como o caminho é sempre o mesmo, ele é **auditável**, e cada resposta cita as
> entidades e relações que a sustentam."

### Slide 5 · Como funciona

> "Olhando por dentro: a interface Streamlit fala com a API, que classifica a intenção
> e aciona a **recuperação antes da geração** — essa separação é o coração do projeto.
> A recuperação tem dois ramos: o **GraphRAG**, que percorre o grafo no Memgraph com
> Cypher; e o **RAG documental**, que busca em uma base vetorial trechos de documentos
> como as regras do MCMV e a Lei do Inquilinato. Os dois alimentam o construtor de
> contexto, e — detalhe importante — **em caso de conflito, o grafo tem precedência
> sobre os documentos**. Tudo isso é orquestrado com LangGraph. Passo para o Luiz Filipe."

---

## Luiz Filipe — Slides 6 a 8 (as entranhas)

### Slide 6 · Modelagem do conhecimento

> "Escolhemos a **Trilha B**, grafo de propriedades no Memgraph, porque o domínio é
> rico em relações e não exige inferência formal de ontologia. O esquema gira em torno
> do nó `Property` e o conecta a bairros, condomínios, construtoras, pontos de interesse,
> financiamento e perfis de usuário. Destaco três decisões de modelagem: primeiro,
> **amenidades são nós**, não campos booleanos — assim um imóvel *herda por travessia*
> as amenidades do condomínio, sem duplicar dados. Segundo, a **proximidade é curada**:
> a aresta `NEAR` só existe quando a distância é de até 1500 metros. Terceiro, o
> **cliente está dentro do grafo** — personas e preferências são nós de primeira classe.
> E tudo é reprodutível: quem clona o repositório roda `make seed` e reconstrói o grafo."

### Slide 7 · Arquitetura & tecnologias

> "A arquitetura segue **Clean Architecture**: o núcleo depende de **portas** —
> interfaces como `GraphRepository`, `DocumentRetriever` e `LLMClient` — e nunca de
> tecnologias concretas. Na prática, isso significa que o LLM é trocável por
> configuração: usamos OpenAI, Gemini, Anthropic ou Ollama local sem mexer na lógica.
> A stack é a sugerida pela disciplina: Memgraph, Chroma, LangGraph, FastAPI e Streamlit.
> Há ainda uma porta chamada `EvidenceSource`, que é a **costura preparada** para, no
> futuro, plugar um modelo de Machine Learning de preços sem refatorar o núcleo."

### Slide 8 · Fundamentação e anti-alucinação

> "Como garantimos, na prática, que o sistema não inventa? Quatro travas. O Cypher é
> **montado a partir de templates parametrizados** — o texto do usuário nunca entra na
> consulta, o que também evita injeção. Um **validador read-only** rejeita qualquer
> coisa que não seja leitura e sempre injeta um `LIMIT`. Toda resposta **cita as
> evidências** — entidades, relações e documentos — e reporta um nível de confiança
> Alto, Médio ou Baixo. E quando nenhuma evidência é recuperada, o sistema **recusa
> honestamente** em vez de alucinar. É isso que o Vinicius vai mostrar ao vivo agora."

---

## Vinicius — Slides 9 a 12 (prova + fechamento)

### Slide 9 · Demonstração ao vivo

> "Vou mostrar o sistema funcionando." **(faça a demo — ver checklist abaixo)**
>
> Narração enquanto demonstra:
> - Primeira pergunta — *"Apartamentos perto da UFPB até R$ 300 mil"*: "Reparem que,
>   além da resposta em português, o painel mostra as **entidades usadas**, os
>   **relacionamentos**, o **caminho no grafo** e o **Cypher exato** que foi executado."
> - Segunda — *"aceita financiamento pelo MCMV?"*: "Aqui entra o **RAG documental**,
>   trazendo o trecho das regras do programa."
> - Fecho com o caso adversarial — *"Imóveis em Campina Grande?"*: "Não temos esse dado.
>   Vejam que o sistema **se recusa a inventar** e marca confiança Baixa — é a prova do
>   contrato anti-alucinação que o Luiz Filipe descreveu."

### Slide 10 · Resultados e limitações

> "Em resumo dos resultados: nas perguntas dentro do escopo, as respostas são
> **coerentes e totalmente rastreáveis** até os nós e arestas; e o caso adversarial
> confirma o comportamento anti-alucinação. Somos honestos quanto aos **limites**: a
> cobertura é restrita a João Pessoa e a um conjunto curado; a qualidade da redação
> depende do LLM; a geração de Cypher é template-first, robusta mas menos flexível; e a
> avaliação é qualitativa, sem métricas quantitativas ainda."

### Slide 11 · Conclusão e trabalhos futuros

> "Três aprendizados principais: modelar **amenidades e clientes como nós** habilita um
> raciocínio multi-hop que um filtro relacional não expressa; **separar recuperação de
> geração** e impor um contrato de citação é o que transforma um LLM propenso a alucinar
> em um agente auditável; e a inversão de dependências mantém LLM e bancos como detalhes
> substituíveis. No futuro: plugar o **ML de preços** pela porta `EvidenceSource`,
> ampliar a cobertura geográfica e introduzir métricas quantitativas."

### Slide 12 · Encerramento

> "Era isso. O código, o relatório e estes slides estão no repositório no GitHub.
> Obrigado, e estamos à disposição para as perguntas."

---

## Checklist da demonstração (antes de começar)

- [ ] `docker desktop` aberto e a stack de pé (`make demo` — ou `docker compose up`,
      `seed` e `index-docs`).
- [ ] LLM configurado no `.env` (OpenAI com chave, **ou** Ollama local com os modelos
      já baixados). Ter o **plano B** (vídeo gravado) pronto.
- [ ] Abas abertas: UI em `localhost:8501` e, se for mostrar o grafo, o Memgraph Lab
      em `localhost:3000`.
- [ ] Perguntas de exemplo já testadas na máquina que vai apresentar.

## Perguntas prováveis da banca (5 min) — respostas curtas

- **Por que Trilha B e não RDF/OWL?** Domínio rico em relações, sem necessidade de
  inferência OWL; grafo de propriedades integra direto com GraphRAG e geração de Cypher.
- **Como evitam alucinação?** Recuperação separada da geração + contexto fundamentado +
  citação obrigatória de evidências + recusa quando não há evidência (slide 8).
- **E se o grafo e um documento se contradizem?** O grafo tem precedência (decisão de
  projeto registrada em ADR).
- **Isso não é um preditor de preços?** Não — predição de preços está fora de escopo;
  deixamos a porta `EvidenceSource` pronta para integrar um modelo de ML no futuro.
- **Como garantem reprodutibilidade?** Scripts idempotentes de carga + `make seed` +
  imagens Docker fixadas; qualquer um reconstrói o grafo de um clone limpo.
