# 🧪 Exemplos de Código do Curso

Cada arquivo corresponde a um exemplo apresentado nos slides ([`../slides/`](../slides/))
e nos roteiros ([`../docs/`](../docs/)). A organização é **uma pasta por aula**, na
mesma numeração dos slides (`aula01`, `aula02`, …).

> ⚠️ **Rode sempre a partir da raiz do projeto** (`so_hackudo_ai/`), não de dentro das
> pastas — os exemplos leem dados compartilhados por caminho relativo à raiz
> (`logs/`, `knowledge/`, `tmp/`).
>
> ```bash
> uv run python exemplos/aula03/formato_json.py
> ```

## Aula 01 — Setup e primeira integração
| Arquivo | O que demonstra |
|---|---|
| [aula01/main.py](aula01/main.py) | Primeira chamada com Agno ("Olá, IA!") |

## Aula 02 — Chat, roles, temperatura, thinking, search
| Arquivo | O que demonstra |
|---|---|
| [aula02/chat.py](aula02/chat.py) | Chat interativo com histórico em memória |
| [aula02/temperatura.py](aula02/temperatura.py) | Efeito da temperatura na consistência |
| [aula02/thinking.py](aula02/thinking.py) | Modo reasoning para análise complexa |
| [aula02/search_agent.py](aula02/search_agent.py) | Agente com busca na web |
| [aula02/chat_completo.py](aula02/chat_completo.py) | Histórico + temperatura + web search |

## Aula 03 — Prompt Engineering
| Arquivo | O que demonstra |
|---|---|
| [aula03/prompt_basico.py](aula03/prompt_basico.py) | Precisão vs ambiguidade no prompt |
| [aula03/formato_json.py](aula03/formato_json.py) | Saída estruturada em JSON |
| [aula03/template_relatorio.py](aula03/template_relatorio.py) | Preenchimento de template |
| [aula03/arquivo_txt.py](aula03/arquivo_txt.py) | `.txt` como input (lê `logs/auth.log`) |
| [aula03/arquivo_pdf.py](aula03/arquivo_pdf.py) | PDF como input (requer `uv add pymupdf`) |
| [aula03/arquivo_imagem.py](aula03/arquivo_imagem.py) | Imagem/Vision como input |
| [aula03/triagem_alertas.py](aula03/triagem_alertas.py) | Triagem automatizada de uma fila |

## Aula 04 — Tools do Agno
| Arquivo | O que demonstra |
|---|---|
| [aula04/tools_prontas.py](aula04/tools_prontas.py) | PythonTools, FileTools, ShellTools |
| [aula04/tools/threat_intel.py](aula04/tools/threat_intel.py) | Tools personalizadas com `@tool` + httpx |
| [aula04/agente_threat_intel.py](aula04/agente_threat_intel.py) | Agente de Threat Intel usando as tools |
| [aula04/chat_persistente.py](aula04/chat_persistente.py) | Memória persistente com `SqliteDb` |
| [aula04/multi_sessao.py](aula04/multi_sessao.py) | Múltiplas sessões isoladas |

## Aula 05 — Agno avançado
| Arquivo | O que demonstra |
|---|---|
| [aula05/reasoning_agent.py](aula05/reasoning_agent.py) | Reasoning passo a passo |
| [aula05/team_soc.py](aula05/team_soc.py) | Team de especialistas (modo coordinate) |
| [aula05/agente_com_knowledge.py](aula05/agente_com_knowledge.py) | Knowledge base (RAG) com LanceDb |
| [aula05/workflow_triagem.py](aula05/workflow_triagem.py) | Workflow determinístico (Step-based) |

## Aula 06 — AgentOS
| Arquivo | O que demonstra |
|---|---|
| [aula06/agentos.py](aula06/agentos.py) | Backend AgentOS servindo 3 agentes |
| [aula06/playground.py](aula06/playground.py) | Um agente via AgentOS (os.agno.com) |

## Aula 07 — AgentUI + shadcn/AI Elements
Frontend (Next.js/React/TypeScript) — sem exemplo Python neste repo.
Use `npx create-agent-ui@latest` e conecte no AgentOS (aula 06). Ver [slides](../slides/aula-07-agentui-shadcn.html).

## Aula 08 — Gradio
| Arquivo | O que demonstra |
|---|---|
| [aula08/gradio_chat.py](aula08/gradio_chat.py) | Chat simples com Gradio |
| [aula08/gradio_multi_agente.py](aula08/gradio_multi_agente.py) | Gradio com abas por agente |
| [aula08/gradio_streaming.py](aula08/gradio_streaming.py) | Gradio com streaming (yield) |

## Aula 09 — OpenRouter
| Arquivo | O que demonstra |
|---|---|
| [aula09/openrouter_basico.py](aula09/openrouter_basico.py) | Primeira chamada via OpenRouter |
| [aula09/comparar_modelos.py](aula09/comparar_modelos.py) | Mesma tarefa em vários modelos |
| [aula09/roteamento.py](aula09/roteamento.py) | Fallback e roteamento por tarefa |

## Aula 10 — OmniRoute
| Arquivo | O que demonstra |
|---|---|
| [aula10/agente_omniroute.py](aula10/agente_omniroute.py) | Agno + gateway local via `OpenAILike` |

## Aula 11 — MCP + FastMCP
| Arquivo | O que demonstra |
|---|---|
| [aula11/soc_mcp_server.py](aula11/soc_mcp_server.py) | Servidor MCP de SOC com FastMCP |
| [aula11/agente_mcp.py](aula11/agente_mcp.py) | Conectar o servidor no Agno via `MCPTools` |

## Aula 12 — Context7
Ferramenta de MCP + CLI do Claude Code — sem exemplo Python.
`claude mcp add context7 -- npx -y @upstash/context7-mcp` e use `use context7`. Ver [slides](../slides/aula-12-context7.html).

## Aula 13 — FastAPI
| Arquivo | O que demonstra |
|---|---|
| [aula13/api_agente.py](aula13/api_agente.py) | Agente servido via endpoint REST |
| [aula13/api_streaming.py](aula13/api_streaming.py) | Streaming SSE |
| [aula13/cliente_api.py](aula13/cliente_api.py) | Cliente Python (completo e streaming) |

## Aulas 14–16 — Metodologia
Skills/Superpowers, Graphify e SDD/Harness são metodologia e ferramentas de CLI —
sem exemplo Python standalone. Ver os slides correspondentes em [`../slides/`](../slides/).

---

**Dependências opcionais por exemplo:** `uv add pymupdf` (PDF), `uv add gradio` (aula 08),
`uv add "fastapi[standard]"` (aula 06/13), `uv add fastmcp mcp` (aula 11). O modelo `Nvidia`
do `agente_com_knowledge.py` usa `NVIDIA_API_KEY`; OpenRouter usa `OPENROUTER_API_KEY`.
