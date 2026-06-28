import os
import pandas as pd

OUTPUT_DIR = "dados/processed/metrics"
CSV_INPUT = os.path.join(OUTPUT_DIR, "entidades_nomeadas_mapeadas.csv")

# 1. DICIONÁRIO DE GOVERNANÇA: UNIFICAÇÃO E CORREÇÃO DE CATEGORIAS (CAUDA LONGA INTEGRADA)
MAPA_SINONIMOS = {
    # Unificações estratégicas - Governança Pública
    "MINISTÉRIO DA CIÊNCIA": "MCTI",
    "MINISTÉRIO DA CIÊNCIA E TECNOLOGIA": "MCTI",
    "MINISTÉRIO DA CIÊNCIA TECNOLOGIA E INOVAÇÃO": "MCTI",
    "MINISTÉRIO DE CIÊNCIA TECNOLOGIA E INOVAÇÃO": "MCTI",
    "MINISTÉRIO DE CIÊNCIA E TECNOLOGIA": "MCTI",
    "MCT": "MCTI",
    "MINISTÉRIO": "MCTI",
    "FNDCT": "FNDCT",
    "FUNDO NACIONAL DE DESENVOLVIMENTO CIENTÍFICO E TECNOLÓGICO": "FNDCT",
    "FUNDO NACIONAL DE DESENVOLVIMENTO DE CIÊNCIA E TECNOLOGIA": "FNDCT",
    
    # Unificações da Rede Federada de HPC (Erros fonéticos do Whisper)
    "SENAPAD": "SINAPAD",
    "SENAPADS": "SINAPAD",
    "SENAPAT": "SINAPAD",
    "SENAPÁ DE SÃO PAULO": "SINAPAD",
    "SENAPADES": "SINAPAD",
    "SINAPED": "SINAPAD",
    "SISTEMA NACIONAL DE PROCESSAMENTO DE ALTO DESEMPENHO": "SINAPAD",
    "SISTEMA NACIONAL DE ALTO DESEMPENHO": "SINAPAD",
    "SANTOS DUMONT": "SANTOS DUMONT (HPC)",
    
    # Unificações de Hardware e Provedores
    "GPUS AMD": "AMD",
    "B200": "NVIDIA B200 (BLACKWELL)",
    "NVIDIA B200": "NVIDIA B200 (BLACKWELL)",
    "DATA CENTER": "DATA CENTERS",
    "LLMS": "LLM",
    "GPT": "GPT / CHATGPT",
    "CHATGPT": "GPT / CHATGPT",
    
    # Correções de Erros de Contexto do Modelo (spaCy LOC -> ORG)
    "LNCC": "LNCC",
    "INPE": "INPE",
    "UNICAMP": "UNICAMP",
    "UFPI": "UFPI",
    "ELDORADO": "INSTITUTO ELDORADO",
    "INSTITUTO DE PESQUISA ELDORADO": "INSTITUTO ELDORADO",
    "CNPEM": "CNPEM (SIRIUS)",
    "SIRIUS": "CNPEM (SIRIUS)",
    "CENTRO DE TECNOLOGIA": "CTI",
    
    # Verticais Corporativas
    "WEG MOTORES": "WEG",
    "MAGAZINE LUIZA": "MAGALU",
    "CPFL ENERGIA": "CPFL"
}

# 2. REGRAS DE NEGÓCIO: CLUSTERIZAÇÃO AMPLIADA POR QUADRANTES ESTRATÉGICOS
QUADRANTES = {
    "Instituições e Fomento": [
        "MCTI", "RNP", "CNPQ", "FINEP", "FAPEPI", "CGI.BR", "UNICAMP", "USP", "UFPI", "UFRJ", "BNDES", "FNDCT", "FAPESP", "CAPES"
    ],
    "Infraestrutura e Tecnologia": [
        "AMD", "NVIDIA", "GPUS", "DATA CENTERS", "CUDA", "LLM", "OPENAI", "CLOUD", "H100", "A100", "PBI", "RISC-V", "NVIDIA B200 (BLACKWELL)", "TPU", "NPU", "GPT / CHATGPT", "GOOGLE", "MICROSOFT", "HUAWEI"
    ],
    "Centros de Execução e HPC": [
        "LNCC", "SANTOS DUMONT (HPC)", "INPE", "INSTITUTO ELDORADO", "CTI", "PARQUE TECNOLÓGICO", "SINAPAD", "CNPEM (SIRIUS)", "SENAI CIMATEC", "PORTO DIGITAL"
    ],
    "Verticais de Aplicação (Mercado)": [
        "PETROBRAS", "IFOOD", "BANCOS", "AGRONEGÓCIO", "SAÚDE", "INDÚSTRIA", "EMBRAER", "WEG", "MAGALU", "CPFL", "VOLKSWAGEN", "DELL", "SAMSUNG", "ORACLE"
    ],
    "Contexto Geopolítico e Regional": [
        "CHINA", "ESTADOS UNIDOS", "EUROPA", "UNIÃO EUROPEIA", "AMAZÔNIA", "PIAUÍ", "CAMPINAS", "SÃO PAULO", "BRASÍLIA", "RIO DE JANEIRO", "PARANÁ", "RECIFE", "NORDESTE", "DISTRITO FEDERAL", "GOIÁS", "PERNAMBUCO", "RIO GRANDE DO SUL"
    ]
}

def classificar_por_quadrante(entidade):
    for quadrante, lista in QUADRANTES.items():
        if entidade in lista:
            return quadrante
    return "Outros / Não Classificados"

def executar_curadoria():
    if not os.path.exists(CSV_INPUT):
        print("❌ Erro: Base de entidades bruta não encontrada. Rode a Fase 3 primeiro.")
        return

    # Ingestão de 100% da volumetria de entidades
    df = pd.read_csv(CSV_INPUT)
    
    print("\n" + "=" * 85)
    print("🚀 CAMADA GOLD: HIGIENIZAÇÃO GLOBAL E MAPEAMENTO DA CAUDA LONGA DE ENTIDADES")
    print("=" * 85)
    print(f"-> Entidades brutas carregadas do log: {len(df)}")

    # Passo A: Limpeza de ruídos mecânicos, marcas d'água e stop-words que vazaram
    ruidos_transcricao = ["LEGENDA", "GENTE", "SÔNIA", "RUBERTI", "SÔNIA RUBERTI", "AQUI", "ACHO", "BRASIL", "VOU", "ANDRÉ", "PAULO", "LUCAS", "NÓS", "VAMOS", "OBRIGADO"]
    df = df[~df["Entidade"].isin(ruidos_transcricao)]

    # Passo B: Aplicação das regras de normalização de sinônimos
    df["Entidade_Tratada"] = df["Entidade"].apply(lambda x: MAPA_SINONIMOS.get(x, x))

    # Passo C: Reclassificação lógica por Quadrantes de Negócio
    df["Quadrante_Estratégico"] = df["Entidade_Tratada"].apply(classificar_por_quadrante)

    # Passo D: Agrupamento consolidado de 100% dos dados limpos
    consolidado = df.groupby(["Quadrante_Estratégico", "Entidade_Tratada"]).size().reset_index(name="Volume Real")
    consolidado = consolidado.sort_values(by=["Quadrante_Estratégico", "Volume Real"], ascending=[True, False])

    # Salvando a nova base Gold limpa para auditoria e RAG futuro
    gold_path = os.path.join(OUTPUT_DIR, "entidades_curadas_gold.csv")
    consolidado.to_csv(gold_path, index=False, encoding='utf-8')
    print(f"💾 [ARTEFATO GOLD SALVO]: Dataset higienizado exportado para: {gold_path}\n")

    # Exibição dos Quadrantes Estruturados direto na tela
    print("📊 DISTRIBUIÇÃO DAS ENTIDADES POR QUADRANTE DE NEGÓCIO (VISÃO COMPLETA REFINADA):")
    for quadrante in QUADRANTES.keys():
        print(f"\n📁 Quadrante: {quadrante}")
        df_quad = consolidado[consolidado["Quadrante_Estratégico"] == quadrante]
        if df_quad.empty:
            print("   (Nenhuma entidade mapeada nesta categoria)")
        for _, row in df_quad.head(8).iterrows():
            print(f"   • {row['Entidade_Tratada']} -> {row['Volume Real']} menções")
            
    # Exibir o que sobrou nos não classificados para monitorar a cauda longa residual
    print("\n🔍 Resíduo de Não Classificados (Top 5 para monitoramento):")
    df_outros = consolidado[consolidado["Quadrante_Estratégico"] == "Outros / Não Classificados"]
    for _, row in df_outros.head(5).iterrows():
        print(f"   • {row['Entidade_Tratada']} -> {row['Volume Real']} menções")

    print("\n" + "=" * 85)

if __name__ == "__main__":
    executar_curadoria()