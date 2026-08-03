# exemplos/aula08/gradio_streaming.py
# Dia 6 — Gradio com streaming token a token (gerador com yield)
# Requer:  uv add gradio
# Rode a partir da raiz:  uv run python exemplos/aula08/gradio_streaming.py
import gradio as gr
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat

load_dotenv()

agente = Agent(
    model=OpenAIChat(id="gpt-5.4"),
    description="Analista forense especializado.",
    markdown=True,
)


def responder_stream(mensagem: str, historico: list):
    """Gerador que faz streaming da resposta token a token."""
    resposta_parcial = ""
    for chunk in agente.run(mensagem, stream=True):
        if chunk.content:
            resposta_parcial += chunk.content
            yield resposta_parcial  # Gradio atualiza a UI a cada yield


interface = gr.ChatInterface(
    fn=responder_stream,
    title="🛡️ Analista Forense",
    description="Análise forense com streaming em tempo real.",
)

if __name__ == "__main__":
    interface.launch(server_port=7860)
