import os
import re
import pandas as pd
import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter

# -------------------------------------------------------------------------
# 1. AMBIENTE E POLÍTICA DE GOVERNANÇA DE ARTEFATOS
# -------------------------------------------------------------------------
print("🧠 Carregando modelo preditivo spaCy (pt_core_news_lg)...")
nlp = spacy.load("pt_core_news_lg")

# Unificação de Stopwords para o filtro estatístico
# Unificação de Stopwords para o filtro estatístico
STOPWORDS_UNIFICADAS = set(nlp.Defaults.stop_words)

# -------------------------------------------------------------------------
# EXTENSÃO DE STOPWORDS: ELEMENTOS COLOQUIAIS DE LINGUAGEM FALADA (WHISPER)
# -------------------------------------------------------------------------
STOPWORDS_COLOQUIAIS = {
    "gente", "acho", "hoje", "aqui", "então", "né", "tá", "sabe", "vamos", 
    "falar", "coisa", "bem", "vou", "vai", "fala", "quero", "ver", "fazer", 
    "disso", "disse", "dizer", "olhar", "trabalhar", "exemplo", "alguma", 
    "ter", "comentou", "ficou", "passar", "trazer", "dessa", "desse", "disso",
    "dentro", "grande", "primeiro", "ponto", "questão", "caso", "fiquei",
    "onde", "quando", "como", "muito", "tudo", "nada", "todos", "sobre"
}

# Combinação final de barreiras contra o ruído sintático
STOPWORDS_UNIFICADAS = STOPWORDS_UNIFICADAS.union(STOPWORDS_COLOQUIAIS)

OUTPUT_DIR = "dados/processed/metrics"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def extrair_texto_silver(path_input):
    """Lê a camada Bronze e remove timestamps, normalizando para a camada Silver."""
    if not os.path.exists(path_input):
        return None
    with open(path_input, 'r', encoding='utf-8') as f:
        linhas = f.readlines()
    return " ".join([re.sub(r'\[.*?\]', '', l).strip() for l in linhas])

def executar_mineracao_semantica(arquivos_projeto):
    corpus = {}
    print("\n" + "=" * 85)
    print("🚀 INICIANDO FASE 3: MINERAÇÃO SEMÂNTICA, TF-IDF E EXTRAÇÃO DE ENTIDADES (NER)")
    print("=" * 85)

    for dia, path in arquivos_projeto.items():
        texto = extrair_texto_silver(path)
        if texto:
            corpus[dia] = texto
            print(f"📥 {dia} integrado ao corpus analítico.")

    if not corpus:
        print("❌ Erro Crítico: Nenhum arquivo Silver encontrado para análise.")
        return

    # -------------------------------------------------------------------------
    # 2. PROCESSO DE RECUPERAÇÃO DE INFORMAÇÃO: TF-IDF (VALIDAÇÃO H1)
    # -------------------------------------------------------------------------
    print("\n📝 Calculando matriz de relevância TF-IDF (Unigrams e Bigrams)...")
    
    # Vetorizador configurado para capturar termos isolados e expressões compostas (Bigrams)
    vectorizer = TfidfVectorizer(
        stop_words=list(STOPWORDS_UNIFICADAS),
        ngram_range=(1, 2),
        max_features=500
    )
    
    documentos = list(corpus.values())
    nomes_documentos = list(corpus.keys())
    
    tfidf_matrix = vectorizer.fit_transform(documentos)
    feature_names = vectorizer.get_feature_names_out()
    
    dados_tfidf = []
    top_termos_por_dia = {}

    for idx, dia in enumerate(nomes_documentos):
        vetor_tfidf = tfidf_matrix.getrow(idx).toarray()[0]
        # Identifica os top 8 índices com maior peso estatístico no documento
        top_indices = vetor_tfidf.argsort()[-8:][::-1]
        
        termos_pesos = []
        for ind in top_indices:
            termos_pesos.append((feature_names[ind], round(vetor_tfidf[ind], 4)))
            dados_tfidf.append({
                "Documento": dia,
                "Termo": feature_names[ind],
                "Peso TF-IDF": vetor_tfidf[ind]
            })
        top_termos_por_dia[dia] = termos_pesos

    # Salva Artefato 1: Tabela de relevância de termos
    df_tfidf = pd.DataFrame(dados_tfidf)
    tfidf_csv_path = os.path.join(OUTPUT_DIR, "matriz_relevancia_tfidf.csv")
    df_tfidf.to_csv(tfidf_csv_path, index=False, encoding='utf-8')
    print(f"💾 [ARTEFATO SALVO]: Pesos TF-IDF exportados para: {tfidf_csv_path}")

    # -------------------------------------------------------------------------
    # 3. PROCESSO DE MACHINE LEARNING: EXTRAÇÃO DE NER (VALIDAÇÃO H2)
    # -------------------------------------------------------------------------
    print("\n🏷️  Executando Reconhecimento de Entidades Nomeadas (NER) via spaCy...")
    
    entidades_controladas = []
    
    for dia, texto in corpus.items():
        # Limitação de buffer segura para o spaCy processar o topo da distribuição de entidades
        amostra_nlp = texto[:250000]
        doc = nlp(amostra_nlp)
        
        for ent in doc.ents:
            # Filtramos apenas as classes de interesse para o nosso escopo de negócios
            if ent.label_ in ["ORG", "LOC", "MISC"] and len(ent.text.strip()) > 2:
                # Normalização de strings para evitar duplicidade de case (ex: Lncc vs LNCC)
                termo_limpo = ent.text.upper().replace("\n", " ").strip()
                # Remoção de ruídos comuns de quebra de pontuação capturados pelo modelo
                termo_limpo = re.sub(r'[^\w\s\-\.]', '', termo_limpo)
                if len(termo_limpo) > 2:
                    entidades_controladas.append({
                        "Documento": dia,
                        "Entidade": termo_limpo,
                        "Categoria": ent.label_
                    })

    df_ner = pd.DataFrame(entidades_controladas)
    ner_csv_path = os.path.join(OUTPUT_DIR, "entidades_nomeadas_mapeadas.csv")
    df_ner.to_csv(ner_csv_path, index=False, encoding='utf-8')
    print(f"💾 [ARTEFATO SALVO]: Dicionário de entidades exportado para: {ner_csv_path}")

    # -------------------------------------------------------------------------
    # 4. GERAÇÃO DOS PAINÉIS VISUAIS PARA O MEDIUM (ARTEFATOS GRÁFICOS)
    # -------------------------------------------------------------------------
    print("\n📊 Renderizando visualizações executivas de dados...")
    
    # Gráfico 1: Distribuição Temática por TF-IDF (Validação de H1)
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle("Especialização Temática do Fórum por Relevância TF-IDF", fontsize=16, fontweight='bold')
    
    eixos = [(0,0), (0,1), (1,0), (1,1)]
    palette_colors = ["#2ca02c", "#1f77b4", "#ff7f0e", "#d62728"]
    
    for idx, dia in enumerate(nomes_documentos):
        ax_pos = eixos[idx]
        df_dia = df_tfidf[df_tfidf["Documento"] == dia].sort_values(by="Peso TF-IDF", ascending=True)
        
        axes[ax_pos[0], ax_pos[1]].barh(df_dia["Termo"], df_dia["Peso TF-IDF"], color=palette_colors[idx], edgecolor='black', alpha=0.8)
        axes[ax_pos[0], ax_pos[1]].set_title(f"Assinatura Vocabular: {dia}", fontsize=12, fontweight='bold')
        axes[ax_pos[0], ax_pos[1]].set_xlabel("Peso Estatístico TF-IDF")
        axes[ax_pos[0], ax_pos[1]].grid(axis='x', linestyle='--', alpha=0.4)
        
    plt.tight_layout()
    img_tfidf_path = os.path.join(OUTPUT_DIR, "assinatura_tematica_tfidf.png")
    plt.savefig(img_tfidf_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"🖼️  [ARTEFATO SALVO]: Gráfico de Assinatura TF-IDF salvo em: {img_tfidf_path}")

    # Gráfico 2: Redes de Influência - Top Organizações e Tecnologias (Validação de H2)
    plt.figure(figsize=(12, 6))
    top_orgs = df_ner[df_ner["Categoria"] == "ORG"]["Entidade"].value_counts().head(10)
    
    sns.barplot(x=top_orgs.values, y=top_orgs.index, hue=top_orgs.index, palette="viridis", edgecolor='black', legend=False)
    plt.title("Top 10 Organizações e Instituições Mais Citadas no Fórum (NER)", fontsize=14, fontweight='bold')
    plt.xlabel("Volume Absoluto de Citações no Corpus")
    plt.grid(axis='x', linestyle='--', alpha=0.4)
    
    img_ner_path = os.path.join(OUTPUT_DIR, "redes_atores_ner.png")
    plt.savefig(img_ner_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"🖼️  [ARTEFATO SALVO]: Gráfico de Ecossistema NER salvo em: {img_ner_path}")

    # Exibição sintética do laudo final no terminal
    print("\n" + "=" * 85)
    print("📊 RESULTADO CONSOLIDADO DA ASSINATURA SEMÂNTICA (TOP 3 TERMOS POR DIA):")
    print("=" * 85)
    for dia, termos in top_termos_por_dia.items():
        print(f"📌 {dia}: {termos[0][0]} ({termos[0][1]}) | {termos[1][0]} ({termos[1][1]}) | {termos[2][0]} ({termos[2][1]})")
    print("=" * 85 + "\n")

if __name__ == "__main__":
    arquivos_projeto = {
        "Dia 1": "dados/processed/dia01_inteiro_final.txt",
        "Dia 2": "dados/processed/dia02_inteiro_final.txt",
        "Dia 3": "dados/processed/dia03_inteiro_final.txt",
        "Dia 4": "dados/processed/dia04_inteiro_final.txt"
    }
    executar_mining_pipeline = executar_mineracao_semantica(arquivos_projeto)