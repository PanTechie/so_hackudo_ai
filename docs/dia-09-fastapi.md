# 🛡️ Agentes de IA para Blue Teams — Dia 9: FastAPI

> **Duração estimada:** ~1 hora  
> **Pré-requisito:** Dias 1 a 6 concluídos  
> **Objetivo:** Construir uma API REST completa com FastAPI para servir agentes de IA, com streaming, rotas organizadas e documentação automática

---

## 📋 O que vamos fazer hoje

1. O que é FastAPI e por que usar
2. Conceitos fundamentais: rotas, request/response, async
3. Primeiro endpoint com FastAPI
4. Servindo um agente via API
5. Streaming de respostas
6. Múltiplos agentes com rotas organizadas
7. Sistema completo: API de triagem de alertas

---

## 1. O que é FastAPI?

FastAPI é um framework Python moderno para construir APIs REST de forma rápida, com:

- **Performance:** Um dos frameworks Python mais rápidos, baseado em Starlette e Pydantic
- **Documentação automática:** Gera Swagger UI (`/docs`) e ReDoc (`/redoc`) automaticamente
- **Validação automática:** Usa type hints para validar dados de entrada e saída
- **Async nativo:** Suporte completo a programação assíncrona
- **Padrão da indústria:** Muito usado em produção para servir modelos de IA

### Por que FastAPI para agentes?

Quando você quer que outras ferramentas (SIEM, SOAR, dashboards, apps) **consumam** seus agentes via API, você precisa de um servidor HTTP. O FastAPI é o caminho mais simples e robusto para isso.

```
SIEM ──────────────────→ ┌─────────────────────────┐
Analista via curl ──────→ │  FastAPI (sua API)       │──→ Agente IA ──→ OpenAI/Claude
App interno ────────────→ │  localhost:8000          │
Dashboard ──────────────→ └─────────────────────────┘
```

---

## 2. Conceitos Fundamentais do FastAPI

### Instalação

```bash
uv add "fastapi[standard]"
# O [standard] inclui o uvicorn (servidor ASGI) automaticamente
```

### Rota (Endpoint)

Uma rota é um par de **método HTTP + caminho URL** que executa uma função:

```python
from fastapi import FastAPI

app = FastAPI()

# GET /           → função raiz()
# POST /alertas   → função analisar_alerta()
# GET /agentes    → função listar_agentes()
```

### Métodos HTTP e quando usar

| Método | Uso | Exemplo |
|--------|-----|---------|
| `GET` | Buscar dados | `GET /alertas` — listar alertas |
| `POST` | Enviar dados / criar | `POST /alertas` — analisar um alerta |
| `PUT` | Atualizar | `PUT /alertas/123` — atualizar alerta |
| `DELETE` | Deletar | `DELETE /sessao/456` — apagar sessão |

### Request e Response

```python
from pydantic import BaseModel

# O que o cliente ENVIA (request body)
class AlertaInput(BaseModel):
    conteudo: str
    severidade_detectada: str = "DESCONHECIDA"  # valor padrão

# O que a API RETORNA (response)
class AlertaOutput(BaseModel):
    analise: str
    severidade: str
    acoes: list[str]
```

### Sync vs Async

```python
# Síncrono — bloqueia enquanto espera
def rota_sync():
    resultado = chamar_api_lenta()  # bloqueia por 2 segundos
    return resultado

# Assíncrono — libera o thread enquanto espera
async def rota_async():
    resultado = await chamar_api_lenta()  # não bloqueia
    return resultado
```

> 💡 **Para agentes de IA, use `async`** — as chamadas ao modelo podem demorar vários segundos e não devem bloquear o servidor para outras requisições.

---

## 3. Primeiro Endpoint com FastAPI

```python
# api_basica.py
from fastapi import FastAPI
from pydantic import BaseModel

# Criando a aplicação
app = FastAPI(
    title="Blue Team AI API",
    description="API para agentes de segurança do SOC",
    version="1.0.0",
)

# ── Health check ──────────────────────────────────────────────────
@app.get("/")
async def raiz():
    """Verifica se a API está no ar."""
    return {"status": "online", "servico": "Blue Team AI API"}

@app.get("/health")
async def health_check():
    """Health check para load balancers e monitoramento."""
    return {"status": "healthy"}

# ── Endpoint simples com parâmetro na URL ────────────────────────
@app.get("/alertas/{alerta_id}")
async def buscar_alerta(alerta_id: int):
    """Busca um alerta por ID."""
    # Simulação — em produção viria do banco de dados
    return {"id": alerta_id, "status": "em_investigacao"}

# ── Endpoint com corpo de requisição (body) ──────────────────────
class EchoInput(BaseModel):
    mensagem: str

@app.post("/echo")
async def echo(dados: EchoInput):
    """Retorna a mensagem enviada — para testar a API."""
    return {"recebido": dados.mensagem, "tamanho": len(dados.mensagem)}
```

**Rodando:**
```bash
uv run fastapi dev api_basica.py
# ou
uv run uvicorn api_basica:app --reload --port 8000
```

**Testando:**
```bash
# Health check
curl http://localhost:8000/health

# Echo
curl -X POST http://localhost:8000/echo \
  -H "Content-Type: application/json" \
  -d '{"mensagem": "Olá, API!"}'
```

**Documentação automática:**
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

> 💡 O FastAPI gera a documentação completa automaticamente baseada nos type hints e docstrings. Você não precisa escrever nenhuma documentação separada.

---

## 4. Agente via API — Resposta Completa

```python
# api_agente.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat

load_dotenv()

app = FastAPI(title="Blue Team AI API", version="1.0.0")

# ── Modelos de dados ──────────────────────────────────────────────
class AnaliseRequest(BaseModel):
    alerta: str
    contexto: str = ""          # Informação adicional opcional

class AnaliseResponse(BaseModel):
    analise: str
    modelo_usado: str

# ── Criando o agente (uma vez, na inicialização) ──────────────────
# IMPORTANTE: Crie o agente fora das funções de rota
# para não recriar a cada requisição
agente_soc = Agent(
    name="SOC Analyst",
    model=OpenAIChat(id="gpt-4o-mini"),
    description="Analista de segurança blue team.",
    instructions=[
        "Classifique a severidade: CRÍTICO | ALTO | MÉDIO | BAIXO",
        "Indique as 3 ações imediatas mais importantes",
        "Seja conciso e técnico",
    ],
    markdown=False,  # Sem markdown para APIs (JSON é mais limpo)
)

# ── Endpoints ─────────────────────────────────────────────────────
@app.get("/")
async def raiz():
    return {"status": "online", "agentes": ["soc-analyst"]}

@app.post("/analisar", response_model=AnaliseResponse)
async def analisar_alerta(request: AnaliseRequest):
    """
    Analisa um alerta de segurança e retorna classificação e ações recomendadas.
    
    - **alerta**: Conteúdo do alerta (log, descrição do evento, etc.)
    - **contexto**: Informações adicionais sobre o ambiente (opcional)
    """
    if not request.alerta.strip():
        raise HTTPException(
            status_code=400,
            detail="O campo 'alerta' não pode estar vazio"
        )
    
    prompt = request.alerta
    if request.contexto:
        prompt = f"Contexto: {request.contexto}\n\nAlerta: {request.alerta}"
    
    try:
        resposta = agente_soc.run(prompt, stream=False)
        return AnaliseResponse(
            analise=resposta.content,
            modelo_usado="gpt-4o-mini",
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao processar com o agente: {str(e)}"
        )
```

**Testando:**
```bash
curl -X POST http://localhost:8000/analisar \
  -H "Content-Type: application/json" \
  -d '{
    "alerta": "Failed password for root from 185.220.101.45 port 4892 ssh2 - 47 attempts in 60s",
    "contexto": "Servidor de produção, horário 3h da manhã"
  }'
```

---

## 5. Streaming de Respostas

Para respostas longas, o streaming melhora a experiência — o cliente recebe o texto em tempo real, não precisa esperar a resposta completa.

```python
# api_streaming.py
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat
import json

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
    """
    Analisa um alerta com streaming — resposta em tempo real via Server-Sent Events.
    """
    
    async def gerador():
        """Gera chunks de resposta em formato SSE (Server-Sent Events)."""
        try:
            # Itera sobre os chunks do agente
            for chunk in agente.run(request.alerta, stream=True):
                if chunk.content:
                    # Formato SSE: "data: {payload}\n\n"
                    payload = json.dumps({"chunk": chunk.content})
                    yield f"data: {payload}\n\n"
            
            # Sinaliza fim do stream
            yield f"data: {json.dumps({'done': True})}\n\n"
        
        except Exception as e:
            yield f"data: {json.dumps({'erro': str(e)})}\n\n"
    
    return StreamingResponse(
        gerador(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",  # Desativa buffer do nginx
        },
    )
```

**Consumindo o stream com Python:**
```python
# cliente_stream.py
import httpx

with httpx.Client() as client:
    with client.stream(
        "POST",
        "http://localhost:8000/analisar/stream",
        json={"alerta": "SSH brute force detectado — 200 tentativas em 30 segundos"},
        timeout=60,
    ) as response:
        for linha in response.iter_lines():
            if linha.startswith("data: "):
                dados = json.loads(linha[6:])  # Remove "data: "
                if "chunk" in dados:
                    print(dados["chunk"], end="", flush=True)
                elif dados.get("done"):
                    print("\n[Fim]")
```

**Consumindo o stream com curl:**
```bash
curl -X POST http://localhost:8000/analisar/stream \
  -H "Content-Type: application/json" \
  -d '{"alerta": "SSH brute force detectado"}'
```

---

## 6. API Completa com Múltiplos Agentes

```python
# api_completa.py
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.db.sqlite import SqliteDb
from agno.tools.websearch import WebSearchTools
import json

load_dotenv()

# ── Configuração dos agentes ─────────────────────────────────────
# Usar lifespan para criar recursos na inicialização
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Inicializa e fecha recursos da aplicação."""
    # Startup — cria os agentes uma única vez
    app.state.agentes = {
        "triagem": Agent(
            name="Triagem",
            model=OpenAIChat(id="gpt-4o-mini"),
            description="Triagem rápida de alertas de segurança.",
            instructions=[
                "Responda em formato JSON com: severidade, tipo, falso_positivo, acoes",
                "Seja conciso — máximo 3 ações",
            ],
            markdown=False,
        ),
        "investigacao": Agent(
            name="Investigação",
            model=OpenAIChat(id="gpt-4o"),
            description="Investigação aprofundada de incidentes de segurança.",
            instructions=[
                "Analise em profundidade, considerando múltiplas hipóteses",
                "Correlacione com TTPs e grupos de ameaça conhecidos",
                "Produza um relatório técnico completo",
            ],
            tools=[WebSearchTools()],
            db=SqliteDb(
                session_table="investigacao",
                db_file="tmp/api.db"
            ),
            markdown=True,
        ),
        "relatorio": Agent(
            name="Relatório",
            model=OpenAIChat(id="gpt-4o-mini"),
            description="Gerador de relatórios de incidente.",
            instructions=[
                "Gere relatórios claros e bem estruturados",
                "Adapte para o público: executivo ou técnico",
            ],
            markdown=True,
        ),
    }
    
    yield  # API está rodando
    
    # Shutdown — limpeza (se necessário)
    pass


# ── Aplicação FastAPI ─────────────────────────────────────────────
app = FastAPI(
    title="🛡️ Blue Team AI API",
    description="""
API de agentes de IA para equipes de segurança.

## Agentes disponíveis
- **Triagem:** Classificação rápida de alertas
- **Investigação:** Análise aprofundada com contexto histórico
- **Relatório:** Geração de relatórios formatados
    """,
    version="1.0.0",
    lifespan=lifespan,
)


# ── Modelos de dados ──────────────────────────────────────────────
class AlertaRequest(BaseModel):
    conteudo: str
    session_id: str | None = None    # Para manter histórico

class InvestigacaoRequest(BaseModel):
    incidente: str
    session_id: str = "default"
    stream: bool = False

class RelatorioRequest(BaseModel):
    incidente: str
    publico: str = "tecnico"         # "tecnico" ou "executivo"


# ── Rotas ─────────────────────────────────────────────────────────

@app.get("/", tags=["Info"])
async def raiz():
    """Informações da API."""
    return {
        "api": "Blue Team AI API",
        "versao": "1.0.0",
        "agentes": list(app.state.agentes.keys()),
        "docs": "/docs",
    }

@app.get("/health", tags=["Info"])
async def health():
    """Health check para monitoramento."""
    return {"status": "healthy", "agentes_ativos": len(app.state.agentes)}


# ── Triagem ───────────────────────────────────────────────────────
@app.post("/alertas/triar", tags=["Triagem"])
async def triar_alerta(request: AlertaRequest):
    """
    Triagem rápida de um alerta de segurança.
    Retorna: severidade, tipo, se é falso positivo e ações imediatas.
    """
    agente = app.state.agentes["triagem"]
    
    try:
        resposta = agente.run(
            f"Triagem do alerta:\n{request.conteudo}",
            stream=False,
        )
        return {
            "alerta": request.conteudo[:100] + "..." if len(request.conteudo) > 100 else request.conteudo,
            "analise": resposta.content,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── Investigação com Streaming ────────────────────────────────────
@app.post("/incidentes/investigar", tags=["Investigação"])
async def investigar_incidente(request: InvestigacaoRequest):
    """
    Investigação aprofundada de um incidente.
    Suporta streaming (stream=true) para resposta em tempo real.
    Mantém histórico por session_id.
    """
    agente = app.state.agentes["investigacao"]
    
    if request.stream:
        # Retorna streaming SSE
        async def gerador():
            for chunk in agente.run(
                request.incidente,
                stream=True,
                session_id=request.session_id,
            ):
                if chunk.content:
                    yield f"data: {json.dumps({'chunk': chunk.content})}\n\n"
            yield f"data: {json.dumps({'done': True})}\n\n"
        
        return StreamingResponse(
            gerador(),
            media_type="text/event-stream",
        )
    else:
        # Retorna resposta completa
        try:
            resposta = agente.run(
                request.incidente,
                stream=False,
                session_id=request.session_id,
            )
            return {"investigacao": resposta.content, "session_id": request.session_id}
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))


# ── Relatório ─────────────────────────────────────────────────────
@app.post("/relatorios/gerar", tags=["Relatórios"])
async def gerar_relatorio(request: RelatorioRequest):
    """
    Gera um relatório de incidente formatado.
    
    - **publico**: 'tecnico' (para analistas) ou 'executivo' (para C-level)
    """
    agente = app.state.agentes["relatorio"]
    
    prompt = (
        f"Gere um relatório de incidente para público {request.publico}.\n\n"
        f"Incidente:\n{request.incidente}"
    )
    
    try:
        resposta = agente.run(prompt, stream=False)
        return {
            "relatorio": resposta.content,
            "publico": request.publico,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

**Rodando a API completa:**
```bash
uv run fastapi dev api_completa.py --port 8000
```

---

## 7. Testando a API Completa

### Com curl

```bash
# Health check
curl http://localhost:8000/health

# Triagem de alerta
curl -X POST http://localhost:8000/alertas/triar \
  -H "Content-Type: application/json" \
  -d '{
    "conteudo": "Failed password for root from 185.220.101.45 port 4892 ssh2 — 47 attempts in 60s"
  }'

# Investigação (resposta completa)
curl -X POST http://localhost:8000/incidentes/investigar \
  -H "Content-Type: application/json" \
  -d '{
    "incidente": "IP 185.220.101.45 fez login SSH como root. Detectamos wget de script malicioso e backdoor.",
    "session_id": "incidente-2025-0847",
    "stream": false
  }'

# Investigação com streaming
curl -X POST http://localhost:8000/incidentes/investigar \
  -H "Content-Type: application/json" \
  -d '{
    "incidente": "Analise a cadeia de ataque completa do incidente 2025-0847",
    "session_id": "incidente-2025-0847",
    "stream": true
  }'

# Relatório executivo
curl -X POST http://localhost:8000/relatorios/gerar \
  -H "Content-Type: application/json" \
  -d '{
    "incidente": "Intruso obteve acesso root via SSH e instalou backdoor no servidor web.",
    "publico": "executivo"
  }'
```

### Com Python (cliente)

```python
# cliente_api.py
import httpx

BASE_URL = "http://localhost:8000"

def triar_alerta(alerta: str) -> dict:
    with httpx.Client() as client:
        response = client.post(
            f"{BASE_URL}/alertas/triar",
            json={"conteudo": alerta},
        )
        response.raise_for_status()
        return response.json()

def investigar_com_streaming(incidente: str, session_id: str):
    with httpx.Client() as client:
        with client.stream(
            "POST",
            f"{BASE_URL}/incidentes/investigar",
            json={"incidente": incidente, "session_id": session_id, "stream": True},
            timeout=120,
        ) as response:
            for linha in response.iter_lines():
                if linha.startswith("data: "):
                    dados = json.loads(linha[6:])
                    if "chunk" in dados:
                        print(dados["chunk"], end="", flush=True)

# Uso
resultado = triar_alerta("Mimikatz detectado em WORKSTATION-42")
print(resultado)
```

---

## 8. Documentação Automática

Com a API rodando, acesse:

- **http://localhost:8000/docs** — Swagger UI interativo (pode testar direto no browser)
- **http://localhost:8000/redoc** — ReDoc (mais limpo, bom para compartilhar)
- **http://localhost:8000/openapi.json** — Schema OpenAPI (para integrar com outras ferramentas)

O FastAPI gera tudo automaticamente baseado nos seus:
- Type hints (`str`, `int`, `BaseModel`)
- Docstrings das funções
- Parâmetros com valores padrão

---

## 9. Estrutura Final do Projeto Completo

```
agente-seguranca/
├── .env
├── .env.example
├── .gitignore
├── .python-version
├── .venv/
├── pyproject.toml
├── README.md
│
├── knowledge/                    ← documentos para a knowledge base
│   ├── playbook-ransomware.md
│   ├── playbook-phishing.md
│   └── politica-ir.md
│
├── tmp/                          ← arquivos gerados (não versionar)
│   ├── agents.db
│   ├── api.db
│   └── lancedb/
│
├── tools/                        ← tools personalizadas
│   ├── __init__.py
│   ├── virustotal.py
│   ├── abuseipdb.py
│   └── malwarebazaar.py
│
├── dia02/ … dia04/               ← exercícios anteriores
│
├── dia05/
│   ├── agente_threat_intel.py
│   └── chat_persistente.py
│
├── dia06/
│   ├── reasoning_agent.py
│   ├── team_soc.py
│   ├── agente_com_knowledge.py
│   ├── workflow_triagem.py
│   └── agentos.py               ← backend do AgentUI
│
└── dia07/
    ├── api_basica.py
    ├── api_agente.py
    ├── api_streaming.py
    ├── api_completa.py           ← API final
    └── cliente_api.py
```

---

## ✅ Checklist do Dia 9

- [ ] Entendeu os conceitos de FastAPI: rotas, request, response, async
- [ ] Primeiro endpoint funcionando (`/health`, `/echo`)
- [ ] Agente servido via API — testou com curl
- [ ] Streaming funcionando — vê a resposta chegando em tempo real
- [ ] API completa com múltiplos agentes e rotas organizadas
- [ ] Documentação automática acessível em `/docs`
- [ ] Testou a API com Python (`httpx`)

---

## 🚀 O que vem depois?

Você concluiu o curso base. Para produção real, os próximos passos são:

| Tópico | Por que importa |
|--------|----------------|
| **Autenticação (API Keys / OAuth)** | Proteger seus endpoints — hoje estão abertos |
| **Rate limiting** | Evitar abuso e controlar custos com a IA |
| **Docker** | Empacotar e rodar em qualquer servidor |
| **Variáveis de ambiente em produção** | Gerenciar secrets sem `.env` locais |
| **Logging estruturado** | Monitorar o que o agente faz em produção |
| **RAG com vector database** | Dar ao agente acesso à documentação interna |
| **Avaliação de agentes** | Medir qualidade das respostas ao longo do tempo |

---

## 📚 Referências

- [FastAPI — Documentação oficial](https://fastapi.tiangolo.com/)
- [FastAPI — Tutorial completo](https://fastapi.tiangolo.com/tutorial/)
- [Pydantic — Validação de dados](https://docs.pydantic.dev/)
- [Uvicorn — Servidor ASGI](https://www.uvicorn.org/)
- [Agno — Integração com FastAPI](https://docs.agno.com/agent-os/introduction)
- [Server-Sent Events — MDN](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events)

---

> **Próxima aula (Dia 10)!** Você agora tem a base completa para construir, servir e escalar agentes de IA aplicados à segurança. O repositório contém todos os exemplos — use como ponto de partida e adapte para a realidade do seu time.
