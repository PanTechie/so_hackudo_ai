# exemplos/aula09/comparar_modelos.py
# Aula 09 — Mesma tarefa em vários modelos, lado a lado
# Rode a partir da raiz:  uv run python exemplos/aula09/comparar_modelos.py
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openrouter import OpenRouter

load_dotenv()

TAREFA = """
Analise o seguinte alerta e classifique a severidade:

Failed password for root from 185.220.101.45 port 4892 ssh2 — 47 attempts in 60s.
Conectado com sucesso às 03:17. Seguido de download de script via wget.

Responda: severidade, tipo de ataque e 3 ações imediatas.
"""

modelos = [
    ("openai/gpt-5.4-mini", "GPT-5.4 mini (OpenAI)"),
    ("anthropic/claude-sonnet-4-5", "Claude Sonnet 4.5 (Anthropic)"),
    ("google/gemini-2.0-flash", "Gemini 2.0 Flash (Google)"),
    ("meta-llama/llama-3.3-70b-instruct", "Llama 3.3 70B (Meta)"),
    ("deepseek/deepseek-chat", "DeepSeek Chat"),
]

for model_id, nome in modelos:
    print(f"\n{'=' * 60}\n🤖 {nome}\n{'=' * 60}")
    agente = Agent(model=OpenRouter(id=model_id), markdown=False)
    agente.print_response(TAREFA)
