# exemplos/aula04/chat_persistente.py
# Dia 4 — Memória persistente entre execuções com SqliteDb
# Rode a partir da raiz:  uv run python exemplos/aula04/chat_persistente.py
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.db.sqlite import SqliteDb

load_dotenv()

agente = Agent(
    name="Blue Team Assistant",
    model=OpenAIChat(id="gpt-5.4-mini"),
    description="Analista de segurança blue team.",
    db=SqliteDb(
        session_table="blue_team_chat",
        db_file="tmp/agente.db",
    ),
    add_history_to_context=True,
    num_history_runs=10,
    markdown=True,
)

# session_id fixo = mesma memória entre execuções
agente.cli_app(session_id="sessao-principal", markdown=True)
