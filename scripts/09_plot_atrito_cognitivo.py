import os
import pandas as pd
import matplotlib.pyplot as plt

OUTPUT_DIR = "dados/processed/metrics"
CSV_COGNITIVO = os.path.join(OUTPUT_DIR, "taxonomia_atrito_cognitivo_real.csv")

# Dicionário de mapeamento para deixar os labels elegantes no gráfico
MAPEAMENTO_LÓGICO = {
    "V1": "V1: Dependência de Importação / Custo Hardware",
    "V2": "V2: Gargalo Energético / Infra Data Center",
    "V3": "V3: Escassez de Mão de Obra / Talentos",
    "V4": "V4: Burocracia / Contingenciamento Público",
    "Nenhuma": "Neutro / Oportunidade Institucional"
}

def gerar_grafico_atrito_cognitivo():
    if not os.path.exists(CSV_COGNITIVO):
        print(f"❌ Erro: O arquivo {CSV_COGNITIVO} não foi encontrado. Rode o pipeline com a LLM primeiro.")
        return

    # Ingestão dos dados gerados pelo Qwen
    df = pd.read_csv(CSV_COGNITIVO)
    
    # Mapeia os códigos das categorias para nomes legíveis
    df["Categoria_Tratada"] = df["Categoria_Dor"].map(MAPEAMENTO_LÓGICO)
    
    # Calcula a matriz cruzada (Cross-Tabulation) em valores absolutos
    matriz_cruzada = pd.crosstab(df["Entidade"], df["Categoria_Tratada"])
    
    # Reordena as colunas para que as dores (V1-V4) fiquem em evidência antes do Neutro
    colunas_ordenadas = [v for v in MAPEAMENTO_LÓGICO.values() if v in matriz_cruzada.columns]
    matriz_cruzada = matriz_cruzada.reindex(columns=colunas_ordenadas)
    
    # Converte para base 100% (Percentual Horizontal) para normalizar a comparação
    matriz_percentual = matriz_cruzada.div(matriz_cruzada.sum(axis=1), axis=0) * 100
    
    print("\n" + "=" * 85)
    print("🎨 GERANDO GRAFICO COGNITIVO: DISTRIBUIÇÃO REAL DE ATRITOS E DOST")
    print("=" * 85)

    # Configuração do Layout do Matplotlib
    fig, ax = plt.subplots(figsize=(14, 8))
    
    # Paleta executiva fria/quente (Dores em tons marcantes, Neutro em cinza sóbrio ou azul institucional)
    cores_paleta = [
        "#d62728", # V1 - Vermelho Crítico
        "#ff7f0e", # V2 - Laranja Alerta
        "#e377c2", # V3 - Rosa/Magenta
        "#9467bd", # V4 - Roxo Burocracia
        "#7f7f7f"  # Neutro - Cinza Corporativo
    ]
    
    # Garante o mapeamento correto de cores com base nas colunas presentes
    cores_finais = cores_paleta[:len(matriz_percentual.columns)]
    
    # Plot das barras horizontais empilhadas
    matriz_percentual.plot(
        kind='barh', 
        stacked=True, 
        color=cores_finais, 
        edgecolor='white', 
        linewidth=1.5,
        alpha=0.9,
        ax=ax
    )
    
    # Customizações estéticas de alta fidelidade
    plt.title("Atrito Semântico e Dores de Mercado por Entidade Âncora\n(Mapeamento Cognitivo via Qwen3.5-27B Local)", fontsize=14, fontweight='bold', pad=20)
    plt.xlabel("Distribuição Proporcional do Contexto das Menções (%)", fontsize=11, fontweight='bold', labelpad=10)
    plt.ylabel("Entidades Estratégicas", fontsize=11, fontweight='bold', labelpad=10)
    
    # Ajusta os limites e linhas de grade verticais para facilitar a leitura dos percentuais
    plt.xlim(0, 100)
    ax.xaxis.grid(True, linestyle='--', alpha=0.6, color='#cccccc')
    ax.set_axisbelow(True) # Garante que a grade fique atrás das barras
    
    # Reposiciona a legenda para a parte inferior externa do gráfico
    plt.legend(
        loc='upper center', 
        bbox_to_anchor=(0.5, -0.12), 
        ncol=2, 
        frameon=False, 
        fontsize=10
    )
    
    # Inverte o eixo Y para que as entidades mais citadas (ou o topo da lista) fiquem em cima
    plt.gca().invert_yaxis()
    
    # Salva o arquivo PNG final na camada Gold
    img_saida = os.path.join(OUTPUT_DIR, "taxonomia_atrito_cognitivo_final.png")
    plt.tight_layout()
    plt.savefig(img_saida, dpi=300, bbox_inches='tight')
    plt.close()

    print(f"🖼️  [GRAFICO COGNITIVO CONCLUÍDO]: Imagem salva com sucesso em: {img_saida}")
    print("=" * 85 + "\n")

if __name__ == "__main__":
    gerar_grafico_atrito_cognitivo()