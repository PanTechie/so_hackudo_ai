# exemplos/aula03/arquivo_pdf.py
# Dia 3 — Arquivo PDF como input (texto extraído com PyMuPDF)
# Requer:  uv add pymupdf
# Forneça um PDF em pentest_report.pdf (ou ajuste o caminho na última linha).
# Rode a partir da raiz:  uv run python exemplos/aula03/arquivo_pdf.py
import fitz  # pymupdf
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat

load_dotenv()

agente = Agent(
    model=OpenAIChat(id="gpt-5.4"),
    description="Analista de vulnerabilidades.",
    instructions=[
        "Extraia: vulnerabilidades críticas (CVEs), sistemas afetados, remediações com prioridade",
        "Retorne JSON com chaves: vulnerabilidades, sistemas_afetados, remediacoes",
    ],
    markdown=False,
)


def analisar_relatorio_pdf(caminho: str) -> None:
    doc = fitz.open(caminho)
    texto = "".join(pagina.get_text() for pagina in doc)

    agente.print_response(
        f"Analise este relatório de segurança:\n\n"
        f"---RELATÓRIO---\n{texto[:8000]}\n---FIM---",
        stream=True,
    )


analisar_relatorio_pdf("pentest_report.pdf")
