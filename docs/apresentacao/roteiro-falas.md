# Roteiro de falas — Defesa RealEstate Expert

> Apresentação de 15 minutos, mais 5 de perguntas (07/08/2026). Os quatro
> integrantes apresentam. Os slides estão em [`slides.html`](slides.html) (abrir no
> navegador, `F` para tela cheia, `←`/`→` para navegar) e em [`slides.pdf`](slides.pdf).

## Divisão por apresentador

| Bloco | Slides | Apresentador | Tempo |
| --- | --- | --- | --- |
| Abertura, domínio e motivação | 1 a 3 | **Allan** | ~3 min · 0:00 a 3:00 |
| A ideia e o pipeline | 4 a 5 | **João Vitor** | ~3 min · 3:00 a 6:00 |
| Modelagem, arquitetura e fundamentação | 6 a 8 | **Luiz Filipe** | ~4 min · 6:00 a 10:00 |
| Demonstração, resultados e conclusão | 9 a 12 | **Vinicius** | ~5 min · 10:00 a 15:00 |

> A divisão é uma sugestão equilibrada. Troquem os nomes à vontade. A demonstração
> ao vivo (slide 9) vale muito na nota, então deixem o sistema já rodando (`make demo`)
> antes de começar, e tenham um vídeo curto de backup.

---

## Allan · Slides 1 a 3 (abertura e o problema)

### Slide 1 · Capa

> "Boa tarde. Nós somos o Allan, o João Vitor, o Luiz Filipe e o Vinicius, e vamos
> apresentar o RealEstate Expert, um sistema especialista para o mercado imobiliário
> que junta um grafo de conhecimento, GraphRAG e um modelo de linguagem. A ideia que
> vocês vão ver repetida é uma só: toda resposta é fundamentada no grafo, e o modelo
> nunca inventa."

### Slide 2 · Domínio escolhido

> "O domínio que escolhemos é o mercado imobiliário residencial de João Pessoa.
> Escolher um imóvel envolve muitos fatores ao mesmo tempo: orçamento, localização,
> segurança, financiamento, pets, amenidades. E, o mais importante para a gente, é um
> domínio cheio de relações. Um imóvel fica perto de uma universidade, pertence a um
> condomínio, foi feito por uma construtora, combina com o perfil de um cliente. É
> justamente esse tipo de conhecimento que um grafo representa bem. Usamos bairros
> reais de João Pessoa, como Cabo Branco, Manaíra, Bancários e Tambaú."

### Slide 3 · Motivação

> "Por que não usar só um modelo de linguagem? Por três motivos. Primeiro, ele alucina:
> responde pela própria memória e inventa imóveis e preços que parecem verdadeiros.
> Segundo, um filtro de tabela não resolve. Uma pergunta como 'perto da UFPB, no
> orçamento e que aceite o Minha Casa Minha Vida' pede raciocínio sobre várias relações
> encadeadas, não uma busca por palavra-chave. E terceiro, o usuário precisa de
> confiança e explicação: saber por que aquela recomendação, e não uma caixa-preta.
> Passo para o João Vitor, que mostra a nossa solução."

---

## João Vitor · Slides 4 a 5 (a ideia e o pipeline)

### Slide 4 · Ideia geral

> "Nossa solução é graph-first: toda resposta nasce do grafo. A regra de ouro é esta.
> O modelo de linguagem é a interface e escreve a resposta, mas quem manda é o grafo.
> Ele nunca é a fonte da verdade. O caminho é sempre fixo: a pergunta vira uma intenção,
> essa intenção dispara uma busca no grafo, expandimos a vizinhança, buscamos documentos
> quando faz sentido, montamos um contexto, e só então o modelo redige. Como o caminho
> é sempre o mesmo, dá para auditar, e cada resposta cita as entidades e relações que a
> sustentam."

### Slide 5 · Como funciona

> "Olhando por dentro, é esta figura. A interface fala com a API, que classifica a
> intenção e faz a recuperação antes da geração. Essa separação é o coração do projeto.
> A busca tem dois caminhos: o GraphRAG, que percorre o grafo no Memgraph com Cypher, e
> o RAG documental, que busca em uma base vetorial trechos de documentos, como as regras
> do MCMV e a Lei do Inquilinato. Os dois alimentam o construtor de contexto. Um detalhe
> importante: quando o grafo e um documento se contradizem, o grafo vence. Tudo isso é
> orquestrado com o LangGraph. Passo para o Luiz Filipe."

---

## Luiz Filipe · Slides 6 a 8 (por dentro do sistema)

### Slide 6 · Modelagem do conhecimento

> "Escolhemos a Trilha B, grafo de propriedades no Memgraph, porque o domínio é cheio
> de relações e não precisa de inferência formal de ontologia. O esquema gira em torno
> do nó Property e o liga a bairros, condomínios, construtoras, pontos de interesse,
> financiamento e perfis de usuário. Destaco três decisões. A primeira: amenidades são
> nós, não campos booleanos, então um imóvel herda as amenidades do condomínio
> percorrendo o grafo, sem copiar dado. A segunda: a proximidade é curada, a relação
> NEAR só existe quando a distância é de até 1500 metros. A terceira: o cliente está
> dentro do grafo, com personas e preferências como nós. E tudo é reprodutível: quem
> clona o repositório roda make seed e reconstrói o grafo."

### Slide 7 · Arquitetura e tecnologias

> "A arquitetura segue Clean Architecture. O núcleo depende de portas, que são
> interfaces como GraphRepository, DocumentRetriever e LLMClient, e nunca de uma
> tecnologia específica. Na prática, isso quer dizer que o modelo é trocável por
> configuração: usamos OpenAI, Gemini, Anthropic ou Ollama local sem mexer na lógica.
> A stack é a sugerida pela disciplina: Memgraph, Chroma, LangGraph, FastAPI e Streamlit.
> Tem ainda uma porta chamada EvidenceSource, que já deixa o caminho pronto para, no
> futuro, plugar um modelo de machine learning de preços sem refatorar o núcleo."

### Slide 8 · Fundamentação

> "Como a gente garante, na prática, que o sistema não inventa? São quatro travas. O
> Cypher é montado a partir de templates com parâmetros, então o texto do usuário nunca
> entra na consulta, o que também evita injeção. Um validador aceita só leitura e sempre
> aplica um LIMIT. Toda resposta cita as evidências, ou seja, as entidades, relações e
> documentos que usou, e informa um nível de confiança: Alto, Médio ou Baixo. E quando
> não recupera nenhuma evidência, o sistema assume que não sabe em vez de inventar. É
> isso que o Vinicius vai mostrar ao vivo."

---

## Vinicius · Slides 9 a 12 (demonstração e fechamento)

### Slide 9 · Demonstração ao vivo

> "Vou mostrar o sistema funcionando." **(faça a demo, veja o checklist abaixo)**
>
> Enquanto demonstra:
> - Primeira pergunta, "Apartamentos perto da UFPB até R$ 300 mil": "Além da resposta em
>   português, o painel mostra as entidades usadas, os relacionamentos, o caminho no
>   grafo e o Cypher que foi executado."
> - Segunda, "aceita financiamento pelo MCMV?": "Aqui entra o RAG documental, que traz o
>   trecho das regras do programa."
> - Fechamento com o caso de fora do escopo, "Imóveis em Campina Grande?": "A gente não
>   tem esse dado. Reparem que o sistema se recusa a inventar e marca confiança Baixa. É
>   a prova do contrato de fundamentação que o Luiz Filipe descreveu."

### Slide 10 · Resultados e limitações

> "Resumindo os resultados: nas perguntas dentro do escopo, as respostas são coerentes
> e totalmente rastreáveis até os nós e as arestas, e o caso de fora do escopo confirma
> que o sistema não alucina. Sendo honestos sobre os limites: a cobertura é só de João
> Pessoa e de uma base curada, a qualidade do texto depende do modelo, a geração de
> Cypher por template é segura mas menos flexível, e a avaliação ainda é qualitativa,
> sem métricas."

### Slide 11 · Conclusão e trabalhos futuros

> "Três aprendizados. Tratar amenidades e clientes como nós abre um raciocínio em vários
> passos que um filtro não faz. Separar a recuperação da geração, com citação
> obrigatória, é o que deixa o modelo auditável. E a inversão de dependências mantém o
> modelo e os bancos como peças trocáveis. Como próximos passos, queremos plugar o
> modelo de preços pela porta EvidenceSource, ampliar a cobertura para outras cidades e
> medir a recuperação com números."

### Slide 12 · Encerramento

> "Era isso. O código, o relatório e estes slides estão no repositório no GitHub.
> Obrigado, e estamos à disposição para as perguntas."

---

## Checklist da demonstração (antes de começar)

- [ ] Docker Desktop aberto e a stack de pé (`make demo`, ou `docker compose up`,
      seguido de `seed` e `index-docs`).
- [ ] LLM configurado no `.env` (OpenAI com chave, ou Ollama local com os modelos já
      baixados). Ter o plano B (vídeo gravado) pronto.
- [ ] Abas abertas: a interface em `localhost:8501` e, se for mostrar o grafo, o
      Memgraph Lab em `localhost:3000`.
- [ ] Perguntas de exemplo já testadas na máquina que vai apresentar.

## Perguntas prováveis da banca (respostas curtas)

- **Por que Trilha B e não RDF/OWL?** O domínio é cheio de relações e não precisa de
  inferência OWL. O grafo de propriedades integra direto com GraphRAG e com a geração
  de Cypher.
- **Como evitam alucinação?** Recuperação separada da geração, contexto fundamentado,
  citação obrigatória de evidências e recusa quando não há evidência (slide 8).
- **E se o grafo e um documento se contradizem?** O grafo tem precedência. É uma decisão
  de projeto registrada em ADR.
- **Isso não é um preditor de preços?** Não. Predição de preços está fora do escopo.
  Deixamos a porta EvidenceSource pronta para integrar um modelo no futuro.
- **Como garantem reprodutibilidade?** Scripts de carga idempotentes, `make seed` e
  imagens Docker fixadas. Qualquer pessoa reconstrói o grafo a partir de um clone limpo.
