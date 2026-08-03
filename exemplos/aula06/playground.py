# exemplos/aula06/playground.py
# Dia 6 — Um único agente servido pelo AgentOS (interface online em os.agno.com)
# Rode a partir da raiz:  uv run python exemplos/aula06/playground.py
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.os import AgentOS

load_dotenv()

agente = Agent(
    name="Blue Team Assistant",
    id="blue-team-assistant",
    model=OpenAIChat(id="gpt-5.4-mini"),
    markdown=True,
)

agent_os = AgentOS(agents=[agente])
app = agent_os.get_app()

if __name__ == "__main__":
    agent_os.serve("playground:app", reload=True)
