# exemplos/aula11/agente_mcp.py
# Aula 11 — Conectar um servidor MCP no Agno via MCPTools
# Requer:  uv add mcp
# A conexão é assíncrona: use MCPTools como async context manager.
# Rode a partir da raiz:  uv run python exemplos/aula11/agente_mcp.py
import asyncio

from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.mcp import MCPTools

load_dotenv()


async def main():
    # sobe o servidor local (stdio) e expõe suas tools ao agente
    async with MCPTools(
        command="uv run python exemplos/aula11/soc_mcp_server.py"
    ) as soc_tools:
        agente = Agent(
            model=OpenAIChat(id="gpt-5.4-mini"),
            tools=[soc_tools],
            markdown=True,
        )
        await agente.aprint_response(
            "Verifique o IP 185.220.101.45 e a porta 4444 no localhost. "
            "Tem algo suspeito?"
        )


if __name__ == "__main__":
    asyncio.run(main())
