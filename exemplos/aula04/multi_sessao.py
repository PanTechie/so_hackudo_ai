# exemplos/aula04/multi_sessao.py
# Dia 4 — Múltiplas sessões isoladas com um mesmo banco
# Rode a partir da raiz:  uv run python exemplos/aula04/multi_sessao.py
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.db.sqlite import SqliteDb

load_dotenv()

db = SqliteDb(session_table="sessoes_soc", db_file="tmp/sessoes.db")


def criar_sessao(analista_id: str) -> Agent:
    return Agent(
        model=OpenAIChat(id="gpt-5.4-mini"),
        description="Analista de segurança blue team.",
        db=db,
        add_history_to_context=True,
        num_history_runs=5,
        markdown=True,
    )


# Cada analista tem seu próprio histórico isolado
agente = criar_sessao("carlos")
agente.print_response(
    "Investigando movimentação lateral no prod-01.",
    session_id="carlos-20250615",
)
