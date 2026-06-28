# Proposta de Pesquisa e Protocolo Experimental: Análise Exploratória e Governança Semântica do Fórum BR-IA-HC

## 1. Introdução e Contextualização do Problema
O avanço da Inteligência Artificial (IA) e da Computação de Alto Desempenho (HPC) no cenário brasileiro tem sido impulsionado por discussões densas e estratégicas que envolvem esferas governamentais, acadêmicas e o setor privado. Eventos de grande porte, como o **Fórum Brasileiro de IA e Computação de Alto Desempenho**, concentram centenas de horas de debates, dores de mercado, propostas de fomento e direcionamentos tecnológicos. 

Contudo, este vasto conhecimento frequentemente permanece "sepultado" em arquivos de streaming de vídeo de longa duração, gerando um problema clássico de assimetria e inacessibilidade da informação. A recuperação de conhecimento específico e a auditoria dessas discussões tornam-se inviáveis sem um processo estruturado de Engenharia de Dados. 

Para resolver esse gargalo, esta proposta estabelece um protocolo de **Análise Exploratória de Dados Textuais (Hypertext/NLP EDA)** com rigor quase científico. O ecossistema é construído de forma 100% local e autocontida, garantindo soberania de dados, privacidade e custo zero de infraestrutura de nuvem, utilizando o poder de processamento da arquitetura de Memória Unificada da Apple (SoC M3 Ultra, 128GB).

---

## 2. Objetivos da Análise Exploratória (EDA)
Diferente de uma revisão teórica convencional, esta análise exploratória adota uma abordagem empírica orientada a dados para mapear, auditar e extrair inteligência do *corpus* textual gerado a partir do evento. Os objetivos centrais são:

1. **Mapeamento de Relevância Estatística e Dispersão Temática (Recuperação de Informação):** Quantificar e isolar os termos e jargões dominantes de cada dia do evento. A meta é discernir o ruído linguístico trivial da terminologia técnica de alto valor, identificando padrões de especialização por meio de métricas de frequência e relevância cruzada.
2. **Identificação de Atores e Soberania Tecnológica (NER Preditivo):** Catalogar e extrair sistematicamente entidades nomeadas específicas — com foco em Organizações (`ORG`), Localidades (`LOC`) e Termos Diversos/Produtos (`MISC`). Isso permitirá mapear a rede de influência, as instituições de fomento e as tecnologias (como GPUs específicas) mais citadas pelos painelistas.
3. **Controle de Qualidade de Dados e Validação Cega (Reference-Free QA):** Validar a integridade estrutural e gramatical da transcrição automatizada (STT) sem depender de uma transcrição humana de referência (*Ground Truth*), identificando anomalias acústicas, alucinações de hardware e loops de repetição de forma determinística.

---

## 3. Metodologia e Arquitetura do Data Pipeline
O fluxo de processamento de dados segue o padrão de arquitetura **Medallion Pipeline**, dividindo o ciclo de vida do dado em três camadas lógicas de maturidade e governança:

```
+------------------+      +-------------------+      +-------------------+      +-----------------+
|   Áudio Bruto    | ---> |   Camada Bronze   | ---> |   Camada Silver   | ---> |   Camada Gold   |
| (Streaming MP3)  |      |   (Whisper v3)    |      |    (Audit / NER)  |      | (Insights/RAG)  |
+------------------+      +-------------------+      +-------------------+      +-----------------+
```

### 3.1. Camada Bronze (Raw Ingestion)
* **Ação:** Ingestão dos arquivos de áudio digital bruto (`.mp3`) correspondentes aos quatro dias do Fórum.
* **Processamento:** Transcrição ponta a ponta utilizando o modelo de fundação **Whisper `large-v3`** acelerado nativamente via Metal Performance Shaders (**MPS** / PyTorch).
* **Output:** Arquivos de texto brutos contendo marcas cronológicas de contexto (Timestamps) e o fluxo textual sem formatação (`diaXX_inteiro_final.txt`).

### 3.2. Camada Silver (Trusted & Enriched)
* **Ação:** Tratamento estrutural, limpeza e enriquecimento preditivo dos dados.
* **Processamento 1 (Data Quality):** Avaliação cognitiva cega dos blocos do texto em janelas cronológicas utilizando o modelo de fronteira **`Qwen3.5-27B-4bit`** executado nativamente através do framework **MLX** no Metal. O modelo atua como *LLM-as-a-Judge*, pontuando a consistência sintática e detectando loops de tokens.
* **Processamento 2 (Feature Extraction):** Aplicação do modelo preditivo tradicional de Processamento de Linguagem Natural **`spaCy`** (pipeline `pt_core_news_lg`) para a extração automatizada de Entidades Nomeadas (NER) e cálculo estatístico de matrizes de relevância vocabular.
* **Output:** Arquivos estruturados em JSON contendo a telemetria de qualidade e bases textuais normalizadas livres de timestamps para consumo analítico.

### 3.3. Camada Gold (Business Intelligence & Insights)
* **Ação:** Consolidação semântica e síntese de alto nível.
* **Processamento:** Segmentação temática com base nas tags extraídas e aplicação de inferência contextualizada (Prompt Engineering especializado) para gerar relatórios executivos estruturados em Markdown. Esta camada prepara o terreno definitivo para indexação vetorial (RAG) e orquestração de agentes de busca baseados em papéis (*Role-Based Agents*).

---

## 4. Hipóteses Científicas e Resultados Esperados

Para validar a eficácia e o rigor da análise exploratória, o projeto testará de forma empírica as seguintes hipóteses:

### H1: Hipótese Estatística de RI (Term Frequency / Document Isolation)
> **Premissa:** A distribuição de pesos estatísticos de termos calculados via TF-IDF (*Term Frequency-Inverse Document Frequency*) e a ocorrência de N-Grams serão significativamente distintas entre os dias do evento, permitindo isolar a especialização temática de cada painel sem a necessidade de rotulagem manual.
* **Métrica de Sucesso:** Identificação clara de polarização terminológica (ex: maior peso para termos de *Políticas Públicas e Fomento* no Dia 1 versus maior peso para *Infraestrutura de Hardware e Redes* nos dias 3 e 4).

### H2: Hipótese de Machine Learning Tradicional (NER Precision)
> **Premissa:** O modelo preditivo tradicional de Reconhecimento de Entidades Nomeadas (`spaCy (pt_core_news_lg)`) é capaz de catalogar as instituições e ecossistemas de software do fórum de forma eficiente, apresentando uma taxa de falsos-positivos inferior a 10% quando comparada a uma curadoria manual por amostragem.
* **Métrica de Sucesso:** Geração de um dicionário controlado, inequívoco e limpo contendo acrônimos estratégicos (ex: LNCC, MCTI, RNP, FINEP) e tecnologias associadas (ex: H100, CUDA, A100).

### H3: Hipótese de Engenharia de Infraestrutura (Hardware & Silício)
> **Premissa:** Cargas de trabalho contínuas deNLP auto-regressivas de longa duração sofrem gargalos severos de throughput no ecossistema Apple Silicon devido à fragmentação de memória virtual do backend MPS e à ativação do *Dynamic Thermal Throttling*. Esse comportamento pode ser mitigado de forma determinística por técnicas de flush físico do barramento de memória.
* **Métrica de Sucesso:** Demonstração empírica da recuperação do throughput de processamento (retorno do patamar crítico de ~18–73 frames/s para a taxa nominal de 1.100+ frames/s) através do acionamento coordenado de comandos do sistema operacional (`sudo purge`) e coleta de telemetria de hardware (`powermetrics`).

---

## 5. Cronograma de Execução e Entregáveis

```
+---------------------------------------------------------------------------------+
| MÊS / FASE  | ATIVIDADE / ENTREGÁVEL                                            |
+-------------+-------------------------------------------------------------------+
| Fase 1      | Ingestão e Transcrição das 40h de áudio (Camada Bronze)           |
| (Concluída) | Entregável: Arquivos .txt consolidados dos Dias 1, 2, 3 e 4.      |
+-------------+-------------------------------------------------------------------+
| Fase 2      | Auditoria de Data Quality via MLX (Qwen3.5-27B)                   |
| (Atual)     | Entregável: JSONs de telemetria e Relatórios de Exceções.         |
+-------------+-------------------------------------------------------------------+
| Fase 3      | Extração de NLP Clássico e Machine Learning (TF-IDF, N-Grams, NER)|
| (A seguir)  | Entregável: Tabelas estatísticas de termos e mapa de entidades.   |
+-------------+-------------------------------------------------------------------+
| Fase 4      | Consolidação de Insights e Publicação Técnica                     |
| (Final)     | Entregável: Relatório Gold em Markdown e Post Técnico Científico. |
+---------------------------------------------------------------------------------+
```

---
Este documento técnico rege as diretrizes de desenvolvimento do repositório `forum-BR-IA-HC` e serve como fundamentação metodológica para todas as implementações contidas na pasta `scripts/`.