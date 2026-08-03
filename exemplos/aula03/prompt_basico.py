# exemplos/aula03/prompt_basico.py
# Dia 3 — Regras de um bom prompt: precisão vs ambiguidade
# Rode a partir da raiz:  uv run python exemplos/aula03/prompt_basico.py
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat

load_dotenv()

agente = Agent(model=OpenAIChat(id="gpt-5.4-mini"), markdown=True)

# ❌ Ruim — ambíguo
# agente.print_response("Analise este log e me diga se tem algo errado.")

# ✅ Bom — preciso
agente.print_response("""Analise o log abaixo e identifique:
1. Se há tentativas de autenticação mal-sucedidas (mais de 5 em 60 segundos)
2. Se há acessos de IPs fora do intervalo 192.168.1.0/24
3. Se há comandos suspeitos executados após autenticação

Responda com SIM ou NÃO para cada ponto, seguido de evidências do log.

---LOG---
Mar 15 03:14:22 srv01 sshd[4821]: Failed password for root from 185.220.101.45
Mar 15 03:14:23 srv01 sshd[4821]: Failed password for root from 185.220.101.45
---FIM---""")
