# exemplos/aula04/tools_prontas.py
# Dia 4 — Tools prontas do Agno: PythonTools, FileTools, ShellTools
# Descomente o bloco que quiser testar.
# Rode a partir da raiz:  uv run python exemplos/aula04/tools_prontas.py
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.python import PythonTools

load_dotenv()

# ── PythonTools — o agente escreve e executa Python ────────────────
agente_python = Agent(
    model=OpenAIChat(id="gpt-5.4-mini"),
    tools=[PythonTools()],
    description="Analista forense que pode executar scripts Python.",
    markdown=True,
)

agente_python.print_response(
    "Escreva e execute um script que verifique quais desses IPs "
    "pertencem a ranges de Tor exit nodes conhecidos: "
    "185.220.101.45, 192.168.1.10, 8.8.8.8, 51.15.43.205"
)

# ── FileTools — lê e escreve arquivos (base em logs/) ──────────────
# from agno.tools.file import FileTools
# agente_arquivos = Agent(
#     model=OpenAIChat(id="gpt-5.4-mini"),
#     tools=[FileTools(base_dir="logs/")],
#     description="Analista de logs com acesso ao sistema de arquivos.",
#     markdown=True,
# )
# agente_arquivos.print_response(
#     "Leia o auth.log e identifique tentativas de brute force nas últimas 24h."
# )

# ── ShellTools — executa comandos do sistema (use com cuidado) ─────
# from agno.tools.shell import ShellTools
# agente_shell = Agent(
#     model=OpenAIChat(id="gpt-5.4"),
#     tools=[ShellTools()],
#     description="Agente de resposta a incidentes com acesso ao shell.",
#     markdown=True,
# )
# agente_shell.print_response(
#     "Liste as conexões de rede ativas e identifique "
#     "processos com conexões para portas incomuns."
# )
