import time
import os
import torch
import whisper

def rodar_pipeline_producao_blindado():
    # -------------------------------------------------------------------------
    # 1. ARQUIVOS DE ENTRADA E SAÍDA (Ajustado para o Dia 3 Completo)
    # -------------------------------------------------------------------------
    audio_input = "dados/raw/Fórum Brasileiro de IA e Computação de Alto Desempenho - Dia 4 [bo8MH_w5koY].mp3"
    output_dir = "dados/processed"
    output_txt = os.path.join(output_dir, "dia04_inteiro_final.txt")
    
    print("=" * 70)
    print("PIPELINE PRODUCTION-READY - BLINDAGEM FP32 ANTI-NAN ACIONADA")
    print(f"Alvo: {audio_input}")
    print("=" * 70)
    
    os.makedirs(output_dir, exist_ok=True)
    tempo_inicio = time.time()
    
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    print(f"🏎️  Hardware Ativo: {device.upper()} (Aceleração Metal via PyTorch)")
    
    # -------------------------------------------------------------------------
    # CORREÇÃO CRÍTICA 1: Forçar precisão FP32 global para evitar underflow no MPS
    # -------------------------------------------------------------------------
    torch.set_default_dtype(torch.float32)
    
    # -------------------------------------------------------------------------
    # 2. CARREGAMENTO DO MODELO ORIGINAL
    # -------------------------------------------------------------------------
    print("Carregando o modelo large-v3...")
    model = whisper.load_model("large-v3", device=device)
    
    print("\nTriturando o áudio na GPU... Gravando direto no disco...")
    print("-> Monitoramento ativo contra loopings e estouros numéricos. Aguarde...")
    
    # -------------------------------------------------------------------------
    # 3. TRANSCRIÇÃO RESILIENTE (ANTI-ALUCINAÇÃO RADICAL)
    # -------------------------------------------------------------------------
    resultado = model.transcribe(
        audio=audio_input,
        language="pt",
        task="transcribe",
        verbose=False,                   
        beam_size=5,                     
        best_of=5,
        fp16=False,                      # Mantém a segurança do silício Apple
        
        # --- BLINDAGEM DE GOVERNANÇA CONTRA LOOPS ---
        temperature=(0.0, 0.2, 0.4),     # Abre um pouco mais a variação
        compression_ratio_threshold=2.2, # Reduzido de 2.4 para pegar repetições mais cedo
        no_speech_threshold=0.4,         # Mais agressivo para dropar ruído branco
        condition_on_previous_text=False,# QUEBRA O VÍCIO: Não passa o texto gerado para o próximo bloco
        suppress_tokens=[-1],            # Ativa lista negra de tokens de alucinação do Whisper
        
        initial_prompt=(
            "Fórum Brasileiro de Inteligência Artificial e Computação de Alto Desempenho. "
        )
    )
    
    # -------------------------------------------------------------------------
    # 4. PERSISTÊNCIA NA CAMADA GOLD
    # -------------------------------------------------------------------------
    with open(output_txt, "w", encoding="utf-8") as f:
        for segment in resultado["segments"]:
            inicio = segment["start"]
            fim = segment["end"]
            texto = segment["text"].strip()
            f.write(f"[{inicio:07.2f}s -> {fim:07.2f}s] {texto}\n")
            
    # -------------------------------------------------------------------------
    # 5. DASHBOARD FINAL
    # -------------------------------------------------------------------------
    tempo_total_segundos = time.time() - tempo_inicio
    print("\n" + "=" * 70)
    print("DASHBOARD DE CONCLUSÃO DO PIPELINE")
    print("=" * 70)
    print(f"✅ Arquivo salvo com sucesso em: {output_txt}")
    print(f"⏱️ Tempo de execução: {tempo_total_segundos:.2f} segundos")
    print("=" * 70)

if __name__ == "__main__":
    rodar_pipeline_producao_blindado()