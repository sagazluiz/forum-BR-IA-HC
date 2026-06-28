import os
import re
import pandas as pd
from mlx_lm import load, generate

OUTPUT_DIR = "dados/processed/metrics"
CSV_COGNITIVO = os.path.join(OUTPUT_DIR, "taxonomia_atrito_cognitivo_real.csv")
RELATORIO_SAIDA = os.path.join(OUTPUT_DIR, "sumario_executivo_forum_2026.md")

MODEL_PATH = "mlx-community/Qwen3.5-27B-4bit"

# Prompt de Sistema totalmente calibrado e blindado contra misturas de idiomas
PROMPT_SUMARIZADOR = """You are a Principal Technical Architect and Macroeconomic Analyst specialized in Infrastructure and AI Governance.
Your task is to synthesize a high-impact Executive Summary based on the provided data.
You MUST write the entire content of the report in professional Brazilian Portuguese. 

Follow this structural blueprint strictly, using these exact Markdown headers:

# 🏛️ SUMÁRIO EXECUTIVO: DIAGNÓSTICO E GOVERNANÇA DO ECOSSISTEMA BR-IA-HC

## 1. DESCOBERTAS CRÍTICAS (KEY FINDINGS)
[Escreva aqui uma síntese profunda das contradições operacionais do ecossistema de IA no Brasil, conectando fomento público e limites de infraestrutura]

## 2. MATRIZ DE ATRITOS E EVIDÊNCIAS REAIS
[Crie uma tabela Markdown contendo as colunas: | Entidade | Vetor de Dor | Síntese da Evidência Real |]

## 3. RECOMENDAÇÕES ESTRATÉGICAS PARA O SETOR
[Apresente recomendações táticas e acionáveis para mitigar os gargalos de infraestrutura, burocracia e custos de hardware]

Do not include conversational intros, explanations, or chatty conclusions. Start directly with the text."""

def estruturar_contexto_inferencia():
    if not os.path.exists(CSV_COGNITIVO):
        raise FileNotFoundError(f"❌ Base Gold não encontrada em {CSV_COGNITIVO}")
        
    df = pd.read_csv(CSV_COGNITIVO)
    
    # Filtra apenas os registros onde uma dor real foi identificada (descarta os "Neutros")
    df_dores = df[df["Categoria_Dor"].isin(["V1", "V2", "V3", "V4"])].copy()
    
    # Reduz dimensionalidade: agrupa e seleciona exemplos representativos por entidade/dor
    contexto_linhas = []
    for (entidade, dor), group in df_dores.groupby(["Entidade", "Categoria_Dor"]):
        # Pega até 3 exemplos reais de impacto para evitar estourar o contexto desnecessariamente
        exemplos = group.head(3)
        for _, row in exemplos.iterrows():
            contexto_linhas.append(
                f"- Entidade: {entidade} | Gargalo: {dor} | Evidência: {row['Evidencia_Texto']}"
            )
            
    return "\n".join(contexto_linhas)

def pipeline_sumario_executivo():
    print("\n" + "=" * 85)
    print("🚀 PIPELINE FINAL: COMPILANDO SUMÁRIO EXECUTIVO VIA QWEN3.5 NO METAL")
    print("=" * 85)
    
    try:
        contexto_evidencias = estruturar_contexto_inferencia()
        print(f"-> Evidências qualificadas extraídas da Camada Gold. Invocando LLM...")
    except FileNotFoundError as e:
        print(str(e))
        return

    # Ingestão física do modelo no Metal via MLX
    model, tokenizer = load(MODEL_PATH)
    
    # Formatação do Prompt Final com Assistant Prefill blindado em português
    prompt_input = (
        f"<|im_start|>system\n{PROMPT_SUMARIZADOR}<|im_end|>\n"
        f"<|im_start|>user\nConsolide o Sumário Executivo utilizando este conjunto de evidências reais extraídas do Fórum:\n\n{contexto_evidencias}<|im_end|>\n"
        f"<|im_start|>assistant\n# 🏛️ SUMÁRIO EXECUTIVO: DIAGNÓSTICO"
    )
    
    print("🧠 Processando compression semântica na GPU... Por favor, aguarde.")
    try:
        # CORREÇÃO: Expandido de 1500 para 3000 tokens para garantir o relatório completo sem truncamento
        resposta_llm = generate(model, tokenizer, prompt=prompt_input, max_tokens=3000, verbose=False)
        
        # Reconstrói o início do Markdown que usamos no prefill do assistant
        relatorio_completo = "# 🏛️ SUMÁRIO EXECUTIVO: DIAGNÓSTICO" + resposta_llm
        
        # Garante a existência do diretório de saída
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        
        # Persiste o artefato de conhecimento em disco
        with open(RELATORIO_SAIDA, "w", encoding="utf-8") as f:
            f.write(relatorio_completo)
            
        print("\n" + "=" * 85)
        print(f"💾 [ARTEFATO DE CONHECIMENTO COMPILADO]: Relatório salvo com sucesso.")
        print(f"📂 Caminho do arquivo: {RELATORIO_SAIDA}")
        print("=" * 85 + "\n")
        
    except Exception as e:
        print(f"❌ Erro crítico durante a geração do sumário: {str(e)}")

if __name__ == "__main__":
    pipeline_sumario_executivo()