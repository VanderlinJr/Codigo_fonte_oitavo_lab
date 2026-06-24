# Autor: Vanderlin Jr.

# Manipula caminhos de arquivos e variáveis de ambiente do sistema operacional
import os  
# Gerencia parâmetros e interações diretas com o interpretador do Python
import sys
# Extrai e processa textualmente o conteúdo de documentos em formato PDF
from pypdf import PdfReader
# Conecta o pipeline aos modelos de linguagem para análise semântica e IA
import openai    

print("Inicializando o Agente de IA: Auditor de Editais")

EDITAL_ENTRADA = r"C:\guiaagenteia\Edital PIBID_LP_2026_bolsistasID-2.pdf"
RELATORIO_SAIDA = r"C:\guiaagenteia\parecer_final.txt"

# Verificação de segurança: o arquivo PDF de entrada existe?
if not os.path.exists(EDITAL_ENTRADA):
    print(f"Erro Crítico: Arquivo '{EDITAL_ENTRADA}' não encontrado.")
    print("Por favor, verifique o caminho absoluto fornecido.")
    sys.exit()

# Conexão direcionada para o endpoint padrão do Ollama
client = openai.OpenAI(
    api_key="ollama",  # Preenchimento obrigatório para a biblioteca, ignorado pelo Ollama
    base_url="http://localhost:11434/v1",
)

# CONFIGURAÇÃO EXPLICÍTORA DO MODELO SOLICITADO
MODELO_ALVO = "qwen2.5:3b"
TEMPERATURA_ALVO = 0.0
CONTEXTO_ALVO = 4096

# =========================================================================
# Leitura e mapeamento do ambiente
# =========================================================================
print(f"[Percepção] Extraindo texto do arquivo local: '{EDITAL_ENTRADA}'...")
try:
    leitor = PdfReader(EDITAL_ENTRADA)
    texto_edital = ""
    for pagina in leitor.pages:
        texto_edital += pagina.extract_text() + "\n"
    print("[Percepção Concluída] Texto do edital totalmente mapeado na memória.\n")
except Exception as e:
    print(f"Erro ao ler o arquivo PDF: {e}")
    sys.exit()

# =========================================================================
# ANÁLISE / TOMADA DE DECISÃO
# =========================================================================
print(" O Agente está decidindo a estratégia de auditoria...")

prompt_analise = (
    "Você é um agente auditor. Analise o seguinte trecho de edital e determine a gravidade "
    "de sua situação em relação à Lei de Cotas (Lei nº 12.711, de 29 de agosto de 2012, Lei nº 14.723, de 13 de novembro de 2023 e Portaria Normativa nº 4, de 6 de abril de 2018 e atualizações).\n\n"
    f"Texto do Edital:\n{texto_edital[:1500]}...\n\n"
    "Responda estritamente com UMA das três palavras abaixo (sem pontos ou textos adicionais):\n"
    "CRITICO - Se houver falha evidente de valores antigos (ex: 1,5 salário mínimo ou falta de heteroidentificação).\n"
    "SUSPEITO - Se o texto for ambíguo ou confuso.\n"
    "REGULAR - Se o texto parecer seguir as normas básicas à primeira vista."
)

try:
    # Chamada explícita ao modelo configurado
    resposta_decisao = client.chat.completions.create(
        model=MODELO_ALVO,
        messages=[
            {"role": "user", "content": prompt_analise}
        ],
        max_tokens=50,
        temperature=TEMPERATURA_ALVO,
        extra_body={"options": {"num_ctx": CONTEXTO_ALVO}}  # Força o Ollama a subir o modelo com 4096 de contexto
    )
    
    # Captura e limpa a resposta textual da IA
    decisao_agente = resposta_decisao.choices[0].message.content.strip().upper()
    
    # Fallback caso o modelo inclua decorações no texto
    if "CRITICO" in decisao_agente: decisao_agente = "CRITICO"
    elif "SUSPEITO" in decisao_agente: decisao_agente = "SUSPEITO"
    else: decisao_agente = "REGULAR"
    
    print(f"[Análise Concluída] Decisão do Agente: Edital classificado como **{decisao_agente}**\n")
    
except Exception as e:
    print(f"Falha crítica na fase de Análise com o Ollama: {e}")
    print(f"Certifique-se de ter executado 'ollama run {MODELO_ALVO}' previamente.")
    sys.exit()

# =========================================================================
# Execução da tarefa baseada na decisão (Ação)
# =========================================================================
print(f"[Ação] Executando plano de auditoria customizado para o cenário {decisao_agente}...")

if decisao_agente == "CRITICO":
    diretriz_acao = (
        "FOCO DA AÇÃO: O edital possui erros graves e defasados de cotas. "
        "Crie um relatório rígido apontando as ilegalidades imediatamente (especialmente critérios de renda ou falta de bancas)."
    )
elif decisao_agente == "SUSPEITO":
    diretriz_acao = (
        "FOCO DA AÇÃO: O edital apresenta trechos ambíguos ou brechas jurídicas de cotas. "
        "Faça um pente-fino minucioso buscando onde o texto pode dar margem a processos judiciais."
    )
else:  # REGULAR
    diretriz_acao = (
        "FOCO DA AÇÃO: O edital parece em conformidade básica com as cotas. "
        "Faça uma validação de rotina padrão e sugira melhorias de clareza textual se achar necessário."
    )

prompt_final = (
    f"Instruções do Sistema: Você é um Auditor Jurídico sênior especialista na legislação brasileira de cotas.\n"
    f"{diretriz_acao}\n\n"
    f"Texto Completo do Edital:\n{texto_edital[:10000]}\n\n" 
    "Gere o parecer final estruturado estritamente com os seguintes blocos em Markdown:\n"
    "###  TÍTULO DO EDITAL ANALISADO\n"
    "###  DIAGNÓSTICO DE CONFORMIDADE\n"
    "###  IRREGULARIDADES DETECTADAS\n"
    "###  RECOMENDAÇÕES DE ADEQUAÇÃO"
)

try:
    # Segunda chamada gerando o parecer através das configurações explícitas
    resposta_final = client.chat.completions.create(
        model=MODELO_ALVO,
        messages=[
            {"role": "user", "content": prompt_final}
        ],
        max_tokens=2048,
        temperature=TEMPERATURA_ALVO,
        extra_body={"options": {"num_ctx": CONTEXTO_ALVO}}
    )
    
    parecer_final = resposta_final.choices[0].message.content
    
    # Exibe no console
    print("=" * 60)
    print("PARECER FINAL DO AGENTE DE IA")
    print("=" * 60)
    print(parecer_final)
    print("=" * 60)
    
    # Gravação física do relatório
    print(f"[Persistência] Gravando relatório técnico em '{RELATORIO_SAIDA}'...")
    os.makedirs(os.path.dirname(RELATORIO_SAIDA), exist_ok=True)
    with open(RELATORIO_SAIDA, "w", encoding="utf-8") as f:
        f.write(parecer_final)
        
    print("\n[Status] Ciclo completo do agente encerrado com sucesso!")

except Exception as e:
    print(f"[Falha crítica na fase de Ação: {e}")



