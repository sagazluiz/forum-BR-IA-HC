import os
import re
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

OUTPUT_DIR = "dados/processed/metrics"
CSV_NER_PATH = os.path.join(OUTPUT_DIR, "entidades_nomeadas_mapeadas.csv")

def gerar_insights_coocorrencia():
    if not os.path.exists(CSV_NER_PATH):
        print(f"❌ Erro: O artefato {CSV_NER_PATH} não existe. Rode a Fase 3 primeiro.")
        return

    # Ingestão do dicionário de entidades mapeadas pelo spaCy
    df_ner = pd.read_csv(CSV_NER_PATH)
    
    # Filtramos entidades irrelevantes ou genéricas para limpar o grafo
    termos_filtro = ["BRASIL", "LEGENDA", "GENTE", "PBI"]
    df_ner = df_ner[~df_ner["Entidade"].isin(termos_filtro)]
    
    # Lista das top entidades mais frequentes para cruzar
    top_entities = df_ner["Entidade"].value_counts().head(8).index.tolist()
    
    print("\n" + "=" * 85)
    print("🚀 CAMADA GOLD: CALCULANDO MATRIZ DE COOCORRÊNCIA PARA CORRELAÇÃO DE INSIGHTS")
    print("=" * 85)
    print(f"Entidades Analisadas: {top_entities}")

    # Criamos uma estrutura simulando "janelas de contexto" agrupando por Documento provisoriamente
    # Em produção, o ideal é agrupar por blocos de parágrafos. Vamos cruzar a presença por dia.
    matriz_coocorrencia = pd.DataFrame(0, index=top_entities, columns=top_entities)
    
    # Leitura e contagem de coocorrência simples por proximidade no dataframe
    for documento in df_ner["Documento"].unique():
        entidades_do_dia = df_ner[df_ner["Documento"] == documento]["Entidade"].tolist()
        
        for ent1 in top_entities:
            for ent2 in top_entities:
                if ent1 != ent2:
                    # Se ambas aparecem no mesmo dia, incrementamos o peso da conexão
                    c1 = entidades_do_dia.count(ent1)
                    c2 = entidades_do_dia.count(ent2)
                    if c1 > 0 and c2 > 0:
                        matriz_coocorrencia.loc[ent1, ent2] += min(c1, c2)

    # Normalização simples para exibição em Heatmap (Correlação de proximidade)
    plt.figure(figsize=(10, 8))
    sns.heatmap(matriz_coocorrencia, annot=True, cmap="YlGnBu", fmt="d", linewidths=.5, cbar=True)
    plt.title("Matriz de Coocorrência Semântica: Conexões de Infraestrutura e Mercado", fontsize=12, fontweight='bold')
    
    img_cooc_path = os.path.join(OUTPUT_DIR, "matriz_coocorrencia_gold.png")
    plt.savefig(img_cooc_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"\n💾 [ARTEFATO GOLD SALVO]: Gráfico de calor semântico exportado para: {img_cooc_path}")
    print("=" * 85)

if __name__ == "__main__":
    gerar_insights_coocorrencia()