# exemplos/aula13/api_streaming.py
# Aula 13 — Streaming de respostas via Server-Sent Events (SSE)
# Requer:  uv add "fastapi[standard]"
# Rode a partir da raiz:  uv run fastapi dev exemplos/aula13/api_streaming.py
import json

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat

load_dotenv()

app = FastAPI(title="Blue Team AI API — Streaming", version="1.0.0")

agente = Agent(
    model=OpenAIChat(id="gpt-4o-mini"),
    description="Analista de segurança blue team.",
    markdown=True,
)


class AnaliseRequest(BaseModel):
    alerta: str


@app.post("/analisar/stream")
async def analisar_stream(request: AnaliseRequest):
    """Analisa um alerta com streaming — resposta em tempo real via SSE."""

    async def gerador():
        try:
            for chunk in agente.run(request.alerta, stream=True):
                if chunk.content:
                    payload = json.dumps({"chunk": chunk.content})
                    yield f"data: {payload}\n\n"
            yield f"data: {json.dumps({'done': True})}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'erro': str(e)})}\n\n"

    return StreamingResponse(
        gerador(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
