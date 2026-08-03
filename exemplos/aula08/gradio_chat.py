# exemplos/aula08/gradio_chat.py
# Dia 6 — Chat simples com Gradio (sem Node.js)
# Requer:  uv add gradio
# Rode a partir da raiz:  uv run python exemplos/aula08/gradio_chat.py
import gradio as gr
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.db.sqlite import SqliteDb

load_dotenv()

agente = Agent(
    name="Blue Team Assistant",
    model=OpenAIChat(id="gpt-5.4-mini"),
    description="Analista de segurança blue team.",
    instructions=[
        "Classifique sempre a severidade: CRÍTICO | ALTO | MÉDIO | BAIXO",
        "Seja técnico e objetivo",
    ],
    db=SqliteDb(session_table="gradio_chat", db_file="tmp/gradio.db"),
    add_history_to_context=True,
    num_history_runs=10,
    markdown=True,
)


def responder(mensagem: str, historico: list) -> str:
    """Função chamada a cada mensagem do usuário."""
    resposta = agente.run(mensagem, stream=False)
    return resposta.content


interface = gr.ChatInterface(
    fn=responder,
    title="🛡️ Blue Team AI Assistant",
    description="Analista de segurança especializado em blue team e resposta a incidentes.",
    examples=[
        "Quais são os 5 IoCs mais comuns em ataques de phishing?",
        "Como identificar movimentação lateral em logs do Windows?",
        "Qual a diferença entre um IDS e um IPS?",
    ],
    theme=gr.themes.Soft(),
)

if __name__ == "__main__":
    interface.launch(
        server_name="0.0.0.0",  # acessível na rede local
        server_port=7860,
        share=False,            # True para gerar link público temporário
    )
