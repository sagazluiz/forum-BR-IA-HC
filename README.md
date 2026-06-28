# Fórum Brasileiro de IA e Computação de Alto Desempenho

Projeto experimental de transcrição, validação textual e mineração semântica a partir de aproximadamente 40 horas de palestras do **Fórum Brasileiro de IA e Computação de Alto Desempenho**, disponíveis no YouTube.

A ideia central foi montar um pipeline local para transformar áudio longo em uma base textual analisável, usando Whisper para transcrição e uma sequência de scripts Python para avaliar qualidade do corpus, extrair entidades, medir relevância temática e produzir uma camada executiva de análise sobre gargalos de infraestrutura, governança e mercado.

## Fontes

Os quatro dias do evento foram baixados a partir dos vídeos:

- Dia 1: https://www.youtube.com/watch?v=u4Y_IfUyPT8
- Dia 2: https://www.youtube.com/watch?v=cB6CqDJk7SM
- Dia 3: https://www.youtube.com/watch?v=sDsw_1CrmL0
- Dia 4: https://www.youtube.com/watch?v=bo8MH_w5koY

Exemplo de extração de áudio:

```bash
yt-dlp -x --audio-format mp3 "https://www.youtube.com/watch?v=bo8MH_w5koY"
```

Os áudios completos ficam em `dados/raw/`. As transcrições finais ficam em `dados/processed/` e os artefatos analíticos em `dados/processed/metrics/`.

## Visão Técnica

O projeto está organizado como um pipeline em camadas:

| Camada | Objetivo | Principais arquivos |
| --- | --- | --- |
| Raw | Áudios baixados do YouTube e recortes de teste | `dados/raw/*.mp3` |
| Bronze/Silver | Transcrições com timestamps e texto normalizado para análise | `dados/processed/dia*_inteiro_final.txt` |
| Métricas | Qualidade textual, TF-IDF, NER, coocorrência e visualizações | `dados/processed/metrics/*` |
| Gold | Entidades curadas, taxonomia de atrito e sumário executivo | `entidades_curadas_gold.csv`, `taxonomia_atrito_cognitivo_real.csv`, `sumario_executivo_forum_2026.md` |

O pipeline combina:

- **Whisper large-v3** para transcrição em português.
- **PyTorch/MPS** para aceleração em Apple Silicon quando disponível.
- **spaCy `pt_core_news_lg`** para reconhecimento de entidades nomeadas.
- **NLTK** e stopwords customizadas para redução de ruído de linguagem falada.
- **scikit-learn** para TF-IDF e n-gramas.
- **pandas**, **matplotlib**, **seaborn** e **squarify** para tabelas e visualizações.
- **MLX/MLX-LM** com `mlx-community/Qwen3.5-27B-4bit` para classificação cognitiva local e geração do sumário executivo.

## Transcrição

O script [`scripts/01_transcript.py`](scripts/01_transcript.py) executa a transcrição de um dia completo usando o modelo `large-v3` do Whisper.

Pontos técnicos relevantes:

- Seleção automática de dispositivo: `mps` quando disponível, senão `cpu`.
- Força `torch.float32` e `fp16=False` para evitar instabilidade numérica em MPS.
- Usa `condition_on_previous_text=False` para reduzir loops e contaminação entre blocos.
- Ajusta thresholds de compressão e silêncio para mitigar repetições e segmentos ruidosos.
- Persiste a saída com timestamps por segmento:

```text
[0000.00s -> 0012.34s] Texto transcrito...
```

Arquivos finais observados:

- `dados/processed/dia01_inteiro_final.txt`
- `dados/processed/dia02_inteiro_final.txt`
- `dados/processed/dia03_inteiro_final.txt`
- `dados/processed/dia04_inteiro_final.txt`

Volume atual da base transcrita:

| Documento | Palavras | Vocabulário único | Riqueza lexical | Densidade lexical |
| --- | ---: | ---: | ---: | ---: |
| Dia 1 | 55.995 | 5.915 | 10,56% | 39,89% |
| Dia 2 | 51.849 | 5.928 | 11,43% | 40,42% |
| Dia 3 | 52.725 | 5.856 | 11,11% | 40,79% |
| Dia 4 | 26.206 | 3.725 | 14,21% | 39,85% |

Total aproximado: **186.775 palavras transcritas**.

## Testes de Recorte de Áudio

Antes do processamento completo, foram criados recortes do Dia 1 para teste de estresse e validação de qualidade:

```bash
ffmpeg -ss 00:55:00 -to 01:10:00 -i "dados/raw/Fórum Brasileiro de IA e Computação de Alto Desempenho - Dia 1 [u4Y_IfUyPT8].mp3" -c copy dados/raw/slice1.mp3
ffmpeg -ss 02:45:00 -to 02:50:00 -i "dados/raw/Fórum Brasileiro de IA e Computação de Alto Desempenho - Dia 1 [u4Y_IfUyPT8].mp3" -c copy dados/raw/slice2.mp3
ffmpeg -ss 03:40:00 -to 03:50:00 -i "dados/raw/Fórum Brasileiro de IA e Computação de Alto Desempenho - Dia 1 [u4Y_IfUyPT8].mp3" -c copy dados/raw/slice3.mp3
```

Concatenação dos trechos:

```bash
echo "file 'slice1.mp3'" > dados/raw/lista.txt
echo "file 'slice2.mp3'" >> dados/raw/lista.txt
echo "file 'slice3.mp3'" >> dados/raw/lista.txt

cd dados/raw/
ffmpeg -f concat -safe 0 -i lista.txt -c copy audio_teste_estresse.mp3
rm slice1.mp3 slice2.mp3 slice3.mp3 lista.txt
cd ../..
```

## Qualidade Intrínseca do Corpus

O script [`scripts/02_validacao_qualidade_intrinsica.py`](scripts/02_validacao_qualidade_intrinsica.py) mede propriedades básicas da transcrição:

- Total de palavras.
- Vocabulário único.
- Type-token ratio, chamado no projeto de riqueza lexical.
- Densidade lexical, removendo stopwords do português e stopwords do spaCy.
- Contagem de acrônimos em caixa alta.
- Detecção simples de tags de hardware por regex, como `H100` ou `A100`.

Artefatos gerados:

- `dados/processed/metrics/telemetria_qualidade_intrinsica.csv`
- `dados/processed/metrics/dashboard_qualidade_intrinsica.png`

Essa etapa funciona como um controle de sanidade do corpus: ela não mede acurácia palavra a palavra contra referência humana, mas ajuda a identificar densidade informacional, volume, presença de termos técnicos e estabilidade lexical entre os dias.

## Mineração Semântica

Os scripts [`scripts/03_mineracao_semantica_ner.py`](scripts/03_mineracao_semantica_ner.py) e [`scripts/03b_ngrams_e_ner_detalhado.py`](scripts/03b_ngrams_e_ner_detalhado.py) extraem sinais semânticos do corpus.

### TF-IDF

O TF-IDF usa unigramas e bigramas com `max_features=500`, removendo stopwords padrão e uma lista adicional de ruídos típicos de fala transcrita, como "gente", "acho", "né", "tá", "vamos" e outros marcadores conversacionais.

Artefatos:

- `dados/processed/metrics/matriz_relevancia_tfidf.csv`
- `dados/processed/metrics/assinatura_tematica_tfidf.png`

Termos de maior peso observados por dia:

| Documento | Principais termos TF-IDF |
| --- | --- |
| Dia 1 | `brasil`, `ia`, `mundo`, `empresas`, `empresa` |
| Dia 2 | `ia`, `brasil`, `dados`, `inteligência`, `tecnologia` |
| Dia 3 | `dados`, `ia`, `tecnologia`, `brasil`, `ciência` |
| Dia 4 | `pesquisa`, `piauí`, `brasil`, `tecnologia`, `inovação` |

### NER

O reconhecimento de entidades nomeadas usa `spaCy` com o modelo `pt_core_news_lg`, filtrando principalmente entidades `ORG`, `LOC` e `MISC`.

Artefatos:

- `dados/processed/metrics/entidades_nomeadas_mapeadas.csv`
- `dados/processed/metrics/redes_atores_ner.png`

A base bruta de NER possui mais de 4 mil registros de entidades extraídas.

## Coocorrência e Curadoria Gold

O script [`scripts/04_analise_coocorrencia_grafos.py`](scripts/04_analise_coocorrencia_grafos.py) calcula uma matriz de coocorrência entre as entidades mais frequentes. A implementação atual cruza presença por dia, não por janela fina de parágrafo ou segmento, então o resultado deve ser lido como proximidade temática ampla.

Artefato:

- `dados/processed/metrics/matriz_coocorrencia_gold.png`

O script [`scripts/05_curadoria_cauda_longa.py`](scripts/05_curadoria_cauda_longa.py) cria uma camada curada de entidades. Ele aplica:

- Mapeamento de sinônimos.
- Correções de erros fonéticos comuns do Whisper, como variações de `SINAPAD`.
- Normalização de instituições, tecnologias e entidades de mercado.
- Classificação em quadrantes estratégicos.

Quadrantes usados:

- Instituições e Fomento.
- Infraestrutura e Tecnologia.
- Centros de Execução e HPC.
- Verticais de Aplicação (Mercado).
- Contexto Geopolítico e Regional.
- Outros / Não Classificados.

Entidades com maior volume na camada curada:

| Quadrante | Entidades em destaque |
| --- | --- |
| Instituições e Fomento | `MCTI` (117), `RNP` (49), `UNICAMP` (42), `FINEP` (34) |
| Centros de Execução e HPC | `SINAPAD` (86), `INSTITUTO ELDORADO` (76), `LNCC` (52), `INPE` (48) |
| Infraestrutura e Tecnologia | `LLM` (47), `AMD` (46), `NVIDIA` (40), `GPT / CHATGPT` (13) |
| Contexto Geopolítico e Regional | `CHINA` (45), `CAMPINAS` (35), `AMAZÔNIA` (27), `PIAUÍ` (26) |

Artefato:

- `dados/processed/metrics/entidades_curadas_gold.csv`

O script [`scripts/06_visualizacao_gold_treemap.py`](scripts/06_visualizacao_gold_treemap.py) transforma essa camada em uma visualização executiva:

- `dados/processed/metrics/treemap_arquitetura_mercado.png`

## Análise de Atrito Técnico

Há duas abordagens complementares para identificar gargalos, dores de mercado e atritos institucionais.

### Heurística por palavras-chave

O script [`scripts/07_analise_qualitativa_atrito.py`](scripts/07_analise_qualitativa_atrito.py) usa entidades âncora e vetores de dor definidos manualmente:

- `V1`: Dependência de importação / custo de hardware.
- `V2`: Gargalo energético / infraestrutura de data center.
- `V3`: Escassez de mão de obra / retenção de talentos.
- `V4`: Burocracia / contingenciamento público.

Entidades âncora:

- `NVIDIA`
- `AMD`
- `MCTI`
- `SINAPAD`
- `PETROBRAS`
- `LNCC`

Artefato:

- `dados/processed/metrics/taxonomia_atrito_qualitativo.png`

### Classificação cognitiva com LLM local

O script [`scripts/08_analise_cognitiva_gold.py`](scripts/08_analise_cognitiva_gold.py) usa `mlx-lm` e o modelo `mlx-community/Qwen3.5-27B-4bit` para classificar janelas de contexto associadas às entidades âncora.

O prompt força saída JSON com:

```json
{
  "categoria_dor": "V1, V2, V3, V4 ou Nenhuma",
  "analise_contextual": "síntese curta do gargalo",
  "evidencia_texto": "trecho usado como evidência"
}
```

Essa etapa gerou 313 análises estruturadas no artefato:

- `dados/processed/metrics/taxonomia_atrito_cognitivo_real.csv`

O script [`scripts/09_plot_atrito_cognitivo.py`](scripts/09_plot_atrito_cognitivo.py) transforma a classificação em gráfico de barras empilhadas:

- `dados/processed/metrics/taxonomia_atrito_cognitivo_final.png`

## Sumário Executivo

O script [`scripts/10_sumario_executivo_gold.py`](scripts/10_sumario_executivo_gold.py) usa a base cognitiva filtrada para gerar um relatório em Markdown com:

- descobertas críticas;
- matriz de atritos e evidências;
- recomendações estratégicas.

Artefato final:

- `dados/processed/metrics/sumario_executivo_forum_2026.md`

Esse arquivo deve ser tratado como uma síntese assistida por LLM, derivada dos trechos classificados. Para publicação externa, é recomendável revisar as evidências manualmente, corrigir eventuais inferências fortes demais e separar claramente o que é dado extraído do que é interpretação analítica.

## Como Executar

Ambiente sugerido:

- Python 3.11+
- `ffmpeg`
- `yt-dlp`
- Ambiente com Apple Silicon para as etapas com MPS/MLX, embora parte do pipeline rode em CPU.

Instalação base:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m spacy download pt_core_news_lg
```

Dependências usadas nos scripts, além do que pode estar no `requirements.txt` atual:

- `openai-whisper`
- `torch`
- `spacy`
- `nltk`
- `pandas`
- `scikit-learn`
- `matplotlib`
- `seaborn`
- `squarify`
- `mlx`
- `mlx-lm`

Execução típica:

```bash
python scripts/01_transcript.py
python scripts/02_validacao_qualidade_intrinsica.py
python scripts/03_mineracao_semantica_ner.py
python scripts/03b_ngrams_e_ner_detalhado.py
python scripts/04_analise_coocorrencia_grafos.py
python scripts/05_curadoria_cauda_longa.py
python scripts/06_visualizacao_gold_treemap.py
python scripts/07_analise_qualitativa_atrito.py
python scripts/08_analise_cognitiva_gold.py
python scripts/09_plot_atrito_cognitivo.py
python scripts/10_sumario_executivo_gold.py
```

Observação: `scripts/01_transcript.py` está configurado manualmente para um arquivo de entrada e saída por vez. Para reprocessar outro dia, ajuste `audio_input` e `output_txt` no script.

## Artefatos Gerados

Principais saídas consolidadas:

| Arquivo | Descrição |
| --- | --- |
| `telemetria_qualidade_intrinsica.csv` | Métricas de volume, riqueza lexical, densidade, acrônimos e tags de hardware |
| `dashboard_qualidade_intrinsica.png` | Painel visual de qualidade textual |
| `matriz_relevancia_tfidf.csv` | Termos mais relevantes por dia |
| `assinatura_tematica_tfidf.png` | Visualização da assinatura temática |
| `entidades_nomeadas_mapeadas.csv` | Entidades brutas extraídas por NER |
| `redes_atores_ner.png` | Top organizações e instituições detectadas |
| `matriz_coocorrencia_gold.png` | Heatmap de coocorrência semântica |
| `entidades_curadas_gold.csv` | Entidades normalizadas e classificadas em quadrantes |
| `treemap_arquitetura_mercado.png` | Treemap executivo dos quadrantes |
| `taxonomia_atrito_qualitativo.png` | Atrito por heurística de palavras-chave |
| `taxonomia_atrito_cognitivo_real.csv` | Classificação por LLM local com evidências |
| `taxonomia_atrito_cognitivo_final.png` | Visualização final dos vetores de atrito |
| `sumario_executivo_forum_2026.md` | Síntese executiva gerada a partir da camada Gold |

## Limitações Metodológicas

Este projeto é uma análise computacional exploratória, não uma transcrição certificada nem uma auditoria formal do evento.

Limitações importantes:

- O Whisper pode cometer erros fonéticos em siglas, nomes próprios, instituições e termos técnicos.
- Não há comparação sistemática contra transcrição humana de referência.
- A coocorrência atual é agregada por documento/dia, não por janelas semânticas refinadas.
- A NER do spaCy pode classificar incorretamente instituições, localidades e termos técnicos.
- A camada Gold reduz ruído com regras manuais, mas ainda mantém uma cauda longa de entidades não classificadas.
- A análise cognitiva com LLM local pode produzir inferências plausíveis, mas exige revisão humana antes de publicação.
- O sumário executivo é uma peça interpretativa gerada a partir de evidências extraídas; não deve ser apresentado como fala literal do evento sem checagem.

## Possíveis Evoluções

- Parametrizar `scripts/01_transcript.py` por CLI para processar todos os dias sem edição manual.
- Consolidar as dependências reais em `pyproject.toml`.
- Criar um único orquestrador de pipeline com etapas reexecutáveis.
- Usar janelas temporais ou parágrafos para coocorrência, em vez de agregação por dia.
- Adicionar amostragem manual de qualidade da transcrição com WER/CER em trechos revisados.
- Exportar um dataset final documentado para uso em RAG.
- Criar notebooks ou dashboards interativos para exploração das entidades, temas e atritos.

## Leitura para Texto no Medium

Este projeto pode ser narrado como um estudo de caso sobre transformar vídeo longo em inteligência analítica:

1. Coleta dos vídeos públicos e extração dos áudios.
2. Testes de recorte para calibrar estabilidade do Whisper.
3. Transcrição dos quatro dias com salvaguardas contra loops e alucinações.
4. Construção de uma camada textual analisável.
5. Medição de qualidade intrínseca do corpus.
6. Extração de temas, entidades e relações.
7. Curadoria da cauda longa de entidades técnicas e institucionais.
8. Classificação de gargalos com uma LLM local.
9. Geração de um sumário executivo como artefato final de conhecimento.

A tese técnica que emerge do pipeline é que transcrição não é o produto final. Ela é a matéria-prima. O valor aparece quando o texto bruto passa por camadas sucessivas de validação, normalização, extração, curadoria e síntese.
