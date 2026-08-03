# exemplos/aula08/gradio_multi_agente.py
# Dia 6 — Interface Gradio com abas para múltiplos agentes
# Requer:  uv add gradio
# Rode a partir da raiz:  uv run python exemplos/aula08/gradio_multi_agente.py
import gradio as gr
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.db.sqlite import SqliteDb
from agno.tools.websearch import WebSearchTools

load_dotenv()

db = SqliteDb(session_table="gradio_multi", db_file="tmp/gradio.db")

agente_ti = Agent(
    name="Threat Intel",
    model=OpenAIChat(id="gpt-5.4-mini"),
    tools=[WebSearchTools()],
    description="Analista de Threat Intelligence com acesso à internet.",
    db=db,
    add_history_to_context=True,
    num_history_runs=5,
)

agente_alertas = Agent(
    name="Triagem",
    model=OpenAIChat(id="gpt-5.4-mini"),
    description="Triagem rápida de alertas de segurança.",
    instructions=["Classifique: CRÍTICO | ALTO | MÉDIO | BAIXO", "Indique se é falso positivo"],
    db=db,
    add_history_to_context=True,
    num_history_runs=5,
)


def chat_ti(mensagem, historico):
    return agente_ti.run(mensagem, stream=False).content


def chat_alertas(mensagem, historico):
    return agente_alertas.run(mensagem, stream=False).content


with gr.Blocks(title="🛡️ SOC AI Platform", theme=gr.themes.Soft()) as app:
    gr.Markdown("# 🛡️ SOC AI Platform")

    with gr.Tab("🔍 Threat Intelligence"):
        gr.ChatInterface(fn=chat_ti, examples=["Pesquise o grupo Lazarus APT"])

    with gr.Tab("🚨 Triagem de Alertas"):
        gr.ChatInterface(
            fn=chat_alertas,
            examples=["SSH brute force de 185.220.101.45 — 47 tentativas em 60s"],
        )

if __name__ == "__main__":
    app.launch(server_port=7860)
