# exemplos/aula02/chat.py
# Dia 2 — Chat interativo com histórico em memória
# Rode a partir da raiz:  uv run python exemplos/aula02/chat.py
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat

load_dotenv()

agente = Agent(
    model=OpenAIChat(id="gpt-5.4-mini"),
    description="""Você é um analista de segurança especializado em blue team.
    Sempre estruture sua resposta com:
    1. Severidade: CRÍTICO | ALTO | MÉDIO | BAIXO
    2. Análise
    3. Ações recomendadas""",
    add_history_to_context=True,   # inclui o histórico da conversa no contexto
    num_history_runs=10,           # quantas trocas anteriores lembrar
    markdown=True,
)

# Chat interativo no terminal — o Agno cuida do loop e do histórico
agente.cli_app(markdown=True)
