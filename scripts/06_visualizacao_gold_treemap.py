import os
import pandas as pd
import matplotlib.pyplot as plt
import squarify

OUTPUT_DIR = "dados/processed/metrics"
CSV_GOLD = os.path.join(OUTPUT_DIR, "entidades_curadas_gold.csv")

def gerar_treemap_executivo():
    if not os.path.exists(CSV_GOLD):
        print(f"❌ Erro: O arquivo {CSV_GOLD} não foi encontrado. Rode a curadoria primeiro.")
        return

    # Ingestão dos dados limpos
    df = pd.read_csv(CSV_GOLD)
    
    # Filtramos apenas os 4 quadrantes principais de negócio para focar a visão do leitor
    quadrantes_alvo = [
        "Instituições e Fomento", 
        "Centros de Execução e HPC", 
        "Infraestrutura e Tecnologia", 
        "Verticais de Aplicação (Mercado)"
    ]
    df_filtrado = df[df["Quadrante_Estratégico"].isin(quadrantes_alvo)]
    
    # Captura as top 4 entidades de cada quadrante para o gráfico não ficar poluído
    df_top = df_filtrado.groupby("Quadrante_Estratégico").head(4).copy()
    
    # Cria a string de label combinando Nome + Volume para o gráfico
    df_top["Label"] = df_top["Entidade_Tratada"] + "\n(" + df_top["Volume Real"].astype(str) + ")"

    # Configuração da paleta de cores institucional/moderna (Estilo Medium/Harvard Business Review)
    cores_mapeadas = {
        "Instituições e Fomento": "#1f77b4",       # Azul Clássico
        "Centros de Execução e HPC": "#2ca02c",     # Verde Infra
        "Infraestrutura e Tecnologia": "#ff7f0e",   # Laranja Semicondutores
        "Verticais de Aplicação (Mercado)": "#9467bd" # Roxo Indústria
    }
    df_top["Cor"] = df_top["Quadrante_Estratégico"].map(cores_mapeadas)

    print("\n" + "=" * 85)
    print("🎨 GERANDO INFRAESTRUTURA VISUAL: TREEMAP DE QUADRANTES DE MERCADO")
    print("=" * 85)

    # Inicializa o plot do Matplotlib
    plt.figure(figsize=(14, 9))
    
    # Desenha o Treemap utilizando os volumes reais indexados
    squarify.plot(
        sizes=df_top["Volume Real"], 
        label=df_top["Label"], 
        color=df_top["Cor"], 
        alpha=0.85, 
        edgecolor="white", 
        linewidth=2,
        text_kwargs={'fontsize': 11, 'fontweight': 'bold', 'color': 'white'}
    )

    plt.title("Mapeamento Macroeconômico e Tecnológico do Fórum BR-IA-HC\n(Proporção Volumétrica por Quadrantes de Domínio)", fontsize=14, fontweight='bold', pad=20)
    plt.axis('off') # Remove os eixos para parecer um infográfico limpo
    
    # Adiciona uma legenda customizada na parte inferior para o leitor se orientar
    linhas_legenda = [plt.Rectangle((0,0),1,1, color=cor) for cor in cores_mapeadas.values()]
    plt.legend(linhas_legenda, cores_mapeadas.keys(), loc='lower center', bbox_to_anchor=(0.5, -0.08), ncol=4, fontsize=11, frameon=False)

    # Salva o artefato visual final
    img_path = os.path.join(OUTPUT_DIR, "treemap_arquitetura_mercado.png")
    plt.tight_layout()
    plt.savefig(img_path, dpi=300, bbox_inches='tight')
    plt.close()

    print(f"🖼️  [ARTEFATO VISUAL CONCLUÍDO]: Infográfico salvo com sucesso em: {img_path}")
    print("=" * 85 + "\n")

if __name__ == "__main__":
    gerar_treemap_executivo()