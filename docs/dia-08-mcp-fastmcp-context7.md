# 🛡️ Agentes de IA para Blue Teams — Dia 8: MCP, FastMCP e Context7

> **Duração estimada:** ~1 hora  
> **Pré-requisito:** Dias 1 a 7 concluídos  
> **Objetivo:** Entender o MCP como padrão de integração, criar servidores MCP rapidamente com FastMCP, e usar o Context7 para documentação atualizada nos agentes de código

---

## 📋 O que vamos fazer hoje

1. MCP — o padrão que conecta qualquer agente a qualquer ferramenta
2. Servidores MCP prontos para usar
3. FastMCP — criando servidores MCP em minutos
4. Context7 — documentação sempre atualizada para agentes de código
5. MCP no Agno e no Claude Code

---

## 1. MCP — Model Context Protocol

### O que é

MCP (Model Context Protocol) é um padrão aberto criado pela Anthropic em novembro de 2024. Define uma forma padronizada de conectar agentes de IA a ferramentas e fontes de dados externas.

Antes do MCP, cada integração era feita de forma bespoke — um SDK diferente para cada ferramenta, código que não reaproveitava nada. Hoje, qualquer ferramenta que implemente o MCP pode ser usada por qualquer agente compatível: Claude Code, Cursor, Agno, LangChain, CrewAI e mais.

```
Antes do MCP:
  Claude → integração customizada A → Ferramenta 1
  Cursor → integração customizada B → Ferramenta 1  (código duplicado!)
  Agno   → integração customizada C → Ferramenta 1  (código duplicado!)

Com MCP:
  Claude ──┐
  Cursor ──┤→ Servidor MCP → Ferramenta 1
  Agno   ──┘  (uma implementação, todos os clientes)
```

### Os três primitivos do MCP

**Tools** — funções que o agente pode chamar (como POST endpoints):
```python
@mcp.tool
def consultar_siem(severidade: str, horas: int) -> str:
    """Consulta alertas no SIEM por severidade e período."""
    ...
```

**Resources** — dados que o agente pode ler (como GET endpoints):
```python
@mcp.resource("siem://alertas/recentes")
def alertas_recentes() -> str:
    """Retorna os últimos 50 alertas."""
    ...
```

**Prompts** — templates reutilizáveis de instrução:
```python
@mcp.prompt
def analisar_incidente(id_incidente: str) -> str:
    return f"Analise o incidente #{id_incidente} seguindo o playbook de IR..."
```

---

## 2. Servidores MCP Prontos

Antes de criar o seu, vale conhecer o que já existe. O repositório oficial lista centenas de servidores prontos:

https://github.com/modelcontextprotocol/servers

Alguns relevantes para segurança:

| Servidor | O que faz |
|----------|-----------|
| `@modelcontextprotocol/server-filesystem` | Lê e escreve arquivos |
| `@modelcontextprotocol/server-github` | Issues, PRs, código no GitHub |
| `@modelcontextprotocol/server-postgres` | Consulta bancos PostgreSQL |
| `@modelcontextprotocol/server-slack` | Lê canais e envia mensagens |
| `@modelcontextprotocol/server-brave-search` | Busca na web via Brave |
| `mcp-server-fetch` | Faz requisições HTTP arbitrárias |

### Usando no Claude Code

```bash
# Adicionar servidor de filesystem
claude mcp add filesystem -- npx -y @modelcontextprotocol/server-filesystem /caminho/dos/logs

# Agora o Claude Code pode ler arquivos de log diretamente
```

### Usando no Agno

No Agno 2.x, um servidor MCP é conectado através da tool **`MCPTools`** (de `agno.tools.mcp`) e passado em `tools=[...]` — não existe parâmetro `mcp_servers`. Como a conexão é assíncrona, use `MCPTools` como *async context manager*:

```bash
uv add mcp   # SDK do MCP, necessário para o MCPTools do Agno
```

```python
import asyncio
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.mcp import MCPTools

load_dotenv()

async def main():
    # Servidor MCP remoto (HTTP)
    async with MCPTools(url="https://mcp.seu-siem.com/mcp", transport="streamable-http") as siem:
        agente = Agent(
            model=OpenAIChat(id="gpt-5.4-mini"),
            tools=[siem],
            markdown=True,
        )
        await agente.aprint_response("Liste os alertas críticos das últimas 24h.")

asyncio.run(main())
```

---

## 3. FastMCP — Criando Servidores MCP em Minutos

### O que é

FastMCP é o framework padrão para criar servidores MCP em Python. Foi tão bem recebido que a versão 1.0 foi incorporada ao SDK oficial do MCP. Hoje a versão standalone (PrefectHQ) é baixada mais de 1 milhão de vezes por dia e alimenta 70% dos servidores MCP em todas as linguagens.

A filosofia: declare uma função Python com type hints e docstring — o FastMCP gera automaticamente o schema, a validação e a documentação do MCP.

```bash
uv add fastmcp
```

### Comparando: MCP puro vs FastMCP

```python
# ❌ MCP puro — muito boilerplate
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent, CallToolResult

app = Server("meu-servidor")

@app.list_tools()
async def list_tools():
    return [Tool(
        name="verificar_ip",
        description="Verifica reputação de um IP",
        inputSchema={
            "type": "object",
            "properties": {"ip": {"type": "string"}},
            "required": ["ip"]
        }
    )]

@app.call_tool()
async def call_tool(name, arguments):
    if name == "verificar_ip":
        resultado = checar_ip(arguments["ip"])
        return [TextContent(type="text", text=resultado)]

async def main():
    async with stdio_server() as (r, w):
        await app.run(r, w, app.create_initialization_options())

# ✅ FastMCP — limpo e Pythônico
from fastmcp import FastMCP

mcp = FastMCP("meu-servidor")

@mcp.tool
def verificar_ip(ip: str) -> str:
    """Verifica a reputação de um endereço IP."""
    return checar_ip(ip)

if __name__ == "__main__":
    mcp.run()
```

Mesmo resultado. O FastMCP gera tudo automaticamente a partir dos type hints e da docstring.

---

### Servidor MCP de Segurança com FastMCP

```python
# soc_mcp_server.py
import httpx
import os
import subprocess
import socket
from fastmcp import FastMCP

mcp = FastMCP("SOC Tools 🛡️")

@mcp.tool
def verificar_ip_abuseipdb(ip: str) -> str:
    """
    Verifica a reputação de um endereço IP no AbuseIPDB.
    Retorna score de abuso, total de reports e país de origem.
    """
    api_key = os.getenv("ABUSEIPDB_API_KEY", "")
    if not api_key:
        return "ABUSEIPDB_API_KEY não configurada."

    try:
        with httpx.Client(timeout=10) as client:
            resp = client.get(
                "https://api.abuseipdb.com/api/v2/check",
                headers={"Key": api_key, "Accept": "application/json"},
                params={"ipAddress": ip, "maxAgeInDays": 90},
            )
            dados = resp.json()["data"]
        return (
            f"IP: {ip}\n"
            f"País: {dados.get('countryCode')}\n"
            f"Score de abuso: {dados['abuseConfidenceScore']}%\n"
            f"Total de reports: {dados['totalReports']}\n"
            f"ISP: {dados.get('isp')}"
        )
    except Exception as e:
        return f"Erro: {e}"


@mcp.tool
def verificar_hash_malwarebazaar(hash_value: str) -> str:
    """
    Verifica se um hash de arquivo (MD5/SHA1/SHA256) é malware conhecido
    usando o MalwareBazaar da abuse.ch.
    """
    try:
        with httpx.Client(timeout=15) as client:
            resp = client.post(
                "https://mb-api.abuse.ch/api/v1/",
                data={"query": "get_info", "hash": hash_value},
            )
            resultado = resp.json()

        if resultado["query_status"] == "hash_not_found":
            return f"Hash não encontrado no MalwareBazaar. (Não garante benignidade)"

        info = resultado["data"][0]
        return (
            f"⚠️ MALWARE CONFIRMADO\n"
            f"Nome: {info.get('file_name')}\n"
            f"Família: {info.get('signature')}\n"
            f"Tipo: {info.get('file_type')}\n"
            f"Tags: {', '.join(info.get('tags') or [])}\n"
            f"Primeira submissão: {info.get('first_seen')}"
        )
    except Exception as e:
        return f"Erro: {e}"


@mcp.tool
def verificar_porta(host: str, porta: int) -> str:
    """
    Verifica se uma porta TCP está aberta em um host.
    Útil para confirmar exposição de serviços.
    """
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(3)
        resultado = sock.connect_ex((host, porta))
        sock.close()
        status = "ABERTA" if resultado == 0 else "FECHADA"
        return f"Porta {porta} em {host}: {status}"
    except Exception as e:
        return f"Erro: {e}"


@mcp.tool
def listar_conexoes_suspeitas() -> str:
    """
    Lista conexões de rede ativas no sistema e identifica portas incomuns.
    Portas suspeitas: 4444, 1337, 31337, 8080 em conexões de saída.
    """
    try:
        result = subprocess.run(["ss", "-tunp"], capture_output=True, text=True)
        linhas = result.stdout.strip().split("\n")

        PORTAS_SUSPEITAS = {4444, 1337, 31337, 8080, 9001}
        suspeitas = []

        for linha in linhas[1:]:
            partes = linha.split()
            if len(partes) >= 5:
                for porta in PORTAS_SUSPEITAS:
                    if f":{porta}" in linha:
                        suspeitas.append(f"⚠️  SUSPEITO: {linha}")
                        break

        if suspeitas:
            return "Conexões suspeitas encontradas:\n" + "\n".join(suspeitas)
        return f"Nenhuma conexão suspeita encontrada.\n{len(linhas)-1} conexões ativas no total."
    except Exception as e:
        return f"Erro: {e}"


if __name__ == "__main__":
    mcp.run()  # stdio por padrão — compatível com Claude Code, Cursor, etc.
```

### Rodando e conectando

```bash
uv run python soc_mcp_server.py
```

**Conectando no Claude Code:**
```bash
claude mcp add soc-tools -- uv run python /caminho/para/soc_mcp_server.py
```

**Conectando no Agno:** (servidor local via stdio — o `command` sobe o processo do servidor)
```python
import asyncio
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.mcp import MCPTools

load_dotenv()

async def main():
    async with MCPTools(command="uv run python soc_mcp_server.py") as soc_tools:
        agente = Agent(
            model=OpenAIChat(id="gpt-5.4-mini"),
            tools=[soc_tools],
            markdown=True,
        )
        await agente.aprint_response(
            "Verifique o IP 185.220.101.45 e a porta 4444 no localhost. "
            "Tem algo suspeito?"
        )

asyncio.run(main())
```

---

### FastMCP com servidor HTTP (para acesso remoto)

```python
# soc_mcp_http.py — acessível por outros serviços na rede
from fastmcp import FastMCP

mcp = FastMCP("SOC Tools HTTP 🛡️")

# ... (mesmas tools de cima)

if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",  # ou "sse" para Server-Sent Events
        host="0.0.0.0",
        port=8000,
    )
```

```bash
uv run python soc_mcp_http.py
# Servidor disponível em http://0.0.0.0:8000/mcp
```

---

## 4. Context7 — Documentação Sempre Atualizada

### O problema

Quando você pede ao Claude Code para usar uma biblioteca, ele pode usar uma API desatualizada — porque seu conhecimento tem um cutoff de treinamento. O Agno mudou a API do `Agent`? O FastMCP tem um parâmetro novo? O agente não sabe.

### O que é o Context7

Context7 (https://context7.com) é um servidor MCP que resolve esse problema: ele busca a documentação **mais recente** de qualquer biblioteca diretamente dos repositórios oficiais e injeta no contexto do agente antes de ele responder.

```
Você: "Como criar um Agent com storage no Agno?"
         ↓
Context7 busca docs atuais do Agno no GitHub
         ↓
Claude Code responde com a API correta e atualizada
```

### Instalando o Context7

```bash
# No Claude Code
claude mcp add context7 -- npx -y @upstash/context7-mcp

# Ou com uvx (sem instalar globalmente)
claude mcp add context7 -- uvx context7-mcp
```

### Usando no Claude Code

Após instalar, basta adicionar `use context7` no seu prompt:

```
"Como criar um servidor FastMCP com autenticação? use context7"

"Qual a API correta do Agent no Agno para storage com SQLite? use context7"

"Como fazer streaming com Gradio 5? use context7"
```

O Context7 identifica as bibliotecas mencionadas, busca a documentação atual e usa como contexto antes de responder.

### Configurando no `CLAUDE.md`

Para não precisar escrever "use context7" sempre:

```markdown
# CLAUDE.md

## Instruções para o Claude Code

Sempre use o Context7 para buscar documentação atualizada antes de
usar qualquer biblioteca externa. Isso garante que você usa a API
correta e não uma versão desatualizada do seu treinamento.

Bibliotecas principais deste projeto:
- agno (framework de agentes)
- fastmcp (servidores MCP)
- fastapi (API REST)
- gradio (interfaces)
```

### Bibliotecas suportadas

Context7 suporta milhares de bibliotecas. Algumas relevantes para o curso:
- `agno`, `fastmcp`, `fastapi`, `gradio`
- `openai`, `anthropic`, `langchain`
- `pydantic`, `httpx`, `sqlalchemy`
- Qualquer biblioteca com repositório público no GitHub

---

## 5. MCP no Claude Code — Fluxo Completo

```bash
# 1. Adicionar o servidor MCP de SOC tools
claude mcp add soc-tools -- uv run python soc_mcp_server.py

# 2. Adicionar Context7 para docs atualizadas
claude mcp add context7 -- npx -y @upstash/context7-mcp

# 3. Adicionar servidor de filesystem para logs
claude mcp add logs -- npx -y @modelcontextprotocol/server-filesystem /var/log

# 4. Verificar o que está registrado
claude mcp list

# 5. Iniciar o Claude Code — todos os servidores ficam disponíveis
claude
```

Dentro do Claude Code, o agente decide automaticamente quando usar cada ferramenta:

```
Você: "Analise os logs de auth do último dia e verifique se algum 
       IP suspeito aparece no AbuseIPDB"

Claude Code:
  → usa filesystem MCP para ler /var/log/auth.log
  → extrai IPs encontrados
  → usa soc-tools MCP para verificar cada IP no AbuseIPDB
  → consolida e apresenta o relatório
```

---

## ✅ Checklist do Dia 8

- [ ] Entendeu os 3 primitivos do MCP: Tools, Resources, Prompts
- [ ] Explorou o repositório de servidores prontos
- [ ] Servidor FastMCP de SOC tools criado e rodando
- [ ] Conectou o servidor ao Claude Code com `claude mcp add`
- [ ] Conectou o servidor ao Agno via `MCPTools` (em `tools=[...]`, com `uv add mcp`)
- [ ] Context7 instalado no Claude Code
- [ ] Testou "use context7" em uma pergunta sobre o Agno ou FastMCP

---

## 📚 Referências

- [MCP — Especificação oficial](https://modelcontextprotocol.io)
- [FastMCP — Documentação](https://gofastmcp.com)
- [FastMCP — GitHub](https://github.com/jlowin/fastmcp)
- [Context7 — Site](https://context7.com)
- [Context7 — GitHub](https://github.com/upstash/context7)
- [Servidores MCP prontos](https://github.com/modelcontextprotocol/servers)
- [AbuseIPDB API](https://www.abuseipdb.com/api)
- [MalwareBazaar API](https://bazaar.abuse.ch/api/)

---

> **Próxima aula (Dia 9):** FastAPI — servindo seus agentes como uma API REST completa, com streaming, rotas organizadas e documentação automática.
