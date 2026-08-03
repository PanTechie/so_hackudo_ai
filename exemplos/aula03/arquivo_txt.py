# exemplos/aula03/arquivo_txt.py
# Dia 3 — Arquivo de texto (.txt) como input do modelo
# Usa o log de exemplo em logs/auth.log
# Rode a partir da raiz:  uv run python exemplos/aula03/arquivo_txt.py
from pathlib import Path
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat

load_dotenv()

agente = Agent(
    model=OpenAIChat(id="gpt-5.4"),
    description="Analista de logs de segurança.",
    instructions=[
        "Identifique: brute force, logins suspeitos, comandos maliciosos",
        "Para cada achado, indique a linha do log e a severidade",
    ],
    markdown=True,
)


def analisar_log_arquivo(caminho: str) -> None:
    conteudo = Path(caminho).read_text(encoding="utf-8")

    MAX_CHARS = 10_000
    if len(conteudo) > MAX_CHARS:
        print(f"⚠️  Arquivo grande. Usando primeiros {MAX_CHARS} chars.")
        conteudo = conteudo[:MAX_CHARS]

    agente.print_response(
        f"Analise o arquivo de log abaixo:\n\n"
        f"---LOG---\n{conteudo}\n---FIM---",
        stream=True,
    )


analisar_log_arquivo("logs/auth.log")
