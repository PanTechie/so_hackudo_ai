# exemplos/aula03/arquivo_imagem.py
# Dia 3 — Imagem como input (Vision) via agno.media.Image
# Forneça uma imagem em alerta_edr.png (screenshot de EDR/SIEM/phishing).
# Rode a partir da raiz:  uv run python exemplos/aula03/arquivo_imagem.py
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.media import Image

load_dotenv()

agente = Agent(
    model=OpenAIChat(id="gpt-5.4"),  # Modelo com suporte a visão
    description="Analista de segurança com visão computacional.",
    instructions=[
        "Descreva o que está visível na imagem",
        "Identifique alertas, IOCs ou anomalias visíveis",
        "Sugira ações com base no que vê",
    ],
    markdown=True,
)

# Screenshot de alerta do EDR, dashboard do SIEM, e-mail de phishing, etc.
agente.print_response(
    "Analise esta imagem de segurança e identifique o que está acontecendo.",
    images=[Image(filepath="alerta_edr.png")],
    stream=True,
)
