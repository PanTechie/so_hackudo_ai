# exemplos/aula04/agente_threat_intel.py
# Dia 4 — Agente de Threat Intelligence com tools personalizadas + web search
# Rode a partir da raiz:  uv run python exemplos/aula04/agente_threat_intel.py
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.websearch import WebSearchTools

from tools.threat_intel import verificar_ip_abuseipdb, verificar_hash_malwarebazaar

load_dotenv()

agente_ti = Agent(
    name="Threat Intelligence Analyst",
    model=OpenAIChat(id="gpt-5.4"),
    description="""Analista de Threat Intelligence especializado.
    Use as ferramentas para investigar IOCs e ameaças.
    Sempre correlacione múltiplas fontes antes de concluir.""",
    instructions=[
        "Para IPs suspeitos: verifique AbuseIPDB E pesquise na web",
        "Para hashes: sempre verifique o MalwareBazaar",
        "Classifique: CONFIRMADA | SUSPEITA | FALSO POSITIVO",
        "Inclua recomendações de contenção específicas",
    ],
    tools=[
        verificar_ip_abuseipdb,
        verificar_hash_malwarebazaar,
        WebSearchTools(),
    ],
    markdown=True,
)

agente_ti.print_response(
    "Investigue o IP 185.220.101.45 que fez login SSH no nosso servidor. "
    "É malicioso? O que devo fazer?",
    stream=True,
)
