# exemplos/aula06/agentos.py
# Dia 6 — AgentOS: serve 3 agentes via HTTP (porta 7777) para AgentUI/Gradio
# Rode a partir da raiz:  uv run python exemplos/aula06/agentos.py
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.os import AgentOS
from agno.db.sqlite import SqliteDb
from agno.tools.websearch import WebSearchTools

load_dotenv()

db = SqliteDb(session_table="soc_agents", db_file="tmp/agents.db")

# ── Agente 1: Threat Intelligence ──────────────────────────────────
agente_ti = Agent(
    name="Threat Intelligence",
    id="threat-intel",
    model=OpenAIChat(id="gpt-5.4-mini"),
    tools=[WebSearchTools()],
    db=db,
    description="Analista de Threat Intelligence. Pesquisa ameaças, IOCs e grupos de ataque.",
    instructions=[
        "Sempre inclua fontes quando possível",
        "Classifique ameaças por severidade: CRÍTICO | ALTO | MÉDIO | BAIXO",
    ],
    add_history_to_context=True,
    num_history_runs=5,
    markdown=True,
)

# ── Agente 2: Analista de Alertas ─────────────────────────────────
agente_alertas = Agent(
    name="Analista de Alertas",
    id="alert-analyst",
    model=OpenAIChat(id="gpt-5.4"),
    db=db,
    description="Especialista em triagem de alertas de segurança do SIEM.",
    instructions=[
        "Classifique sempre: CRÍTICO | ALTO | MÉDIO | BAIXO",
        "Indique se é provável falso positivo",
        "Sugira ações específicas e acionáveis",
    ],
    add_history_to_context=True,
    num_history_runs=5,
    markdown=True,
)

# ── Agente 3: Gerador de Relatórios ───────────────────────────────
agente_relatorios = Agent(
    name="Gerador de Relatórios",
    id="report-generator",
    model=OpenAIChat(id="gpt-5.4-mini"),
    db=db,
    description="Gera relatórios de incidentes para diferentes audiências.",
    instructions=[
        "Adapte o nível técnico: Executivo | Técnico | Operacional",
        "Inclua timeline, impacto e lições aprendidas",
    ],
    add_history_to_context=True,
    num_history_runs=5,
    markdown=True,
)

# ── AgentOS: serve os agentes via HTTP na porta 7777 ───────────────
agent_os = AgentOS(agents=[agente_ti, agente_alertas, agente_relatorios])
app = agent_os.get_app()

if __name__ == "__main__":
    agent_os.serve("agentos:app", reload=True)
