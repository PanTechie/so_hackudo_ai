# exemplos/aula09/roteamento.py
# Aula 09 — Fallback e roteamento por tipo de tarefa (otimizando custo)
# Rode a partir da raiz:  uv run python exemplos/aula09/roteamento.py
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openrouter import OpenRouter

load_dotenv()

# ── Fallback: tenta modelos em ordem até um responder ──────────────
MODELOS_FALLBACK = [
    "openai/gpt-5.4",
    "anthropic/claude-sonnet-4-5",
    "google/gemini-2.0-flash",
]


def responder_com_fallback(tarefa: str) -> str:
    for model_id in MODELOS_FALLBACK:
        try:
            agente = Agent(model=OpenRouter(id=model_id), markdown=False)
            resposta = agente.run(tarefa, stream=False)
            print(f"✅ Respondido por: {model_id}")
            return resposta.content
        except Exception as e:
            print(f"⚠️  {model_id} falhou: {e}. Tentando próximo…")
    return "Todos os modelos falharam."


# ── Roteamento: modelo certo para cada tipo de tarefa ──────────────
MODELOS_POR_TAREFA = {
    "triagem": "openai/gpt-5.4-mini",              # barato e rápido
    "analise": "anthropic/claude-sonnet-4-5",       # melhor custo-benefício
    "relatorio": "google/gemini-2.5-pro",           # qualidade de escrita
    "codigo": "mistralai/codestral-latest",         # especializado
    "opensource": "meta-llama/llama-3.3-70b-instruct",
}


def agente_para(tipo: str) -> Agent:
    model_id = MODELOS_POR_TAREFA.get(tipo, "openai/gpt-5.4-mini")
    return Agent(model=OpenRouter(id=model_id), markdown=True)


if __name__ == "__main__":
    print(responder_com_fallback(
        "Classifique: SSH brute force de IP estrangeiro às 3h. Severidade?"
    ))
    agente_para("triagem").print_response(
        "Classifique: port scan de 10.0.0.50 para 10.0.0.0/24"
    )
