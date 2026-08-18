# LABRI — Sistema de Monitoramento e Curadoria de Notícias para Relações Internacionais

> **Contexto**: Em um cenário de alta polarização midiática e viés editorial, profissionais de Relações Internacionais precisam de uma ferramenta que automatize o levantamento de notícias de fontes confiáveis, submeta cada matéria à avaliação qualitativa de um agente de IA e entregue um boletim diário em PDF com linguagem analítica — similar à que um humano especializado usaria.

---

## Decisões Confirmadas

| Aspecto | Escolha |
|---|---|
| Formato de saída | **PDF** |
| Modo de execução | **Manual** (roda quando a usuária quiser) |
| Detalhe por notícia | Título + Link + Data + Horário + **Resumo qualitativo** |
| Tipo de curadoria | **Agente de IA** (leitura e avaliação qualitativa — sem algoritmos de contagem ou classificação estatística) |

---

## Fontes Confirmadas (Fase 1)

| Veículo | URL | Perfil editorial |
|---|---|---|
| **DW Brasil** | [dw.com/pt-br/notícias](https://www.dw.com/pt-br/not%C3%ADcias/s-7111) | Internacional, financiado pelo Estado alemão, cobertura global plural |
| **Agência Brasil** | [agenciabrasil.ebc.com.br](https://agenciabrasil.ebc.com.br/) | Agência pública brasileira, perspectiva nacional com abertura internacional |
| **BBC News Brasil** | [bbc.com/portuguese](https://www.bbc.com/portuguese) | Internacional britânica, redação independente, alto padrão editorial |

---

## Arquitetura do Sistema: Fluxo em 3 Etapas com Agente de IA

```
╔══════════════════════════════════════════════════════════════════╗
║  ETAPA 1 — LEVANTAMENTO                                          ║
║  Coleta via RSS das 3 fontes → filtro das últimas 24h           ║
║  Saída: lista bruta de notícias (título, link, data, descrição)  ║
╚═════════════════════════════╦════════════════════════════════════╝
                              ↓
╔══════════════════════════════════════════════════════════════════╗
║  ETAPA 2 — CURADORIA POR AGENTE DE IA                            ║
║  Para CADA notícia: o agente lê o conteúdo completo             ║
║  e produz uma avaliação qualitativa estruturada                  ║
║  (sem contagem de palavras, sem algoritmos estatísticos)         ║
╚═════════════════════════════╦════════════════════════════════════╝
                              ↓
╔══════════════════════════════════════════════════════════════════╗
║  ETAPA 3 — GERAÇÃO DO BOLETIM EM PDF                             ║
║  Notícias curadas → template HTML → conversão para PDF           ║
║  Boletim salvo localmente com data/hora de geração               ║
╚══════════════════════════════════════════════════════════════════╝
```

---

## Etapa 1 — Levantamento (Coleta via RSS)

### Objetivo
Coletar automaticamente todas as notícias publicadas nas **últimas 24 horas** pelas três fontes, a partir do momento em que o programa for executado.

### Método: RSS Feed (protocolo público e estável)

| Fonte | RSS Feed |
|---|---|
| DW Brasil | `https://rss.dw.com/rdf/rss-pt-all` |
| Agência Brasil | `https://rss.ebc.com.br` |
| BBC Português | `https://feeds.bbci.co.uk/portuguese/rss.xml` |

### O que é capturado por notícia
- Título
- URL da matéria
- Data e horário de publicação
- Descrição/Lead (texto introdutório do RSS)
- Nome da fonte

### Filtro temporal
Após coleta, apenas notícias com `data_publicacao >= (hora_atual − 24h)` seguem para a Etapa 2.

---

## Etapa 2 — Curadoria por Agente de IA

### O que muda em relação à abordagem algorítmica

> [!IMPORTANT]
> Esta etapa **não usa** nenhum dos seguintes métodos:
> - Contagem de frequência de palavras-chave
> - Identificação automática de entidades (NER)
> - Classificadores estatísticos ou de ML supervisionado
> - Análise de sentimento por pontuação numérica
>
> Em vez disso, um **agente de linguagem (LLM)** lê o conteúdo de cada notícia e produz uma avaliação em linguagem natural, da mesma forma que uma leitora especializada em RI faria.

### Funcionamento do agente

Para cada notícia coletada, o agente:

1. **Lê o conteúdo integral** da matéria (acessa a URL e extrai o texto do artigo)
2. **Avalia qualitativamente** com base em perguntas estruturadas:

> [!IMPORTANT]
> **Princípio orientador do agente**: Política interna e política externa são dimensões interligadas. Ações, declarações e posicionamentos de líderes, partidos e instituições nacionais **revelam orientações, valores e tendências** que se projetam no sistema internacional. O agente deve avaliar notícias de política doméstica **através da lente das RI** — perguntando não apenas "o que aconteceu?", mas "o que isso sinaliza para a inserção internacional deste país?"

```
Para esta notícia, o agente responde internamente:

- Sobre o que trata esta matéria? É um evento internacional direto
  ou um evento doméstico com implicações externas?

- Se for política doméstica: o que esse evento revela sobre a
  orientação de política externa do governo ou ator envolvido?
  (Ex: postura de um presidente, votação no parlamento, decisão
  judicial, movimentos sociais com repercussão externa)

- Quais atores estão envolvidos (estados, líderes, organizações,
  partidos) e qual é seu peso no sistema internacional?

- Qual é o contexto geopolítico ou institucional mais amplo
  ao qual esta notícia se conecta?

- Qual é o tom editorial aparente desta fonte sobre o tema?

- Esta matéria é jornalismo factual, análise/opinião, ou
  conteúdo de menor relevância para RI?

- Qual é o nível de relevância para uma profissional de RI?
  (Alta / Média / Baixa — sempre com justificativa)

- Existe convergência com outras fontes coletadas sobre o mesmo tema?
```

3. **Produz uma ficha estruturada** com os seguintes campos:

```
FICHA DE NOTÍCIA
─────────────────────────────────────────
Título:         [título original]
Fonte:          [DW / BBC / Agência Brasil]
Data:           [dd/mm/aaaa]
Horário:        [hh:mm]
Link:           [URL original]
─────────────────────────────────────────
Resumo:         [Parágrafo de 3-5 linhas escrito pelo agente,
                 contextualizando a notícia para um profissional de RI.
                 Se for política doméstica, o resumo deve explicitar
                 as implicações ou sinalizações para a política externa.]
─────────────────────────────────────────
Natureza:       [Internacional direta / Doméstica com implicação externa]
Tema RI:        [Ex: Política Externa Brasileira, Geopolítica,
                 Economia Global, Direitos Humanos, Política Doméstica
                 com Projeção Internacional, Meio Ambiente...]
Tipo:           [Jornalismo factual / Análise-opinião / Feed leve]
Relevância:     [Alta / Média / Baixa — com justificativa]
Perfil editorial da fonte: [Comentário sobre o ângulo adotado pela fonte]
Convergência:   [Sim — também coberto por X / Não]
─────────────────────────────────────────
```

### O que o agente NÃO faz
- Não atribui pontuação numérica baseada em algoritmo
- Não classifica por frequência de ocorrência de termos
- Não usa dicionários pré-definidos de palavras-chave
- Não produz gráficos ou visualizações estatísticas

### O que o agente FAZ
- Lê e compreende o texto como um leitor humano
- Considera contexto, subtexto e relações entre atores
- Identifica qual perspectiva editorial a fonte está adotando
- Escreve o resumo em linguagem profissional para RI
- Avalia relevância com base em raciocínio, não em métricas

### API utilizada
O agente é alimentado pela **API do Google Gemini** (modelo Gemini 1.5 Flash ou Pro, dependendo do volume de notícias). A chave de API é configurada uma vez no arquivo de configuração local. O custo estimado para ~30–60 notícias/dia é mínimo ou zero dentro da cota gratuita.

---

## Etapa 3 — Geração do Boletim em PDF

### Estrutura do boletim

```
╔══════════════════════════════════════════╗
║  📰  BOLETIM LABRI                       ║
║  15 de agosto de 2026 | gerado às 09:42  ║
╠══════════════════════════════════════════╣
║  DESTAQUES DO DIA                        ║
║  (notícias de alta relevância e/ou       ║
║   cobertura convergente entre fontes)    ║
╠══════════════════════════════════════════╣
║  POR TEMA                                ║
║  → Geopolítica & Conflitos               ║
║  → Política Internacional                ║
║  → Economia Global                       ║
║  → Meio Ambiente & Clima                 ║
║  → Direitos Humanos                      ║
║  → Brasil no Mundo                       ║
║  → Política Doméstica c/ Projeção Ext.   ║
╠══════════════════════════════════════════╣
║  NOTA EDITORIAL                          ║
║  Perfil das fontes utilizadas nesta      ║
║  edição e comentário sobre convergências ║
╚══════════════════════════════════════════╝
```

### Por notícia no boletim
Cada notícia aparece como um **cartão visual** com:

```
┌─────────────────────────────────────────────────────────┐
│  [🔵 DW BRASIL]   15/08/2026 · 08:31                    │  ← badge colorido por veículo
│                                                         │
│  Trump ameaça declarar Estreito de Ormuz território EUA │  ← título em negrito
│  agenciabrasil.ebc.com.br/internacional/...             │  ← link clicável
│                                                         │
│  A declaração do presidente norte-americano ocorre em   │
│  meio a crescentes tensões no Golfo Pérsico...          │  ← resumo do agente (3–5 linhas)
│                                                         │
│  Natureza: Internacional direta                         │
│  Tema: Geopolítica & Conflitos                          │
│  Relevância: ● Alta — ponto de inflexão no controle... │
└─────────────────────────────────────────────────────────┘
```

**Badge de veículo por cor:**
| Veículo | Cor do badge |
|---|---|
| 🔵 DW Brasil | Azul |
| 🟢 Agência Brasil | Verde |
| 🔴 BBC News Brasil | Vermelho |

> [!NOTE]
> O badge colorido aparece em **todo item do boletim**, tanto nos Destaques do Dia quanto nas seções temáticas — garantindo que a origem da informação seja sempre imediatamente identificável, o que é essencial para a análise de viés.

### Geração técnica do PDF
O boletim é gerado seguindo esta cadeia:

```
Fichas JSON das notícias curadas
        ↓
Template HTML estilizado (Jinja2)
        ↓
PDF via biblioteca WeasyPrint (Python)
        ↓
Arquivo salvo em: LABRI/output/boletins/boletim_AAAA-MM-DD_HHmm.pdf
```

> [!NOTE]
> O PDF é gerado localmente, sem dependência de serviço externo. Cada execução cria um arquivo com data e hora no nome, permitindo arquivo histórico.

---

## Stack Tecnológica

| Componente | Tecnologia | Motivo |
|---|---|---|
| Linguagem | **Python 3.11+** | Ecossistema robusto para todas as etapas |
| Coleta RSS | `feedparser` | Biblioteca confiável e bem mantida |
| Acesso ao conteúdo das matérias | `httpx` + `BeautifulSoup4` | Leitura do artigo completo para o agente |
| Agente de IA | **Google Gemini API** (`google-generativeai`) | LLM para avaliação qualitativa |
| Template do boletim | `Jinja2` | Geração de HTML estruturado |
| Conversão PDF | `WeasyPrint` | PDF de alta qualidade a partir de HTML |
| Configuração | `PyYAML` | Arquivo de config legível |
| Armazenamento local | JSON + pasta `output/` | Simples, sem banco de dados |

---

## Estrutura de Arquivos do Projeto

```
LABRI/
│
├── labri.py                    ← Ponto de entrada: roda tudo em sequência
├── config.yaml                 ← Chave de API, fontes, preferências
│
├── collectors/
│   ├── rss_collector.py        ← Coleta e filtra RSS das 3 fontes
│   └── article_reader.py      ← Acessa a URL e extrai texto da matéria
│
├── agent/
│   └── curator.py             ← Envia cada notícia ao Gemini e recebe ficha
│
├── generators/
│   ├── bulletin_builder.py    ← Monta estrutura do boletim a partir das fichas
│   ├── html_renderer.py       ← Renderiza template HTML
│   └── templates/
│       └── boletim.html       ← Template visual do boletim
│
├── data/
│   ├── raw/                   ← Notícias brutas coletadas (JSON)
│   └── curated/               ← Fichas curadas pelo agente (JSON)
│
└── output/
    └── boletins/              ← PDFs gerados
        └── boletim_2026-08-15_0942.pdf
```

---

## Fluxo de Execução (visão da usuária)

```
A usuária abre o terminal e digita:
  python labri.py

O programa exibe:
  [1/3] Coletando notícias das últimas 24h...
        ✓ DW Brasil: 12 notícias
        ✓ Agência Brasil: 8 notícias
        ✓ BBC Português: 15 notícias
        Total: 35 notícias

  [2/3] Agente avaliando cada notícia...
        ✓ Notícia 1/35: Trump e o Estreito de Ormuz → Alta relevância
        ✓ Notícia 2/35: Terremoto na Indonésia → Média relevância
        ... (continua para todas as notícias)

  [3/3] Gerando boletim em PDF...
        ✓ Boletim salvo em: output/boletins/boletim_2026-08-15_0942.pdf

A usuária abre o PDF e lê o boletim curado.
```

---

## Roadmap de Fases

### Fase 1 — MVP Funcional *(prioridade atual)*
- [ ] Configurar ambiente Python e dependências
- [ ] Implementar coleta RSS das 3 fontes com filtro de 24h
- [ ] Implementar leitura do conteúdo integral das matérias
- [ ] Integrar agente Gemini para avaliação qualitativa de cada notícia
- [ ] Criar template HTML do boletim
- [ ] Gerar PDF com WeasyPrint

### Fase 2 — Refinamento da Curadoria
- [ ] Aprimorar o prompt do agente com instruções mais específicas para RI
- [ ] Identificar e destacar convergências entre fontes automaticamente
- [ ] Adicionar seção "Nota Editorial" ao boletim (análise das fontes desta edição)
- [ ] Arquivo histórico de boletins em pasta organizada por mês

### Fase 3 — Expansão e Personalização
- [ ] Inclusão de novas fontes (ex: Reuters, Al Jazeera, Le Monde Diplomatique)
- [ ] Configuração de temas prioritários personalizáveis no `config.yaml`
- [ ] Interface web local simples para visualizar e baixar boletins anteriores

---

## Plano de Verificação

### Testes na Fase 1
- Confirmar que os 3 RSS feeds retornam artigos com data/hora válidos
- Verificar que o filtro de 24h descarta notícias mais antigas corretamente
- Avaliar manualmente 5 resumos gerados pelo agente e comparar com a leitura humana das matérias
- Confirmar que o PDF é gerado corretamente e que os links são clicáveis

### Validação qualitativa
- A usuária lê uma edição completa do boletim e avalia se os resumos do agente refletem adequadamente o conteúdo das matérias
- Checar se notícias de alta relevância para RI foram identificadas corretamente pelo agente
