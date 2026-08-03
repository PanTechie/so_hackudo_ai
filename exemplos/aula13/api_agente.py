# exemplos/aula13/api_agente.py
# Aula 13 — Agente servido via FastAPI (resposta completa)
# Requer:  uv add "fastapi[standard]"
# Rode a partir da raiz:  uv run fastapi dev exemplos/aula13/api_agente.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat

load_dotenv()

app = FastAPI(title="Blue Team AI API", version="1.0.0")


class AnaliseRequest(BaseModel):
    alerta: str
    contexto: str = ""


class AnaliseResponse(BaseModel):
    analise: str
    modelo_usado: str


# IMPORTANTE: crie o agente uma vez, fora das rotas (não a cada requisição)
agente_soc = Agent(
    name="SOC Analyst",
    model=OpenAIChat(id="gpt-4o-mini"),
    description="Analista de segurança blue team.",
    instructions=[
        "Classifique a severidade: CRÍTICO | ALTO | MÉDIO | BAIXO",
        "Indique as 3 ações imediatas mais importantes",
        "Seja conciso e técnico",
    ],
    markdown=False,  # JSON é mais limpo para APIs
)


@app.get("/")
async def raiz():
    return {"status": "online", "agentes": ["soc-analyst"]}


@app.post("/analisar", response_model=AnaliseResponse)
async def analisar_alerta(request: AnaliseRequest):
    """Analisa um alerta e retorna classificação + ações recomendadas."""
    if not request.alerta.strip():
        raise HTTPException(status_code=400, detail="O campo 'alerta' não pode estar vazio")

    prompt = request.alerta
    if request.contexto:
        prompt = f"Contexto: {request.contexto}\n\nAlerta: {request.alerta}"

    try:
        resposta = agente_soc.run(prompt, stream=False)
        return AnaliseResponse(analise=resposta.content, modelo_usado="gpt-4o-mini")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao processar: {e}")
