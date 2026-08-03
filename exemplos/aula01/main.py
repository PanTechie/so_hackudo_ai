# exemplos/aula01/main.py
# Dia 1 — Primeira chamada com Agno ("Olá, IA!")
# Rode a partir da raiz do projeto:  uv run python exemplos/aula01/main.py
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat

load_dotenv()  # carrega a OPENAI_API_KEY do .env

agente = Agent(
    model=OpenAIChat(id="gpt-5.4-mini"),
    description="Analista de segurança blue team.",
    markdown=True,
)

agente.print_response("Liste os 5 IoCs mais comuns em ataques de phishing.")
