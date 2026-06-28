import os
import re
import json
import sys
import time
import pandas as pd
from mlx_lm import load, generate

OUTPUT_DIR = "dados/processed/metrics"
OS_ARQUIVOS = {
    "Dia 1": "dados/processed/dia01_inteiro_final.txt",
    "Dia 2": "dados/processed/dia02_inteiro_final.txt",
    "Dia 3": "dados/processed/dia03_inteiro_final.txt",
    "Dia 4": "dados/processed/dia04_inteiro_final.txt"
}

MODEL_PATH = "mlx-community/Qwen3.5-27B-4bit"

DICIONARIO_LIMPEZA = {
    "SENAPAD": "SINAPAD", "SENAPADS": "SINAPAD", "SENAPAT": "SINAPAD",
    "SENAPADES": "SINAPAD", "SINAPED": "SINAPAD",
    "MINISTÉRIO DA CIÊNCIA": "MCTI", "MINISTÉRIO": "MCTI",
    "SANTOS DUMONT": "SANTOS DUMONT (HPC)",
    "ELDORADO": "INSTITUTO ELDORADO",
    "INSTITUTO DE PESQUISA ELDORADO": "INSTITUTO ELDORADO"
}

PROMPT_SISTEMA = """You are a strict data extraction algorithm. Do not think step by step. Do not write intros or explanations.
Respond ONLY with a valid JSON object matching this schema:
{
    "categoria_dor": "V1", "V2", "V3", "V4" or "Nenhuma",
    "analise_contextual": "One sentence summary of the bottleneck",
    "evidencia_texto": "Exact text quote"
}

Categories:
- V1: Import Dependency / Hardware Cost
- V2: Energy Bottleneck / Data Center Infrastructure
- V3: Workforce Scarcity / Talent Retention
- V4: Bureaucracy / Public Resource Contingency
- Nenhuma: Positive/Neutral context"""

def aplicar_governanca_texto(texto):
    texto_upper = texto.upper()
    for erro, correcao in DICIONARIO_LIMPEZA.items():
        texto_upper = texto_upper.replace(erro, correcao)
    return texto_upper

def extrair_janelas_contexto(entidades_alvo):
    janelas = []
    for dia, path in OS_ARQUIVOS.items():
        if not os.path.exists(path): continue
        with open(path, 'r', encoding='utf-8') as f:
            for linha in f:
                linha_limpa = re.sub(r'\[.*?\]', '', linha).strip()
                if len(linha_limpa) > 40:
                    linha_tratada = aplicar_governanca_texto(linha_limpa)
                    for ent in entidades_alvo:
                        if ent in linha_tratada:
                            janelas.append({"entidade": ent, "texto": linha_tratada, "dia": dia})
    return janelas

def pipeline_cognitivo_gold():
    print("\n" + "=" * 85)
    print("🚀 NATIVE PRO-PIPELINE: CARREGANDO QWEN3.5-27B DIRETO NA MEMÓRIA UNIFICADA VIA MLX")
    print("=" * 85)
    
    model, tokenizer = load(MODEL_PATH)
    
    entidades_ancoras = ["NVIDIA", "AMD", "MCTI", "SINAPAD", "LNCC", "PETROBRAS"]
    janelas = extrair_janelas_contexto(entidades_ancoras)
    total_janelas = len(janelas)
    print(f"-> {total_janelas} janelas contextuais preparadas.")
    
    print("\n" + "-" * 50)
    print("🔬 INICIANDO BLOCO DE TESTE DE INTEGRIDADE (AMOSTRA: 3 JANELAS)")
    print("-" * 50)
    
    testes_sucesso = 0
    t_inicio_teste = time.time()
    
    for idx in range(min(3, total_janelas)):
        item = janelas[idx]
        ent = item["entidade"]
        contexto = item["texto"]
        
        # Injeção de papel do assistente forçando o início do JSON puro
        prompt_input = (
            f"<|im_start|>system\n{PROMPT_SISTEMA}<|im_end|>\n"
            f"<|im_start|>user\nAnalyze '{ent}' inside this transcript context:\n\"{contexto}\"<|im_end|>\n"
            f"<|im_start|>assistant\n{{"
        )
        
        print(f"\n👉 Testando Janela {idx+1} [Entidade: {ent}]:")
        try:
            # max_tokens reduzido pois a resposta direta em JSON gasta pouquíssimos tokens
            resposta_llm = generate(model, tokenizer, prompt=prompt_input, max_tokens=150, verbose=False)
            
            # Reconstrói a string do JSON injetando a chave que abrimos no prefill
            resposta_completa = "{" + resposta_llm.strip()
            print(f"🤖 Resposta Capturada:\n{resposta_completa}")
            
            match = re.search(r'\{.*\}', resposta_completa, re.DOTALL)
            resposta_limpa = match.group(0).strip() if match else resposta_completa.strip()
            
            dados_json = json.loads(resposta_limpa)
            print(f"✅ Parser JSON: Sucesso! Categoria: {dados_json.get('categoria_dor')}")
            testes_sucesso += 1
        except Exception as e:
            print(f"❌ Falha no Teste: {str(e)}")
            
    t_fim_teste = time.time()
    tempo_medio = (t_fim_teste - t_inicio_teste) / 3 if testes_sucesso > 0 else 0
    
    print("\n" + "-" * 50)
    print(f"📊 BALANÇO DO TESTE: {testes_sucesso}/3 passaram sem quebras.")
    print(f"⏱️  Tempo médio projetado por janela: {tempo_medio:.2f} segundos.")
    print(f"🔮 Tempo total estimado para o lote completo: {(tempo_medio * total_janelas) / 60:.2f} minutos.")
    print("-" * 50)
    
    if testes_sucesso == 0:
        print("❌ Abortando: Ajuste o prompt antes de prosseguir.")
        return
        
    confirmacao = input("\nO output estruturado está satisfatório? Deseja processar as 313 janelas? (s/n): ").strip().lower()
    if confirmacao != 's':
        print("🚫 Processamento abortado pelo usuário.")
        return

    print("\n🚀 Liberando lote completo no Metal...")
    registros_finais = []
    
    for idx, item in enumerate(janelas):
        ent = item["entidade"]
        contexto = item["texto"]
        dia = item["dia"]
        
        sys.stdout.write(f"\r🧠 [GPU/METAL] Processando: {idx + 1}/{total_janelas} ({((idx+1)/total_janelas)*100:.1f}%) | Entidade: {ent:<12}")
        sys.stdout.flush()
        
        prompt_input = (
            f"<|im_start|>system\n{PROMPT_SISTEMA}<|im_end|>\n"
            f"<|im_start|>user\nAnalyze '{ent}' inside this transcript context:\n\"{contexto}\"<|im_end|>\n"
            f"<|im_start|>assistant\n{{"
        )
        
        try:
            resposta_llm = generate(model, tokenizer, prompt=prompt_input, max_tokens=150, verbose=False)
            resposta_completa = "{" + resposta_llm.strip()
            match = re.search(r'\{.*\}', resposta_completa, re.DOTALL)
            resposta_limpa = match.group(0).strip() if match else resposta_completa.strip()
            dados_json = json.loads(resposta_limpa)
            
            registros_finais.append({
                "Dia": dia,
                "Entidade": ent,
                "Categoria_Dor": dados_json.get("categoria_dor", "Nenhuma"),
                "Analise_Contextual": dados_json.get("analise_contextual", ""),
                "Evidencia_Texto": dados_json.get("evidencia_texto", "")
            })
        except Exception:
            continue

    sys.stdout.write("\r" + " " * 100 + "\r")
    sys.stdout.flush()

    if registros_finais:
        df_gold_atrito = pd.DataFrame(registros_finais)
        csv_saida = os.path.join(OUTPUT_DIR, "taxonomia_atrito_cognitivo_real.csv")
        df_gold_atrito.to_csv(csv_saida, index=False, encoding='utf-8')
        print(f"💾 [ARTEFATO COGNITIVO NATIVO SALVO]: {len(df_gold_atrito)} análises concluídas em: {csv_saida}")
    else:
        print("❌ Erro crítico: Nenhuma janela pôde ser processada no lote de produção.")
    print("=" * 85 + "\n")

if __name__ == "__main__":
    pipeline_cognitivo_gold()