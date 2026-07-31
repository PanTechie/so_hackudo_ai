# 🛡️ Agentes de IA para Blue Teams — Dia 11: Projeto Final — PanHacker AI

> **Duração estimada:** ~3 a 4 horas (capstone)
> **Pré-requisito:** Dias 1 a 10 concluídos
> **Objetivo:** Construir um produto completo — multi-agente, com MCP, persistência real, frontend de produção e harness de engenharia — juntando tudo que foi ensinado no curso

---

## 📋 O que vamos fazer hoje

1. Visão geral do projeto: o que é o PanHacker AI
2. Arquitetura geral do sistema
3. Setup do ambiente (UV, Ruff, Ty, Docker Compose, Postgres)
4. Backend: FastAPI + Agno
5. Os 9 agentes especialistas (e o roteamento de modelos via OpenRouter)
6. MCP: `recon-mcp` (OSINT) + HexStrike AI (pentest) como sidecars
7. `browser-use` — navegação autenticada para os agentes
8. Team (roteamento) + Workflow (pipeline encadeado)
9. Postgres + Knowledge — memória persistente entre scans
10. Frontend: Next.js + shadcn/ui + AI Elements
11. Harness Engineering aplicado ao próprio projeto
12. Checklist e referências

---

## 1. Visão Geral do Projeto

### O que é o PanHacker AI

PanHacker AI é uma **suite de recon e avaliação de segurança multi-agente**: um chat onde cada conversa é atendida por um agente especialista (IP Intel, DNS Intel, Recon, Vuln Scan, WAF Detect, Web Attack, App Analysis, SAST/SCA, DAST), com acesso real a APIs de OSINT, ferramentas de pentest via MCP e memória de longo prazo entre scans.

Você recebeu (ou vai receber) um **artefato de referência de interface** — um protótipo React/Tailwind standalone que já implementa toda a experiência de UX esperada: sidebar com histórico, seletor de agente, composer com streaming, markdown com syntax highlight, três variações de tela inicial. Esse protótipo **não tem backend real** — todas as respostas nele são roteirizadas (`setInterval` revelando texto pré-escrito) e tudo é salvo em `localStorage`. O trabalho do dia 11 é portar essa experiência para uma arquitetura de produção real, mantendo a identidade visual (tema escuro, terracota `#d05840`, JetBrains Mono).

### Escopo e regras

> ⚠️ **Este projeto é para recon passivo e avaliação defensiva, sempre em alvos que você tem autorização explícita para testar** (seu próprio laboratório, programas de bug bounty autorizados, ambientes de CTF). Os agentes de "Ataque Web", "App Analysis", "SAST/SCA" e "DAST" geram *planos de teste e PoCs ilustrativas* — a execução de qualquer exploração ativa contra um sistema de terceiros sem permissão é ilegal na maioria das jurisdições.

As APIs de OSINT (Shodan, Censys, IPinfo, AbuseIPDB, Netlas, DNSDumpster) são todas de **consulta passiva** — você nunca envia tráfego ao alvo, apenas consulta bases de dados já coletadas por terceiros. O HexStrike e o `browser-use` é que tocam o alvo diretamente — use com a mesma disciplina de qualquer ferramenta de pentest.

---

## 2. Arquitetura Geral

```
                         ┌──────────────────────────┐
                         │  Next.js (shadcn + AI     │
                         │  Elements) — porta da UI  │
                         │  do protótipo PanHacker   │
                         └─────────────┬─────────────┘
                                        │ HTTP / SSE
                         ┌─────────────▼─────────────┐
                         │   FastAPI  (backend)       │
                         │   Team Agno (mode=route)   │
                         │   Workflow Agno (pipeline) │
                         └───┬─────────────┬──────────┘
                              │             │
              ┌───────────────┘             └────────────────┐
              ▼                                                ▼
   ┌────────────────────┐                          ┌─────────────────────┐
   │  recon-mcp          │                          │  hexstrike-mcp       │
   │  (FastMCP)           │                          │  (sidecar oficial)   │
   │  Shodan · Censys      │                          │  150+ ferramentas    │
   │  IPinfo · AbuseIPDB   │                          │  de pentest          │
   │  Netlas · DNSDumpster │                          └─────────────────────┘
   └────────────────────┘
              │
              ▼
   ┌────────────────────┐         ┌─────────────────────┐
   │  Postgres + pgvector│◄────────┤  Agno Knowledge       │
   │  sessões · histórico │         │  (resumos de scans)   │
   └────────────────────┘         └─────────────────────┘

   browser-use roda dentro do processo do backend (tool nativa do Agno,
   não precisa de MCP — controla um navegador real na mesma máquina).
```

**Serviços no Docker Compose**: `postgres`, `recon-mcp`, `hexstrike-mcp`, `backend`, `frontend`.

---

## 3. Setup do Ambiente

### Backend — UV, Ruff e Ty

```bash
mkdir panhacker-ai && cd panhacker-ai
mkdir backend && cd backend
uv init --python 3.12
uv add "fastapi[standard]" agno fastmcp mcp httpx browser-use "psycopg[binary]" pgvector python-dotenv
uv add --dev ruff ty
```

`pyproject.toml` (trecho de configuração de lint/type-check — feedback sensors do Harness Engineering, dia 10):

```toml
[tool.ruff]
line-length = 100
target-version = "py312"

[tool.ruff.lint]
select = ["E", "F", "I", "UP", "B", "SIM"]

[tool.ty]
# Ty (Astral) — type checker; roda com `uv run ty check`
```

```bash
# Rodando os sensores antes de cada commit
uv run ruff check .
uv run ruff format .
uv run ty check
```

### `.env` — todas as chaves do projeto

```env
# Modelos
OPENROUTER_API_KEY=sk-or-...

# OSINT (recon-mcp)
SHODAN_API_KEY=...
CENSYS_API_ID=...
CENSYS_API_SECRET=...
IPINFO_TOKEN=...
ABUSEIPDB_API_KEY=...
NETLAS_API_KEY=...

# HexStrike
HEXSTRIKE_MCP_URL=http://hexstrike-mcp:8888/mcp

# Banco
DATABASE_URL=postgresql+psycopg://panhacker:panhacker@localhost:5432/panhacker
```

> 💡 DNSDumpster não exige key para o uso básico (rate-limited); para uso intenso, use a API paga e adicione `DNSDUMPSTER_API_KEY`.

### Docker Compose — Postgres com pgvector

```yaml
# docker-compose.yml
services:
  postgres:
    image: pgvector/pgvector:pg16
    environment:
      POSTGRES_USER: panhacker
      POSTGRES_PASSWORD: panhacker
      POSTGRES_DB: panhacker
    ports:
      - "5432:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data

  recon-mcp:
    build: ./mcp/recon-mcp
    env_file: .env
    ports:
      - "8001:8001"

  hexstrike-mcp:
    build: ./mcp/hexstrike-mcp
    env_file: .env
    ports:
      - "8888:8888"

  backend:
    build: ./backend
    env_file: .env
    depends_on: [postgres, recon-mcp, hexstrike-mcp]
    ports:
      - "8000:8000"

  frontend:
    build: ./frontend
    environment:
      NEXT_PUBLIC_API_URL: http://localhost:8000
    depends_on: [backend]
    ports:
      - "3000:3000"

volumes:
  pgdata:
```

```bash
docker compose up -d postgres   # só o banco, pra desenvolver o backend localmente
```

---

## 4. Backend: FastAPI + Agno

### Estrutura de pastas

```
backend/
├── pyproject.toml
├── main.py                 ← FastAPI app + lifespan
├── agents/
│   ├── __init__.py
│   ├── specialists.py      ← os 9 agentes especialistas
│   ├── team.py              ← Team (roteamento)
│   └── pipeline.py          ← Workflow (pipeline encadeado)
├── tools/
│   └── browser.py            ← tool de browser-use
└── knowledge/
    └── store.py               ← Knowledge + pgvector
```

### Endpoint de chat com streaming

```python
# main.py
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from dotenv import load_dotenv
import json

from agents.team import build_panhacker_team

load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.team = build_panhacker_team()
    yield

app = FastAPI(title="PanHacker AI API", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str
    session_id: str
    agent_id: str | None = None   # força um especialista; se None, o Team decide

@app.post("/chat/stream")
async def chat_stream(request: ChatRequest):
    team = app.state.team

    async def gerador():
        for chunk in team.run(
            request.message,
            session_id=request.session_id,
            stream=True,
        ):
            if chunk.content:
                yield f"data: {json.dumps({'chunk': chunk.content})}\n\n"
        yield f"data: {json.dumps({'done': True})}\n\n"

    return StreamingResponse(gerador(), media_type="text/event-stream")
```

---

## 5. Os 9 Agentes Especialistas

Espelhando o array `AGENTS` do protótipo, cada agente vira um `Agent` do Agno com um modelo OpenRouter escolhido pelo perfil da tarefa:

| Agente | Categoria | Modelo (OpenRouter) | Por quê |
|---|---|---|---|
| IP Intel | Reconhecimento | `x-ai/grok-4` | Lookup rápido — custo/latência |
| DNS Intel | Reconhecimento | `x-ai/grok-4` | Lookup rápido |
| Recon | Reconhecimento | `x-ai/grok-4` | OSINT de alto volume |
| Vuln Scan | Avaliação | `anthropic/claude-sonnet-4-5` | Julgamento de severidade exige raciocínio cuidadoso |
| WAF Detect | Avaliação | `x-ai/grok-4` | Fingerprinting é majoritariamente lookup |
| Web Attack | Exploração | `anthropic/claude-sonnet-4-5` | Geração de PoC exige instruction-following rigoroso |
| App Analysis | Exploração | `anthropic/claude-sonnet-4-5` | Análise de bundle/rotas é raciocínio multi-passo |
| SAST/SCA | Código | `anthropic/claude-sonnet-4-5` | Leitura de código + julgamento de risco |
| DAST | Código | `anthropic/claude-sonnet-4-5` | Correlação de alertas dinâmicos |

```python
# agents/specialists.py
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.tools.mcp import MCPTools
from tools.browser import browser_navigate

GROK = "x-ai/grok-4"
CLAUDE = "anthropic/claude-sonnet-4-5"

# MCPTools recebe url + transport (não dicts com "type"/"name" da API antiga)
RECON_MCP = {"url": "http://recon-mcp:8001/mcp", "transport": "streamable-http"}
HEXSTRIKE_MCP = {"url": "http://hexstrike-mcp:8888/mcp", "transport": "streamable-http"}

SPECIALISTS = [
    dict(id="ip", name="Informações de IP", category="Reconhecimento", model=GROK,
         instructions=["Use a tool de IPinfo/Shodan/AbuseIPDB do recon-mcp para responder.",
                        "Sempre traga ASN, geolocalização, portas abertas e reputação."],
         mcp=[RECON_MCP]),
    dict(id="dns", name="Informações de DNS", category="Reconhecimento", model=GROK,
         instructions=["Use as tools de DNSDumpster/Netlas do recon-mcp.",
                        "Verifique SPF/DMARC/DKIM e liste subdomínios encontrados."],
         mcp=[RECON_MCP]),
    dict(id="recon", name="Recon", category="Reconhecimento", model=GROK,
         instructions=["Combine as tools de Censys/Shodan/Netlas para mapear a superfície de ataque.",
                        "Sugira o próximo agente (Vuln Scan ou WAF Detect) ao final."],
         mcp=[RECON_MCP]),
    dict(id="vuln", name="Scan de Vulnerabilidade", category="Avaliação", model=CLAUDE,
         instructions=["Use as tools do HexStrike para varredura de CVEs.",
                        "Classifique por severidade CVSS e priorize remediação."],
         mcp=[HEXSTRIKE_MCP]),
    dict(id="waf", name="Detecção de WAF", category="Avaliação", model=GROK,
         instructions=["Use as tools de fingerprint do HexStrike.",
                        "Identifique fornecedor, modo (bloqueio/detecção) e rate-limit."],
         mcp=[HEXSTRIKE_MCP]),
    dict(id="webatk", name="Ataque Web", category="Exploração", model=CLAUDE,
         instructions=["Apenas para alvos autorizados — sempre relembre isso na resposta.",
                        "Use HexStrike para sondas de SQLi/XSS/IDOR e gere PoCs ilustrativas."],
         mcp=[HEXSTRIKE_MCP]),
    dict(id="app", name="Análise de App", category="Exploração", model=CLAUDE,
         instructions=["Use browser_navigate para inspecionar rotas autenticadas quando necessário.",
                        "Procure segredos hardcoded e autorização feita só no client."],
         tools=[browser_navigate]),
    dict(id="sast", name="SAST / SCA", category="Código", model=CLAUDE,
         instructions=["Analise o código ou dependências fornecidas pelo usuário.",
                        "Aponte CWE, severidade e correção sugerida."]),
    dict(id="dast", name="DAST", category="Código", model=CLAUDE,
         instructions=["Use HexStrike para varredura dinâmica do alvo em execução.",
                        "Verifique headers de segurança HTTP e cookies."],
         mcp=[HEXSTRIKE_MCP]),
]

def build_specialist_agents() -> list[Agent]:
    agentes = []
    for spec in SPECIALISTS:
        mcp_tools = [MCPTools(**m) for m in spec.get("mcp", [])]
        agentes.append(Agent(
            name=spec["name"],
            id=spec["id"],
            model=OpenRouter(id=spec["model"]),
            instructions=spec["instructions"],
            tools=[*mcp_tools, *spec.get("tools", [])],
            markdown=True,
        ))
    return agentes
```

> 💡 **Duas mudanças da API v2 aqui:** o identificador do agente é **`id=`** (não `agent_id=`), e a tool MCP é **`MCPTools(url=..., transport="streamable-http")`** — a API antiga de dicts `{"type": "url", "name": ...}` não existe. As `MCPTools` HTTP precisam ser **conectadas** antes do uso; no backend, conecte-as no `lifespan` (ex.: `await mcp_tools.connect()`) ou use-as via `async with`, mantendo a conexão viva enquanto o app roda.

---

## 6. MCP: `recon-mcp` + HexStrike AI

### `recon-mcp` — as 6 APIs de OSINT como tools

```python
# mcp/recon-mcp/server.py
import os
import httpx
from fastmcp import FastMCP

mcp = FastMCP("Recon Tools 🔭")

@mcp.tool
def consultar_shodan(ip: str) -> str:
    """Consulta o Shodan por portas abertas, banners e CVEs conhecidos de um IP."""
    key = os.getenv("SHODAN_API_KEY")
    with httpx.Client(timeout=15) as client:
        r = client.get(f"https://api.shodan.io/shodan/host/{ip}", params={"key": key})
        d = r.json()
    portas = ", ".join(str(p) for p in d.get("ports", []))
    return f"IP {ip} · Org: {d.get('org')} · País: {d.get('country_name')} · Portas: {portas}"

@mcp.tool
def consultar_censys(query: str) -> str:
    """Busca hosts/certificados no Censys com uma query (ex: 'services.port:443')."""
    auth = (os.getenv("CENSYS_API_ID"), os.getenv("CENSYS_API_SECRET"))
    with httpx.Client(timeout=15, auth=auth) as client:
        r = client.get("https://search.censys.io/api/v2/hosts/search", params={"q": query})
        d = r.json()
    hits = d.get("result", {}).get("hits", [])
    return "\n".join(f"{h['ip']} — {h.get('location', {}).get('country')}" for h in hits[:10])

@mcp.tool
def consultar_ipinfo(ip: str) -> str:
    """Geolocalização, ASN e organização de um IP via IPinfo."""
    token = os.getenv("IPINFO_TOKEN")
    with httpx.Client(timeout=10) as client:
        d = client.get(f"https://ipinfo.io/{ip}/json", params={"token": token}).json()
    return f"{ip} · {d.get('city')}/{d.get('country')} · ASN/org: {d.get('org')}"

@mcp.tool
def verificar_ip_abuseipdb(ip: str) -> str:
    """Score de abuso e total de reports de um IP no AbuseIPDB."""
    key = os.getenv("ABUSEIPDB_API_KEY")
    with httpx.Client(timeout=10) as client:
        d = client.get(
            "https://api.abuseipdb.com/api/v2/check",
            headers={"Key": key, "Accept": "application/json"},
            params={"ipAddress": ip, "maxAgeInDays": 90},
        ).json()["data"]
    return f"{ip} · score: {d['abuseConfidenceScore']}% · reports: {d['totalReports']}"

@mcp.tool
def consultar_netlas(query: str) -> str:
    """Busca ativos de internet (hosts, certificados, domínios) via Netlas."""
    key = os.getenv("NETLAS_API_KEY")
    with httpx.Client(timeout=15) as client:
        d = client.get(
            "https://app.netlas.io/api/responses/",
            headers={"X-API-Key": key},
            params={"q": query},
        ).json()
    return f"{d.get('count', 0)} resultados encontrados para '{query}'"

@mcp.tool
def consultar_dnsdumpster(domain: str) -> str:
    """Enumera subdomínios e registros DNS de um domínio via DNSDumpster."""
    with httpx.Client(timeout=20) as client:
        d = client.get(f"https://api.dnsdumpster.com/domain/{domain}").json()
    subs = [h["domain"] for h in d.get("a", [])]
    return f"{len(subs)} subdomínios encontrados: {', '.join(subs[:15])}"

if __name__ == "__main__":
    mcp.run(transport="streamable-http", host="0.0.0.0", port=8001)
```

### HexStrike AI — sidecar de pentest

HexStrike AI é um servidor MCP que orquestra **150+ ferramentas de pentest** (nmap, sqlmap, nuclei, etc.) por trás de um conjunto pequeno de tools de alto nível, pensadas para serem chamadas por agentes de IA. Roda como seu próprio processo/container; o backend conecta nele como qualquer outro servidor MCP remoto.

```bash
# instalação (consulte o repositório oficial do projeto "hexstrike-ai" no GitHub —
# está em desenvolvimento ativo, confira a documentação mais recente)
git clone <repo-do-hexstrike-ai>
cd hexstrike-ai
uv sync
uv run python hexstrike_server.py --port 8888
```

```python
# conectando no Agno — agents/specialists.py já usa isso via MCPTools(**HEXSTRIKE_MCP)
HEXSTRIKE_MCP = {"type": "url", "url": "http://hexstrike-mcp:8888/mcp", "name": "hexstrike"}
```

> 💡 **Conecte também no Claude Code** para usar o HexStrike fora do produto, direto no terminal: `claude mcp add hexstrike -- <comando-de-start-do-servidor>`.

---

## 7. `browser-use` — Navegação Autenticada

Alguns agentes (App Analysis, por exemplo) precisam inspecionar páginas que exigem login ou interação — diferente das tools MCP, que fazem só requisições HTTP. `browser-use` dá ao agente controle de um navegador real.

```bash
uv add browser-use
uv run playwright install chromium
```

```python
# tools/browser.py
from browser_use import Agent as BrowserAgent
from browser_use.llm import ChatOpenAI
import asyncio

def browser_navigate(url: str, objetivo: str) -> str:
    """
    Abre um navegador real, navega até a URL e executa o objetivo descrito
    (ex: 'fazer login e abrir o dashboard', 'extrair as rotas do menu').
    Use quando o alvo exigir autenticação ou interação que uma simples
    requisição HTTP não resolve.
    """
    async def _run():
        agente_browser = BrowserAgent(
            task=f"Acesse {url} e {objetivo}",
            llm=ChatOpenAI(model="gpt-4o-mini"),
        )
        resultado = await agente_browser.run()
        return resultado.final_result()

    return asyncio.run(_run())
```

---

## 8. Team (Roteamento) + Workflow (Pipeline)

### Team — espelha o seletor de agente da UI

```python
# agents/team.py
from agno.team import Team
from agno.models.openrouter import OpenRouter
from agno.db.postgres import PostgresDb
from agents.specialists import build_specialist_agents

def build_panhacker_team() -> Team:
    return Team(
        name="PanHacker Router",
        mode="route",                         # o líder decide qual especialista atende
        model=OpenRouter(id="openai/gpt-5.4"), # roteamento confiável de tool-calling
        members=build_specialist_agents(),
        db=PostgresDb(
            session_table="panhacker_sessions",
            db_url="postgresql+psycopg://panhacker:panhacker@postgres:5432/panhacker",
        ),
        instructions=[
            "Direcione cada mensagem ao especialista certo pela categoria do pedido.",
            "Se o usuário pedir explicitamente um agente, respeite a escolha.",
        ],
        markdown=True,
    )
```

### Workflow — pipeline encadeado (recon → vuln → WAF → relatório)

```python
# agents/pipeline.py
from agno.db.postgres import PostgresDb
from agno.workflow import Workflow
from agno.workflow.step import Step
from agno.workflow.types import StepInput, StepOutput
from agents.specialists import build_specialist_agents

# Mapeia os especialistas por id (agora Agent.id, não agent_id)
_agentes = {a.id: a for a in build_specialist_agents()}

def etapa_recon(step_input: StepInput) -> StepOutput:
    alvo = str(step_input.input or "")
    r = _agentes["recon"].run(f"Mapeie a superfície de ataque de {alvo}", stream=False)
    return StepOutput(content=f"**Recon**\n{r.content}")

def etapa_vuln(step_input: StepInput) -> StepOutput:
    alvo = str(step_input.input or "")
    r = _agentes["vuln"].run(f"Escaneie vulnerabilidades em {alvo}", stream=False)
    return StepOutput(content=f"**Vulnerabilidades**\n{r.content}")

def etapa_waf(step_input: StepInput) -> StepOutput:
    alvo = str(step_input.input or "")
    r = _agentes["waf"].run(f"Existe WAF em {alvo}?", stream=False)
    return StepOutput(content=f"**WAF**\n{r.content}")

# Pipeline determinístico: recon → vuln scan → WAF detect
pipeline = Workflow(
    name="PanHacker Pipeline",
    description="Avaliação completa de um alvo autorizado, ponta a ponta.",
    db=PostgresDb(
        session_table="panhacker_pipeline",
        db_url="postgresql+psycopg://panhacker:panhacker@postgres:5432/panhacker",
    ),
    steps=[
        Step(name="recon", executor=etapa_recon),
        Step(name="vuln", executor=etapa_vuln),
        Step(name="waf", executor=etapa_waf),
    ],
)
```

Esse pipeline é disparado tanto por um botão dedicado na UI ("Avaliação completa") quanto quando um agente sugere encadear ("Quer que eu encadeie?") e o usuário confirma.

---

## 9. Postgres + Knowledge — Memória entre Scans

Além de armazenar sessões (já feito pelo `PostgresDb` acima), usamos `pgvector` + Agno Knowledge para que os agentes lembrem de scans anteriores entre conversas diferentes:

```bash
uv add pgvector
```

```python
# knowledge/store.py
from agno.knowledge.knowledge import Knowledge
from agno.vectordb.pgvector import PgVector
from agno.knowledge.embedder.openai import OpenAIEmbedder

scan_knowledge = Knowledge(
    vector_db=PgVector(
        table_name="scan_findings",
        db_url="postgresql+psycopg://panhacker:panhacker@postgres:5432/panhacker",
        embedder=OpenAIEmbedder(id="text-embedding-3-small"),
    ),
)

def registrar_achado(alvo: str, resumo: str) -> None:
    """Chamado ao final de cada scan — grava o resumo na base vetorial."""
    scan_knowledge.insert(name=alvo, text_content=f"Alvo: {alvo}\n{resumo}")
```

> 💡 Mesma migração do dia 5: **`Knowledge`** (não `TextKnowledgeBase`), embedder em **`agno.knowledge.embedder.openai`**, e conteúdo gravado com **`.insert(text_content=...)`** (não `.load_text`). O `PgVector` requer `uv add pgvector`.

Cada agente especialista pode receber `knowledge=scan_knowledge, search_knowledge=True` (igual ao padrão do dia 5) para responder perguntas como *"o que já sabemos sobre acme.dev?"* cruzando sessões antigas — esse é exatamente o pilar de **iteração** do Harness Engineering (dia 10) virando memória concreta e auditável.

---

## 10. Frontend: Next.js + shadcn/ui + AI Elements

### Setup

```bash
npx create-next-app@latest frontend --typescript --tailwind --app
cd frontend
npx shadcn@latest init
npx shadcn@latest add sidebar dropdown-menu dialog button badge card
npx ai-elements@latest add conversation message prompt-input response
```

### Portando os componentes do protótipo

| Componente do protótipo (`PanHacker AI (standalone).html`) | Equivalente em produção |
|---|---|
| `Sidebar` / `ChatRow` (React + Tailwind cru) | shadcn `Sidebar` + lista de chats vinda do backend |
| `AgentSelector` (dropdown manual) | shadcn `DropdownMenu` com a lista de 9 agentes |
| `Composer` (`textarea` + `setInterval` fake) | AI Elements `PromptInput` |
| `MessageItem` / `ThinkingDots` | AI Elements `Message` + `Response` — streaming real via `fetch` consumindo o SSE do FastAPI |
| `Home` / `HomeGrid` / `HomeList` / `HomeSpotlight` | shadcn `Card` em grid — mesmas 3 variações, agora como prop fixa em vez de tweak de artifact |

```tsx
// frontend/app/page.tsx (essência da conexão com o streaming real)
"use client";
import { useState } from "react";
import { Conversation, Message, Response } from "@/components/ai-elements";
import { PromptInput } from "@/components/ai-elements/prompt-input";

export default function Page() {
  const [messages, setMessages] = useState<{ role: string; content: string }[]>([]);

  async function send(text: string) {
    setMessages((m) => [...m, { role: "user", content: text }, { role: "assistant", content: "" }]);

    const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/chat/stream`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text, session_id: "demo" }),
    });
    const reader = res.body!.getReader();
    const decoder = new TextDecoder();
    let acc = "";

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      for (const line of decoder.decode(value).split("\n\n")) {
        if (!line.startsWith("data: ")) continue;
        const data = JSON.parse(line.slice(6));
        if (data.chunk) {
          acc += data.chunk;
          setMessages((m) => [...m.slice(0, -1), { role: "assistant", content: acc }]);
        }
      }
    }
  }

  return (
    <Conversation>
      {messages.map((m, i) => (
        <Message key={i} role={m.role}>
          <Response>{m.content}</Response>
        </Message>
      ))}
      <PromptInput onSubmit={send} placeholder="Pergunte a um agente do PanHacker..." />
    </Conversation>
  );
}
```

Mantenha o tema visual do protótipo no `tailwind.config.ts` / variáveis CSS do shadcn: cor primária `#d05840`, fundo escuro `#161615`, fonte mono `JetBrains Mono` para trechos de código e labels técnicos.

---

## 11. Harness Engineering Aplicado ao Próprio Projeto

O dia 10 ensinou os pilares do Harness Engineering — agora é hora de aplicá-los na construção do PanHacker AI:

```markdown
# CLAUDE.md (raiz do projeto PanHacker AI)

## Contexto do projeto
Suite multi-agente de recon/avaliação de segurança. Backend FastAPI + Agno,
frontend Next.js + shadcn/AI Elements, Postgres + pgvector, MCP para
ferramentas externas (recon-mcp, HexStrike).

## Arquitetura
- 9 agentes especialistas roteados por um Agno Team (mode=route)
- Workflow para o pipeline encadeado (recon → vuln → WAF → relatório)
- Modelos via OpenRouter: Grok para lookup rápido, Claude para raciocínio
  de segurança, OpenAI para roteamento do Team

## Convenções de código
- Backend: `uv run ruff check .` e `uv run ty check` antes de qualquer commit
- Frontend: componentes shadcn/AI Elements, nunca CSS solto fora do Tailwind

## Restrições importantes
- Nenhuma tool de ataque ativo (HexStrike, Web Attack) roda sem o usuário
  confirmar que tem autorização para o alvo
- Nunca logar API keys ou chaves do `.env`

## Como rodar
docker compose up -d postgres recon-mcp hexstrike-mcp
uv run fastapi dev backend/main.py
cd frontend && npm run dev
```

Use as skills do **Superpowers** (dia 10) durante a implementação: `brainstorming` para fechar o design de cada peça antes de codar, `test-driven-development` para os tools do `recon-mcp`, `requesting-code-review` antes de mesclar cada etapa. O **Claude Code** é o agente que efetivamente constrói o projeto, seguindo o `CLAUDE.md` acima como feedforward guide — e cada decisão tomada durante a construção (ex: "por que Grok para os agentes de lookup") vira uma entrada na memória persistente (`MEMORY.md`) para a próxima sessão de trabalho não precisar redescobrir o raciocínio.

---

## ✅ Checklist do Dia 11

- [ ] Ambiente do backend criado com UV; `ruff check` e `ty check` passando
- [ ] Docker Compose subindo Postgres com `pgvector`
- [ ] `recon-mcp` rodando com as 6 tools de OSINT (Shodan, Censys, IPinfo, AbuseIPDB, Netlas, DNSDumpster) configuradas com chaves reais
- [ ] HexStrike AI conectado como MCP sidecar
- [ ] `browser-use` integrado em pelo menos um agente
- [ ] Os 9 agentes especialistas criados, cada um com o modelo OpenRouter correto
- [ ] Team em modo `route` respondendo e escolhendo o especialista certo
- [ ] Workflow do pipeline encadeado funcionando ponta a ponta
- [ ] Sessões persistindo no Postgres (sobrevivem a um restart do backend)
- [ ] Knowledge com `pgvector` respondendo perguntas sobre scans anteriores
- [ ] Frontend Next.js + shadcn/ui + AI Elements rodando com streaming real (sem `setInterval` fake)
- [ ] `CLAUDE.md` do projeto escrito e versionado

---

## 📚 Referências

- [Agno — Teams](https://docs.agno.com/teams/overview)
- [Agno — Workflows](https://docs.agno.com/workflows/overview)
- [Agno — Knowledge](https://docs.agno.com/knowledge/overview)
- [Agno — OpenRouter](https://docs.agno.com/models/openrouter)
- [FastMCP — Documentação](https://gofastmcp.com)
- [pgvector — GitHub](https://github.com/pgvector/pgvector)
- [browser-use — GitHub](https://github.com/browser-use/browser-use)
- [Shodan API](https://developer.shodan.io)
- [Censys API](https://search.censys.io/api)
- [IPinfo API](https://ipinfo.io/developers)
- [AbuseIPDB API](https://www.abuseipdb.com/api)
- [Netlas API](https://netlas.io/api)
- [DNSDumpster](https://dnsdumpster.com)
- [shadcn/ui](https://ui.shadcn.com)
- [AI SDK Elements](https://ai-sdk.dev/elements)

---

> **Fim do curso!** Você tem agora um produto completo de ponta a ponta — agentes especializados, ferramentas reais via MCP, persistência, frontend de produção e o harness de engenharia que mantém tudo isso auditável e sustentável. A partir daqui, o PanHacker AI é seu para evoluir: novos agentes, novas integrações, novo pipeline. É exatamente o tipo de sistema que um time de blue team de verdade constrói e mantém.
