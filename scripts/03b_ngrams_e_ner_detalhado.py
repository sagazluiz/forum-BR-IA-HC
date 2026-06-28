import os
import re
import pandas as pd
import spacy
from sklearn.feature_extraction.text import CountVectorizer
from collections import Counter

# Carrega o modelo estatístico
nlp = spacy.load("pt_core_news_lg")

# Lista de Stopwords estendida (mesma que salvou o TF-IDF)
STOPWORDS_UNIFICADAS = set(nlp.Defaults.stop_words).union({
    "gente", "acho", "hoje", "aqui", "então", "né", "tá", "sabe", "vamos", 
    "falar", "coisa", "bem", "vou", "vai", "fala", "quero", "ver", "fazer", 
    "disso", "disse", "dizer", "olhar", "trabalhar", "exemplo", "alguma", 
    "ter", "comentou", "ficou", "passar", "trazer", "dessa", "desse", "disso",
    "dentro", "grande", "primeiro", "ponto", "questão", "caso", "fiquei",
    "onde", "quando", "como", "muito", "tudo", "nada", "todos", "sobre"
})

OUTPUT_DIR = "dados/processed/metrics"

def carregar_corpus_silver(arquivos):
    corpus = {}
    for dia, path in arquivos.items():
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                linhas = f.readlines()
            texto_puro = " ".join([re.sub(r'\[.*?\]', '', l).strip() for l in linhas])
            corpus[dia] = texto_puro
    return corpus

def extrair_ngrams(corpus, n, top_k=5):
    """Extrai os N-Grams mais frequentes usando a matriz de contagem clássica de RI."""
    vectorizer = CountVectorizer(ngram_range=(n, n), stop_words=list(STOPWORDS_UNIFICADAS))
    docs_nomes = list(corpus.keys())
    docs_conteudo = list(corpus.values())
    
    matrix = vectorizer.fit_transform(docs_conteudo)
    vocab = vectorizer.get_feature_names_out()
    
    resultados = {}
    for idx, nome in enumerate(docs_nomes):
        contagens = matrix.getrow(idx).toarray()[0]
        top_indices = contagens.argsort()[-top_k:][::-1]
        resultados[nome] = [(vocab[i], int(contagens[i])) for i in top_indices if contagens[i] > 0]
    return resultados

def analisar_ner_detalhado(corpus):
    """Filtra e consolida as entidades nomeadas (ML) extraídas por categoria de negócio."""
    orgs, locs, misc = [], [], []
    
    for dia, texto in corpus.items():
        # Amostragem segura de 200k caracteres para o buffer do spaCy
        doc = nlp(texto[:200000])
        for ent in doc.ents:
            termo = ent.text.upper().strip().replace("\n", " ")
            termo = re.sub(r'[^\w\s\-\.]', '', termo)
            if len(termo) > 2 and termo.lower() not in STOPWORDS_UNIFICADAS:
                if ent.label_ == "ORG" and "GENTE" not in termo:
                    orgs.append(termo)
                elif ent.label_ == "LOC":
                    locs.append(termo)
                elif ent.label_ == "MISC":
                    misc.append(termo)
                    
    return Counter(orgs).most_common(5), Counter(locs).most_common(5), Counter(misc).most_common(5)

if __name__ == "__main__":
    arquivos_projeto = {
        "Dia 1": "dados/processed/dia01_inteiro_final.txt",
        "Dia 2": "dados/processed/dia02_inteiro_final.txt",
        "Dia 3": "dados/processed/dia03_inteiro_final.txt",
        "Dia 4": "dados/processed/dia04_inteiro_final.txt"
    }
    
    corpus = carregar_corpus_silver(arquivos_projeto)
    
    print("\n" + "=" * 85)
    print("📊 COMPLEMENTO DA FASE 3: DETALHAMENTO DE N-GRAMS E RECONHECIMENTO DE ENTIDADES (ML)")
    print("=" * 85)
    
    # 1. Extração de Bigramas e Trigramas (Recuperação de Informação)
    print("\n[EXTRAÇÃO DE BIGRAMAS MAIS FREQUENTES (N=2)]")
    bigramas = extrair_ngrams(corpus, n=2)
    for dia, termos in bigramas.items():
        print(f"📌 {dia}: " + " | ".join([f"'{t[0]}' ({t[1]}x)" for t in termos]))
        
    print("\n[EXTRAÇÃO DE TRIGRAMAS MAIS FREQUENTES (N=3)]")
    trigramas = extrair_ngrams(corpus, n=3)
    for dia, termos in trigramas.items():
        print(f"📌 {dia}: " + " | ".join([f"'{t[0]}' ({t[1]}x)" for t in termos]))
        
    # 2. Exibição das Entidades Nomeadas (Machine Learning - Validação H2)
    print("\n" + "=" * 85)
    print("🏷️  LAUDO DE RECONHECIMENTO DE ENTIDADES NOMEADAS (MÉTRICAS DO MODELO SPACY):")
    print("=" * 85)
    
    top_orgs, top_locs, top_misc = analisar_ner_detalhado(corpus)
    
    print("\n🏢 TOP 5 ORGANIZAÇÕES / INSTITUIÇÕES RECONHECIDAS:")
    for entidade, qtd in top_orgs:
        print(f"   • {entidade} -> {qtd} menções")
        
    print("\n📍 TOP 5 LOCALIDADES RECONHECIDAS:")
    for entidade, qtd in top_locs:
        print(f"   • {entidade} -> {qtd} menções")
        
    print("\n💻 TOP 5 TERMOS TÉCNICOS / MISCELÂNEA RECONHECIDOS:")
    for entidade, qtd in top_misc:
        print(f"   • {entidade} -> {qtd} menções")
    print("\n" + "=" * 85)