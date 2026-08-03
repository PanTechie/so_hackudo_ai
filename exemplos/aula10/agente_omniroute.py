# exemplos/aula10/agente_omniroute.py
# Aula 10 — Conectar o Agno ao OmniRoute (gateway self-hosted, OpenAI-compatible)
#
# Antes de rodar, suba o OmniRoute em outro terminal:
#   npm install -g omniroute
#   omniroute            # API em http://localhost:20128/v1
#
# Como é OpenAI-compatible, o Agno conecta via OpenAILike apontando o base_url
# para o endpoint local. Nenhuma credencial sai da sua máquina.
# Rode a partir da raiz:  uv run python exemplos/aula10/agente_omniroute.py
import os
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai.like import OpenAILike

load_dotenv()

# endereço do OmniRoute local (ajuste se mudou a porta)
OMNIROUTE_URL = os.getenv("OMNIROUTE_URL", "http://localhost:20128/v1")

agente = Agent(
    model=OpenAILike(
        id="auto",             # OmniRoute escolhe o provedor disponível
        base_url=OMNIROUTE_URL,
        api_key="local",       # OmniRoute é local; a chave é só um placeholder
    ),
    description="Analista de segurança blue team (via gateway local OmniRoute).",
    markdown=True,
)

agente.print_response("O que é um ataque de pass-the-hash e como detectá-lo?")
