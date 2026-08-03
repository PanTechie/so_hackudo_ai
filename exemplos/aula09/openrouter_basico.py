# exemplos/aula09/openrouter_basico.py
# Aula 09 — Primeira chamada via OpenRouter (um endpoint, todos os modelos)
# Requer OPENROUTER_API_KEY no .env
# Rode a partir da raiz:  uv run python exemplos/aula09/openrouter_basico.py
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openrouter import OpenRouter

load_dotenv()

agente = Agent(
    model=OpenRouter(id="openai/gpt-5.4-mini"),
    description="Analista de segurança blue team.",
    markdown=True,
)

agente.print_response("Liste os 5 IoCs mais comuns em ataques de ransomware.")
