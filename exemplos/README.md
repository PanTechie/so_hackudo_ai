# 🧪 Exemplos de Código do Curso

Cada arquivo aqui corresponde a um exemplo apresentado nos roteiros em [`../docs/`](../docs/).
A organização é **uma pasta por dia de aula**.

> ⚠️ **Rode sempre a partir da raiz do projeto** (`so_hackudo_ai/`), não de dentro das
> pastas — os exemplos leem dados compartilhados por caminho relativo à raiz
> (`logs/`, `knowledge/`, `tmp/`).
>
> ```bash
> uv run python exemplos/dia03/formato_json.py
> ```

## Dia 1 — Setup e primeira integração
| Arquivo | O que demonstra |
|---|---|
| [dia01/main.py](dia01/main.py) | Primeira chamada com Agno ("Olá, IA!") |

## Dia 2 — Chat, roles, temperatura, thinking, search
| Arquivo | O que demonstra |
|---|---|
| [dia02/chat.py](dia02/chat.py) | Chat interativo com histórico em memória |
| [dia02/temperatura.py](dia02/temperatura.py) | Efeito da temperatura na consistência |
| [dia02/thinking.py](dia02/thinking.py) | Modo reasoning para análise complexa |
| [dia02/search_agent.py](dia02/search_agent.py) | Agente com busca na web |
| [dia02/chat_completo.py](dia02/chat_completo.py) | Histórico + temperatura + web search |

## Dia 3 — Prompt Engineering
| Arquivo | O que demonstra |
|---|---|
| [dia03/prompt_basico.py](dia03/prompt_basico.py) | Precisão vs ambiguidade no prompt |
| [dia03/formato_json.py](dia03/formato_json.py) | Saída estruturada em JSON |
| [dia03/template_relatorio.py](dia03/template_relatorio.py) | Preenchimento de template |
| [dia03/arquivo_txt.py](dia03/arquivo_txt.py) | `.txt` como input (lê `logs/auth.log`) |
| [dia03/arquivo_pdf.py](dia03/arquivo_pdf.py) | PDF como input (requer `uv add pymupdf`) |
| [dia03/arquivo_imagem.py](dia03/arquivo_imagem.py) | Imagem/Vision como input |
| [dia03/triagem_alertas.py](dia03/triagem_alertas.py) | Triagem automatizada de uma fila |

## Dia 4 — Tools do Agno
| Arquivo | O que demonstra |
|---|---|
| [dia04/tools_prontas.py](dia04/tools_prontas.py) | PythonTools, FileTools, ShellTools |
| [dia04/tools/threat_intel.py](dia04/tools/threat_intel.py) | Tools personalizadas com `@tool` + httpx |
| [dia04/agente_threat_intel.py](dia04/agente_threat_intel.py) | Agente de Threat Intel usando as tools |
| [dia04/chat_persistente.py](dia04/chat_persistente.py) | Memória persistente com `SqliteDb` |
| [dia04/multi_sessao.py](dia04/multi_sessao.py) | Múltiplas sessões isoladas |

## Dia 5 — Agno avançado
| Arquivo | O que demonstra |
|---|---|
| [dia05/reasoning_agent.py](dia05/reasoning_agent.py) | Reasoning passo a passo |
| [dia05/team_soc.py](dia05/team_soc.py) | Team de especialistas (modo coordinate) |
| [dia05/agente_com_knowledge.py](dia05/agente_com_knowledge.py) | Knowledge base (RAG) com LanceDb |
| [dia05/workflow_triagem.py](dia05/workflow_triagem.py) | Workflow determinístico (Step-based) |

## Dia 6 — Interfaces (pré-organizado, aula ainda não dada)
| Arquivo | O que demonstra |
|---|---|
| [dia06/agentos.py](dia06/agentos.py) | Backend AgentOS servindo 3 agentes |
| [dia06/playground.py](dia06/playground.py) | Um agente via AgentOS (os.agno.com) |
| [dia06/gradio_chat.py](dia06/gradio_chat.py) | Chat simples com Gradio |
| [dia06/gradio_multi_agente.py](dia06/gradio_multi_agente.py) | Gradio com abas por agente |
| [dia06/gradio_streaming.py](dia06/gradio_streaming.py) | Gradio com streaming (yield) |

---

**Dependências opcionais por exemplo:** alguns exemplos pedem instalação extra —
`uv add pymupdf` (PDF), `uv add gradio` (Dia 6 Gradio), `uv add "fastapi[standard]"`
(AgentOS). O modelo `Nvidia` do `agente_com_knowledge.py` usa `NVIDIA_API_KEY` no `.env`.
