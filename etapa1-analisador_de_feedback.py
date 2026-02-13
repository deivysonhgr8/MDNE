"""
PROJETO: Analisador Inteligente de Feedbacks de Clientes
DISCIPLINA: Processamento de Linguagem Natural
ETAPA: 1 (RE e spaCy)
COMPONENTES: 3 (Mínimo 150 linhas totais)
"""

import re
import spacy
import time

# --- CARREGAMENTO DO MODELO (TEORIA) ---
# O spaCy utiliza uma pipeline de processamento que inclui:
# Tokenizer, Tagger, Parser e NER (Reconhecimento de Entidades).
try:
    nlp = spacy.load("pt_core_news_lg")
except OSError:
    print("Baixando modelo do spaCy... Por favor, aguarde.")
    import os
    os.system("python -m spacy download pt_core_news_lg")
    nlp = spacy.load("pt_core_news_lg")

class AnalisadorFeedbackPremium:
    """
    Classe responsável pelo processamento linguístico utilizando 
    regras rígidas (Regex) e inteligência gramatical (spaCy).
    """

    def __init__(self):
        # 1. DEFINIÇÃO DE EXPRESSÕES REGULARES (RE)
        # Padrão para valores financeiros em Real (R$)
        self.re_financeiro = r"R\$\s?\d+(?:[.,]\d+)?"
        
        # Padrão para detecção de sentimentos extremos (Urgência)
        self.re_urgencia = r"(péssimo|horrível|lixo|fraude|urgente|atraso|não funciona|absurdo)"
        
        # Padrão para identificar protocolos de atendimento e hashtags
        self.re_protocolo = r"(#\d{4,}|ID:\s?\d+)"
        
        # Padrão para detectar gritos (palavras em Caps Lock com +4 letras)
        self.re_caps = r"\b[A-Z]{4,}\b"
        
        # Padrão para extração de e-mails para contato automático
        self.re_email = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"

        # Contadores para o Relatório Final (Business Intelligence)
        self.estatisticas = {"critico": 0, "alerta": 0, "positivo": 0}

    def limpar_texto(self, texto):
        """
        Pré-processamento: Remove excesso de espaços e limpa caracteres especiais
        que podem atrapalhar a análise do spaCy.
        """
        texto_limpo = re.sub(r'\s+', ' ', texto).strip()
        return texto_limpo

    def analisar_mensagem(self, texto_bruto):
        """
        Orquestra a análise completa da mensagem.
        """
        texto = self.limpar_texto(texto_bruto)
        print("\n" + "="*70)
        print(f"PROCESSANDO: {texto[:60]}...")

        # --- CAMADA 1: EXPRESSÕES REGULARES (RE) ---
        valor = re.search(self.re_financeiro, texto)
        protocolo = re.search(self.re_protocolo, texto)
        email = re.search(self.re_email, texto)
        termos_urgentes = re.findall(self.re_urgencia, texto, re.IGNORECASE)
        gritos = re.findall(self.re_caps, texto)

        # --- CAMADA 2: SPACY (PLN) ---
        doc = nlp(texto)
        
        # Extração de Entidades (NER): Identifica Marcas, Locais e Pessoas
        entidades = [(ent.text, ent.label_) for ent in doc.ents]
        
        # Extração de Noun Chunks: Entende os 'objetos' da reclamação
        # Ex: 'entrega do produto', 'atendimento da loja'
        assuntos = [chunk.text for chunk in doc.noun_chunks if len(chunk.text) > 3]

        # --- CAMADA 3: LÓGICA DE SCORE (TEORIA DE DECISÃO) ---
        score = 0
        if termos_urgentes: score += 2
        if len(gritos) >= 2: score += 1
        if valor: score += 1 # Reclamações com dinheiro envolvido são prioridade

        # Classificação Final
        if score >= 3:
            sentimento = "🔴 CRÍTICO / RECLAMAÇÃO URGENTE"
            self.estatisticas["critico"] += 1
        elif score >= 1:
            sentimento = "🟡 ALERTA DE INSATISFAÇÃO"
            self.estatisticas["alerta"] += 1
        else:
            sentimento = "🟢 NEUTRO OU POSITIVO"
            self.estatisticas["positivo"] += 1

        self.exibir_resultados(sentimento, valor, protocolo, email, entidades, assuntos)

    def exibir_resultados(self, sentiment, v, p, e, ents, chunks):
        """
        Apresenta os dados formatados (Referência para o slide de execução).
        """
        print(f"RESULTADO: {sentiment}")
        if v: print(f"💰 Valor Identificado: {v.group()}")
        if p: print(f"🆔 Protocolo Encontrado: {p.group()}")
        if e: print(f"📧 Contato Extraído: {e.group()}")
        
        if ents:
            print(f"🏢 Entidades (NER): {ents}")
        
        print(f"🔍 Principais Tópicos: {chunks[:3]}")
        time.sleep(0.5) # Simula processamento em tempo real

    def gerar_relatorio_final(self):
        """
        Exibe métricas de negócio ao final da execução.
        """
        print("\n" + "X"*70)
        print("RELATÓRIO FINAL DE ATENDIMENTO")
        print(f"Total Críticos: {self.estatisticas['critico']}")
        print(f"Total Alertas: {self.estatisticas['alerta']}")
        print(f"Total Positivos: {self.estatisticas['positivo']}")
        print("X"*70)

# --- BASE DE DADOS EXPANDIDA (MOCK DATA) ---
base_feedbacks = [
    "O suporte da Samsung não responde há 10 dias! Um absurdo, paguei R$ 3.200,00 e quero reembolso urgente.",
    
    "A entrega da Amazon foi excelente, chegou muito rápido no Rio de Janeiro. Recomendo!",
    
    "O aplicativo do banco está LIXO. Tentei abrir 5 vezes e dá erro no ID: 998822. PÉSSIMO ATENDIMENTO!",
    
    "Gostaria de falar com o suporte sobre o pedido #9910. Meu email é cliente@gmail.com. ME AJUDEM!!!",
    
    "O preço de R$ 89,90 na Magazine Luiza está justo, mas o frete para a UFPB é caro.",
    
    "Atendimento nota dez do funcionário Ricardo. Ele resolveu tudo rápido no setor financeiro.",
    
    "PRODUTO HORRÍVEL! Não comprem na Loja X. A tela quebrou em 2 dias e ninguém atende o telefone.",
    
    "A infraestrutura da empresa em João Pessoa é maravilhosa. Parabéns pelo novo escritório.",
    
    "O sistema está fora do ar. Preciso emitir a nota de R$ 1.500,00 AGORA! Isso é um atraso absurdo.",
    
    "Muito satisfeito com o curso de Data Science. O conteúdo de spaCy e RE é muito prático."
]

# --- BLOCO DE EXECUÇÃO ---
if __name__ == "__main__":
    analisador = AnalisadorFeedbackPremium()
    
    print("INICIANDO SISTEMA DE TRIAGEM AUTOMATIZADA...")
    print("Carregando módulos de Expressões Regulares e spaCy NLP...")
    
    for mensagem in base_feedbacks:
        analisador.analisar_mensagem(mensagem)
        
    analisador.gerar_relatorio_final()