import os
import re
import pandas as pd
import spacy
import nltk
from nltk.corpus import stopwords
import matplotlib.pyplot as plt

# -------------------------------------------------------------------------
# 1. GARANTIA DE INFRAESTRUTURA DE NLP & AMBIENTE
# -------------------------------------------------------------------------
try:
    nltk.data.find('corpora/stopwords')
except IndexError:
    print("📥 Baixando corpus de stopwords do NLTK...")
    nltk.download('stopwords')

print("🧠 Carregando modelo preditivo spaCy (pt_core_news_lg)...")
print("🧠 Carregando modelo preditivo spaCy (pt_core_news_lg)...")
try:
    nlp = spacy.load("pt_core_news_lg")
except OSError:
    print("📥 Modelo 'pt_core_news_lg' não encontrado localmente. Iniciando download automático...")
    from spacy.cli import download
    download("pt_core_news_lg")
    print("🧠 Carregando modelo preditivo spaCy (pt_core_news_lg)...")
try:
    nlp = spacy.load("pt_core_news_lg")
except OSError:
    print("📥 Modelo 'pt_core_news_lg' não encontrado localmente. Iniciando download automático...")
    from spacy.cli import download
    download("pt_core_news_lg")
    nlp = spacy.load("pt_core_news_lg")

STOPWORDS_UNIFICADAS = set(stopwords.words('portuguese')).union(nlp.Defaults.stop_words)

# Configuração de diretórios de governança para os artefatos
OUTPUT_DIR = "dados/processed/metrics"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def analisar_e_gerar_artefatos(caminhos_arquivos):
    relatorio = []
    
    print("\n" + "=" * 85)
    print("🚀 INICIANDO PIPELINE DE DATA QUALITY E GERAÇÃO DE ARTEFATO DE EVIDÊNCIA")
    print("=" * 85)

    for dia, path in caminhos_arquivos.items():
        if not os.path.exists(path):
            print(f"⚠️ Arquivo do {dia} não encontrado em: {path}. Pulando...")
            continue
            
        print(f"📁 Processando e extraindo features de: {dia}...")
        with open(path, 'r', encoding='utf-8') as f:
            linhas = f.readlines()
            
        # Limpeza Estrutural: Isolando o texto puro dos timestamps
        texto_puro = " ".join([re.sub(r'\[.*?\]', '', l).strip() for l in linhas])
        
        # Tokenização preservando Case (para acrônimos) e Lowercase (para estatística)
        tokens_brutos = [w.strip(",.?!()\"';:«»•-") for w in texto_puro.split() if w.strip()]
        tokens_lower = [w.lower() for w in tokens_brutos]
        
        total_palavras = len(tokens_lower)
        vocabulario_unico = len(set(tokens_lower))
        
        if total_palavras == 0:
            continue
            
        # Métricas de Engenharia Textual
        ttr = (vocabulario_unico / total_palavras) * 100
        palavras_conteudo = [w for w in tokens_lower if w not in STOPWORDS_UNIFICADAS]
        densidade_lexical = (len(palavras_conteudo) / total_palavras) * 100
        
        # Heurísticas de Domínio (Acrônimos e Tags de Aceleradores/Hardware)
        acronimos = [w for w in tokens_brutos if w.isupper() and len(w) >= 3 and not w.isdigit()]
        tags_hardware = [w for w in tokens_brutos if re.match(r'^[A-Za-z]\d{2,3}$', w)]
        
        relatorio.append({
            "Documento": dia,
            "Total Palavras": total_palavras,
            "Vocab Unico": vocabulario_unico,
            "Riqueza Lexical (TTR)": round(ttr, 2),
            "Densidade Lexical": round(densidade_lexical, 2),
            "Acronimos": len(acronimos),
            "Tags Hardware": len(tags_hardware)
        })

    # -------------------------------------------------------------------------
    # 2. EXPORTAÇÃO DOS ARTEFATOS DE EVIDÊNCIA
    # -------------------------------------------------------------------------
    df_metricas = pd.DataFrame(relatorio)
    
    # Artefato 1: Tabela CSV (Evidência imutável para auditoria ou DuckDB)
    csv_path = os.path.join(OUTPUT_DIR, "telemetria_qualidade_intrinsica.csv")
    df_metricas.to_csv(csv_path, index=False, encoding='utf-8')
    print(f"\n💾 [ARTEFATO SALVO]: Tabela de metadados exportada para: {csv_path}")
    
    # Exibição formatada no terminal (Markdown direto para o Medium/GitHub)
    print("\n📊 VISUALIZAÇÃO DOS RESULTADOS DE DATA QUALITY:")
    print(df_metricas.to_markdown(index=False))
    
    # Artefato 2: Gráfico Comparativo de Desempenho Semântico (PNG para o Medium)
    print("\n📊 Renderizando gráficos de distribuição e densidade...")
    
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle("Análise Exploratória e Qualidade Intrínseca do Corpus (Fórum BR-IA-HC)", fontsize=16, fontweight='bold')
    
    cores = ['#2ca02c', '#1f77b4', '#ff7f0e', '#d62728']
    
    # Gráfico 1: Volume de Palavras
    axes[0, 0].bar(df_metricas["Documento"], df_metricas["Total Palavras"], color=cores, edgecolor='black', alpha=0.8)
    axes[0, 0].set_title("Volume Total de Palavras Processadas", fontsize=12, fontweight='bold')
    axes[0, 0].grid(axis='y', linestyle='--', alpha=0.5)
    
    # Gráfico 2: Densidade Lexical (Informatividade)
    axes[0, 1].bar(df_metricas["Documento"], df_metricas["Densidade Lexical"], color=cores, edgecolor='black', alpha=0.8)
    axes[0, 1].set_title("Densidade Lexical (%) - Palavras de Conteúdo Real", fontsize=12, fontweight='bold')
    axes[0, 1].set_ylim(0, 100)
    axes[0, 1].grid(axis='y', linestyle='--', alpha=0.5)
    
    # Gráfico 3: Captura de Acrônimos (MCTI, LNCC, RNP)
    axes[1, 0].bar(df_metricas["Documento"], df_metricas["Acronimos"], color=cores, edgecolor='black', alpha=0.8)
    axes[1, 0].set_title("Volumetria de Acrônimos Identificados (Caixa Alta)", fontsize=12, fontweight='bold')
    axes[1, 0].grid(axis='y', linestyle='--', alpha=0.5)
    
    # Gráfico 4: Identificação de Hardware por RegEx (H100, A100)
    axes[1, 1].bar(df_metricas["Documento"], df_metricas["Tags Hardware"], color=cores, edgecolor='black', alpha=0.8)
    axes[1, 1].set_title("Menções de Infraestrutura / Hardware Específico", fontsize=12, fontweight='bold')
    axes[1, 1].grid(axis='y', linestyle='--', alpha=0.5)
    
    plt.tight_layout()
    
    img_path = os.path.join(OUTPUT_DIR, "dashboard_qualidade_intrinsica.png")
    plt.savefig(img_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"🖼️  [ARTEFATO SALVO]: Gráfico executivo de Data Quality salvo em: {img_path}")
    print("=" * 85 + "\n")

if __name__ == "__main__":
    arquivos_projeto = {
        "Dia 1": "dados/processed/dia01_inteiro_final.txt",
        "Dia 2": "dados/processed/dia02_inteiro_final.txt",
        "Dia 3": "dados/processed/dia03_inteiro_final.txt",
        "Dia 4": "dados/processed/dia04_inteiro_final.txt"
    }
    
    analisar_e_gerar_artefatos(arquivos_projeto)