import os
import re
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

OUTPUT_DIR = "dados/processed/metrics"
CSV_GOLD = os.path.join(OUTPUT_DIR, "entidades_curadas_gold.csv")

# Definição dos Vetores de Atrito Técnico / Dores de Mercado
VETORES_DOR = {
    "V1: Dependência de Importação / Custo": ["H100", "CHIPS", "IMPORTAÇÃO", "PREÇO", "RESTRIÇÃO", "COMPRA", "DÓLAR", "IMPORTAR"],
    "V2: Gargalo Energético / Infra": ["ENERGIA", "DATA CENTER", "REDE", "LUZ", "SERVIDORES", "RESFRIAMENTO", "GARGALO", "MEGAWATT"],
    "V3: Escassez de Mão de Obra / Fuga": ["TALENTOS", "PESSOAS", "FORMAÇÃO", "RETENÇÃO", "SALÁRIO", "EVASÃO", "RECURSOS HUMANOS", "CAPACITAÇÃO"],
    "V4: Burocracia / Contingenciamento": ["CONTINGENCIADO", "BUROCRACIA", "LIBERAÇÃO", "PROCESSO", "CONTRATAÇÃO", "LENTIDÃO", "LEI", "RECURSO"]
}

def carregar_linhas_contexto():
    """Carrega as falas fracionadas do Fórum."""
    arquivos = {
        "Dia 1": "dados/processed/dia01_inteiro_final.txt",
        "Dia 2": "dados/processed/dia02_inteiro_final.txt",
        "Dia 3": "dados/processed/dia03_inteiro_final.txt",
        "Dia 4": "dados/processed/dia04_inteiro_final.txt"
    }
    falas = []
    for dia, path in arquivos.items():
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                for linha in f:
                    linha_limpa = re.sub(r'\[.*?\]', '', linha).strip().upper()
                    if len(linha_limpa) > 30:
                        falas.append(linha_limpa)
    return falas

def extrair_atrito_qualitativo():
    print("\n" + "=" * 85)
    print("🧠 INICIANDO CAMADA GOLD: TAXONOMIA DE ATRITO TÉCNICO E VETORES DE DOR LATENTE")
    print("=" * 85)
    
    falas = carregar_linhas_contexto()
    if not falas:
        print("❌ Arquivos de texto originais não encontrados para análise de contexto.")
        return

    # Entidades Âncoras que queremos analisar qualitativamente
    ancoras = ["NVIDIA", "AMD", "MCTI", "SINAPAD", "PETROBRAS", "LNCC"]
    
    # Matriz para consolidar a distribuição dos vetores por entidade
    dados_atrito = []

    for fala in falas:
        for ent in ancoras:
            if ent in fala:
                # Se a entidade foi citada, avaliamos se há marcador de dor na mesma fala
                vetor_detectado = "Neutro / Oportunidade"
                for vetor, palavras_chave in VETORES_DOR.items():
                    if any(kw in fala for kw in palavras_chave):
                        vetor_detectado = vetor
                        break
                
                dados_atrito.append({
                    "Entidade": ent,
                    "Vetor_Atrito": vetor_detectado
                })

    df_atrito = pd.DataFrame(dados_atrito)
    if df_atrito.empty:
        print("⚠️ Nenhuma coocorrência de dor detectada nas falas.")
        return

    # Agrupa e calcula a tabela cruzada (Cross-Tabulation) em percentual para normalizar os pesos
    ct = pd.crosstab(df_atrito["Entidade"], df_atrito["Vetor_Atrito"], normalize='index') * 100
    
    # Força a ordenação para o gráfico ficar elegante
    colunas_ordenadas = [c for c in VETORES_DOR.keys() if c in ct.columns] + ["Neutro / Oportunidade"]
    ct = ct.reindex(columns=[c for c in colunas_ordenadas if c in ct.columns])

    # -------------------------------------------------------------------------
    # GERAÇÃO DO GRAFICO DE BARRAS EMPILHADAS (PNG PARA O MEDIUM)
    # -------------------------------------------------------------------------
    plt.figure(figsize=(14, 8))
    
    # Paleta estilo Dashboard Executivo
    cores = ["#d62728", "#ff7f0e", "#bcbd22", "#9467bd", "#1f77b4"]
    
    ct.plot(kind='barh', stacked=True, color=cores[:len(ct.columns)], edgecolor='black', alpha=0.85, ax=plt.gca())
    
    plt.title("Atrito Técnico e Dores de Mercado por Entidade Âncora\n(Análise de Sentimento Contextual por Vetor de Preocupação)", fontsize=13, fontweight='bold', pad=15)
    plt.xlabel("Distribuição Proporcional do Contexto das Menções (%)")
    plt.ylabel("Entidades Estratégicas")
    plt.legend(title="Vetores de Preocupação (Dores)", loc='upper center', bbox_to_anchor=(0.5, -0.12), ncol=3, frameon=False)
    plt.xlim(0, 100)
    plt.grid(axis='x', linestyle='--', alpha=0.5)
    
    # Salva o novo artefato visual qualitativo
    img_path = os.path.join(OUTPUT_DIR, "taxonomia_atrito_qualitativo.png")
    plt.tight_layout()
    plt.savefig(img_path, dpi=300, bbox_inches='tight')
    plt.close()

    print(f"💾 [ARTEFATO QUALITATIVO SALVO]: Gráfico de Atrito exportado para: {img_path}")
    print("\n📊 TABELA AUXILIAR DE INSIGHT COGNITIVO (% DE PRESENÇA NO CONTEXTO):")
    print(ct.round(2).to_markdown())
    print("=" * 85 + "\n")

if __name__ == "__main__":
    extrair_atrito_qualitativo()