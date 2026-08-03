# exemplos/aula02/temperatura.py
# Dia 2 — Efeito da temperatura na consistência das respostas
# Rode a partir da raiz:  uv run python exemplos/aula02/temperatura.py
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat

load_dotenv()

# ✅ Triagem de comandos — temperatura baixa para classificação consistente
agente_analise = Agent(
    model=OpenAIChat(id="gpt-5.4", temperature=0.1),
    description="""Analista de SOC. Classifique a linha de comando como
    BENIGNO | SUSPEITO | MALICIOSO e explique em uma frase o motivo.""",
)

comando = (
    "powershell -nop -w hidden -enc "
    "SQBFAFgAKABOAGUAdwAtAE8AYgBqAGUAYwB0ACAATgBlAHQ..."
)

# Rodamos o MESMO prompt 3 vezes para ver o efeito da temperatura baixa:
# a classificação se mantém estável a cada execução.
for i in range(3):
    print(f"\n--- Execução {i + 1} ---")
    agente_analise.print_response(
        f"Classifique esta linha de comando capturada no endpoint:\n{comando}"
    )

# ✅ Tabletop exercises — temperatura alta para gerar cenários variados
agente_tabletop = Agent(
    model=OpenAIChat(id="gpt-5.4", temperature=0.9),
    description="Especialista em exercícios de segurança.",
)

agente_tabletop.print_response(
    "Crie 3 cenários de ataque realistas e diferentes para um tabletop exercise de ransomware."
)
