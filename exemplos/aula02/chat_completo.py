# exemplos/aula02/chat_completo.py
# Dia 2 — Chat completo: histórico + temperatura + web search
# Rode a partir da raiz:  uv run python exemplos/aula02/chat_completo.py
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.websearch import WebSearchTools

load_dotenv()

agente = Agent(
    name="Blue Team Assistant",
    model=OpenAIChat(id="gpt-5.4", temperature=0.2),
    description="Analista de segurança sênior especializado em blue team.",
    instructions=[
        "Classifique sempre a severidade: CRÍTICO | ALTO | MÉDIO | BAIXO",
        "Seja técnico, objetivo e acionável",
        "Quando precisar de informações atuais sobre CVEs ou IOCs, use a busca",
    ],
    tools=[WebSearchTools()],
    add_history_to_context=True,
    num_history_runs=10,
    markdown=True,
)

agente.cli_app(markdown=True)
