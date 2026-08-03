# exemplos/aula03/formato_json.py
# Dia 3 — Saída estruturada em JSON, parseada com json.loads
# Rode a partir da raiz:  uv run python exemplos/aula03/formato_json.py
import json
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat

load_dotenv()

agente = Agent(
    model=OpenAIChat(id="gpt-5.4-mini"),
    description="""Você é um sistema automatizado de análise de alertas de segurança.
    Retorne SEMPRE um JSON válido com exatamente esta estrutura, sem texto adicional:
    {
      "tipo_ataque": "string",
      "severidade": "CRÍTICO | ALTO | MÉDIO | BAIXO",
      "ip_origem": "string ou null",
      "usuario_alvo": "string ou null",
      "acoes_recomendadas": ["ação 1", "ação 2"],
      "falso_positivo": true/false
    }""",
)

log = "Failed password for root from 185.220.101.45 port 4892 ssh2 — 47 attempts in 60s"

resposta = agente.run(f"Analise:\n{log}", stream=False)

try:
    dados = json.loads(resposta.content)
    print(f"Tipo: {dados['tipo_ataque']}")
    print(f"Severidade: {dados['severidade']}")
    print(f"Falso positivo: {dados['falso_positivo']}")
    print(f"Ações: {', '.join(dados['acoes_recomendadas'])}")
except json.JSONDecodeError:
    print(f"Resposta não foi JSON: {resposta.content}")
