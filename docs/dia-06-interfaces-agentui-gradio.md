# 🛡️ Agentes de IA para Blue Teams — Dia 6: Interfaces — AgentOS, AgentUI e Gradio

> **Duração estimada:** ~1 hora  
> **Pré-requisito:** Dias 1 a 5 concluídos  
> **Objetivo:** Dar uma interface visual aos seus agentes — do backend AgentOS ao frontend AgentUI, e uma alternativa mais simples com Gradio

---

## 📋 O que vamos fazer hoje

1. Por que interfaces importam para agentes
2. AgentOS — o backend que serve seus agentes
3. AgentUI — interface Next.js oficial do Agno
4. shadcn/ui + AI Elements — componentes de chat de IA para frontend customizado
5. Gradio — interface Python, sem Node.js
6. Comparando as opções: quando usar cada uma

---

## 1. Por que Interfaces Importam

Até aqui, todos os nossos agentes rodam no terminal. Isso funciona para desenvolvimento, mas não para o time. Quando você quer que um analista L1 use o agente de triagem sem saber Python, você precisa de uma interface.

As três abordagens que vamos ver hoje:

```
Terminal (o que fizemos até agora)
  → só para devs, sem histórico visual, sem compartilhamento

AgentOS + AgentUI (opção oficial do Agno)
  → interface profissional, múltiplos agentes, histórico de sessões
  → requer Node.js

AgentOS + Gradio (opção Python pura)
  → interface funcional, zero Node.js, rápido de montar
  → ideal para demonstrações internas e protótipos
```

---

## 2. AgentOS — O Backend que Serve Seus Agentes

O AgentOS é um servidor FastAPI gerado automaticamente pelo Agno que expõe seus agentes via HTTP. Tanto o AgentUI quanto o Gradio (e qualquer outro frontend) se conectam a ele.

```bash
uv add "fastapi[standard]" sqlalchemy
```

```python
# exemplos/aula06/agentos.py
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.os import AgentOS
from agno.db.sqlite import SqliteDb
from agno.tools.websearch import WebSearchTools

load_dotenv()

db = SqliteDb(session_table="soc_agents", db_file="tmp/agents.db")

# ── Agente 1: Threat Intelligence ──────────────────────────────────
agente_ti = Agent(
    name="Threat Intelligence",
    id="threat-intel",
    model=OpenAIChat(id="gpt-5.4-mini"),
    tools=[WebSearchTools()],
    db=db,
    description="Analista de Threat Intelligence. Pesquisa ameaças, IOCs e grupos de ataque.",
    instructions=[
        "Sempre inclua fontes quando possível",
        "Classifique ameaças por severidade: CRÍTICO | ALTO | MÉDIO | BAIXO",
    ],
    add_history_to_context=True,
    num_history_runs=5,
    markdown=True,
)

# ── Agente 2: Analista de Alertas ─────────────────────────────────
agente_alertas = Agent(
    name="Analista de Alertas",
    id="alert-analyst",
    model=OpenAIChat(id="gpt-5.4"),
    db=db,
    description="Especialista em triagem de alertas de segurança do SIEM.",
    instructions=[
        "Classifique sempre: CRÍTICO | ALTO | MÉDIO | BAIXO",
        "Indique se é provável falso positivo",
        "Sugira ações específicas e acionáveis",
    ],
    add_history_to_context=True,
    num_history_runs=5,
    markdown=True,
)

# ── Agente 3: Gerador de Relatórios ───────────────────────────────
agente_relatorios = Agent(
    name="Gerador de Relatórios",
    id="report-generator",
    model=OpenAIChat(id="gpt-5.4-mini"),
    db=db,
    description="Gera relatórios de incidentes para diferentes audiências.",
    instructions=[
        "Adapte o nível técnico: Executivo | Técnico | Operacional",
        "Inclua timeline, impacto e lições aprendidas",
    ],
    add_history_to_context=True,
    num_history_runs=5,
    markdown=True,
)

# ── AgentOS: serve os agentes via HTTP na porta 7777 ───────────────
agent_os = AgentOS(
    agents=[agente_ti, agente_alertas, agente_relatorios]
)
app = agent_os.get_app()

if __name__ == "__main__":
    agent_os.serve("agentos:app", reload=True)
```

> 💡 **Mudanças da API v2:** o `AgentOS` agora vem de **`agno.os`** (não `agno.app.agentOS`); o banco é **`SqliteDb`** (de `agno.db.sqlite`) passado em **`db=`**; e o identificador do agente é **`id=`** (não `agent_id=`).

```bash
uv run python exemplos/aula06/agentos.py
```

```
INFO: Uvicorn running on http://0.0.0.0:7777
INFO: 3 agents registered
```

O AgentOS expõe endpoints automáticos como:
- `GET /v1/agents` — lista os agentes disponíveis
- `POST /v1/agents/{agent_id}/runs` — inicia uma conversa
- `GET /v1/agents/{agent_id}/sessions` — histórico de sessões

---

## 3. AgentUI — Interface Oficial do Agno

AgentUI é uma interface web open source construída com Next.js + TypeScript + Tailwind. É a opção mais completa — streaming em tempo real, visualização de tool calls, histórico de sessões e memória.

**Pré-requisito:** Node.js (https://nodejs.org)

```bash
# Em um terminal separado (fora da pasta Python)
npx create-agent-ui@latest
cd agent-ui
npm run dev
```

Abra http://localhost:3000.

### Conectando ao AgentOS

1. No sidebar esquerdo, o endpoint já aponta para `localhost:7777` por padrão
2. Se não estiver conectado, clique em configurações e insira `http://localhost:7777`
3. Os 3 agentes aparecem listados — escolha um e comece

**O que o AgentUI oferece:**
- 💬 Streaming em tempo real
- 🔧 Tool calls visíveis ("Buscando na web...")
- 🧠 Raciocínio passo a passo (se `reasoning=True`)
- 📋 Histórico de sessões por usuário
- 👤 Memória acumulada entre conversas

### Interface online (sem Node.js)

Se não quiser instalar Node.js agora, você pode usar a **interface web hospedada do Agno** conectada ao seu AgentOS local — o próprio `agentos.py` já serve tudo que ela precisa.

```python
# playground.py — um único agente servido pelo AgentOS
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.os import AgentOS

load_dotenv()

agente = Agent(
    name="Blue Team Assistant",
    id="blue-team-assistant",
    model=OpenAIChat(id="gpt-5.4-mini"),
    markdown=True,
)

agent_os = AgentOS(agents=[agente])
app = agent_os.get_app()

if __name__ == "__main__":
    agent_os.serve("playground:app", reload=True)
```

Com o servidor no ar, acesse https://os.agno.com, aponte o endpoint para `http://localhost:7777` e use direto no browser — sem instalar nada.

> 💡 O módulo `agno.playground` da v1 (`Playground`, `serve_playground_app`) **não existe mais** — no Agno 2.x tudo é servido pelo `AgentOS`, e a interface hospedada (antigo "playground") vive em https://os.agno.com.

---

## 4. shadcn/ui + AI Elements — Componentes de Chat de IA

O AgentUI é ótimo quando a interface pronta resolve. Mas quando o time precisa de uma tela **própria** — com a identidade visual da empresa, painéis customizados, regras específicas de exibição — você acaba construindo seu próprio frontend. E aí vale saber: o AgentUI já é **Next.js + Tailwind**, e por baixo usa **shadcn/ui**. Construir o seu não é começar do zero — é usar a mesma base.

### O que é shadcn/ui

shadcn/ui não é uma biblioteca que você instala como dependência. É uma coleção de componentes React (botões, diálogos, tabelas, formulários) que você **copia para dentro do seu projeto** via CLI — o código fica no seu repositório, você é dono dele e customiza à vontade. Roda sobre React + Tailwind.

### O que é AI Elements

É aqui que entra a parte específica de agentes. **AI Elements** é um registry de componentes **construído em cima do shadcn/ui**, mantido pela Vercel (time do AI SDK), com peças prontas para interfaces de IA — exatamente os elementos que um chat de agente precisa:

| Componente | O que faz |
|-----------|-----------|
| `Conversation` | Container da conversa, com auto-scroll para a última mensagem |
| `Message` | Bolha de mensagem (usuário / assistente) com avatar |
| `PromptInput` | Caixa de input com textarea, anexos e botão de envio |
| `Reasoning` | Exibe o raciocínio passo a passo do modelo (colapsável) |
| `Tool` | Mostra a chamada de ferramenta: nome, argumentos e resultado |
| `Sources` | Lista as fontes/citações que o agente usou |
| `Chain of Thought` | Visualiza a cadeia de pensamento em etapas |
| `Suggestion` | Botões de sugestão de próximas perguntas |

> 💡 **Por que isso importa para blue team:** os dois componentes mais valiosos aqui são `Tool` e `Reasoning`. Eles tornam **visível e auditável** o que o agente fez — qual ferramenta chamou, com que argumentos, o que recebeu de volta e por que decidiu agir. Para um analista de segurança, isso é a diferença entre confiar cegamente na resposta e conseguir revisar o caminho que levou até ela.

### Pré-requisitos

- Node.js 18+ e React 19
- Next.js 14+ (App Router)
- Tailwind CSS 4
- shadcn/ui inicializado (se não tiver, o instalador do AI Elements configura sozinho)
- AI SDK instalado

### Instalando

Os componentes são instalados **um a um** — você puxa só o que vai usar. Há duas formas equivalentes:

```bash
# Via CLI do AI Elements
npx ai-elements@latest add conversation
npx ai-elements@latest add message
npx ai-elements@latest add prompt-input
npx ai-elements@latest add tool

# Ou via CLI do shadcn (mesmo resultado)
npx shadcn@latest add @ai-elements/conversation
```

Cada componente cai em `@/components/ai-elements/` — código no seu repositório, versionado no Git, pronto para customizar.

### Exemplo: chat de agente com tool calls visíveis

```tsx
// app/chat/page.tsx — exemplo ilustrativo (a API exata está nos docs)
"use client";
import { useChat } from "@ai-sdk/react";
import { Conversation, ConversationContent } from "@/components/ai-elements/conversation";
import { Message, MessageContent } from "@/components/ai-elements/message";
import { PromptInput, PromptInputTextarea, PromptInputSubmit } from "@/components/ai-elements/prompt-input";
import { Tool } from "@/components/ai-elements/tool";
import { Reasoning } from "@/components/ai-elements/reasoning";

export default function Chat() {
  const { messages, sendMessage } = useChat();

  return (
    <div className="flex flex-col h-screen">
      <Conversation>
        <ConversationContent>
          {messages.map((m) => (
            <Message key={m.id} from={m.role}>
              <MessageContent>
                {m.parts.map((part, i) => {
                  if (part.type === "reasoning") return <Reasoning key={i}>{part.text}</Reasoning>;
                  if (part.type.startsWith("tool-")) return <Tool key={i} part={part} />;
                  if (part.type === "text") return <span key={i}>{part.text}</span>;
                })}
              </MessageContent>
            </Message>
          ))}
        </ConversationContent>
      </Conversation>

      <PromptInput onSubmit={(text) => sendMessage({ text })}>
        <PromptInputTextarea placeholder="Pergunte ao agente de triagem..." />
        <PromptInputSubmit />
      </PromptInput>
    </div>
  );
}
```

### Como conecta ao seu agente Agno

O frontend não fala direto com o Agno — ele conversa com um endpoint HTTP que faz streaming. Você tem duas rotas:
- **Apontar o `useChat` para o AgentOS** (o backend FastAPI que você subiu na Seção 2), consumindo o stream de respostas e tool calls.
- Ou criar uma **API route do Next.js** (`app/api/chat/route.ts`) que repassa as mensagens para o seu agente e devolve o stream no formato do AI SDK.

> 💡 Regra prática: comece pelo **AgentUI** (Seção 3) para validar o agente rápido. Só migre para um frontend próprio com shadcn + AI Elements quando precisar de identidade visual, painéis customizados ou integrar o chat dentro de um dashboard de segurança maior.

---

## 5. Gradio — Interface Python, Zero Node.js

Gradio é uma biblioteca Python que cria interfaces web interativas em poucas linhas. É mantida pela Hugging Face e amplamente usada para demos de IA.

**Por que Gradio para times de segurança:**
- Nenhuma dependência de Node.js ou JavaScript
- Interface funcional em menos de 30 linhas
- Fácil de customizar e compartilhar internamente
- Roda no próprio servidor — sem abrir portas extras além do Python

```bash
uv add gradio
```

### Chat simples com Gradio

```python
# exemplos/aula08/gradio_chat.py
import gradio as gr
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.db.sqlite import SqliteDb

load_dotenv()

agente = Agent(
    name="Blue Team Assistant",
    model=OpenAIChat(id="gpt-5.4-mini"),
    description="Analista de segurança blue team.",
    instructions=[
        "Classifique sempre a severidade: CRÍTICO | ALTO | MÉDIO | BAIXO",
        "Seja técnico e objetivo",
    ],
    db=SqliteDb(session_table="gradio_chat", db_file="tmp/gradio.db"),
    add_history_to_context=True,
    num_history_runs=10,
    markdown=True,
)

def responder(mensagem: str, historico: list) -> str:
    """Função chamada a cada mensagem do usuário."""
    resposta = agente.run(mensagem, stream=False)
    return resposta.content

# Interface Gradio
interface = gr.ChatInterface(
    fn=responder,
    title="🛡️ Blue Team AI Assistant",
    description="Analista de segurança especializado em blue team e resposta a incidentes.",
    examples=[
        "Quais são os 5 IoCs mais comuns em ataques de phishing?",
        "Como identificar movimentação lateral em logs do Windows?",
        "Qual a diferença entre um IDS e um IPS?",
    ],
    theme=gr.themes.Soft(),
)

if __name__ == "__main__":
    interface.launch(
        server_name="0.0.0.0",  # acessível na rede local
        server_port=7860,
        share=False,            # True para gerar link público temporário
    )
```

```bash
uv run python exemplos/aula08/gradio_chat.py
```

Abra http://localhost:7860 — interface pronta, sem Node.js.

---

### Multi-agente com Gradio

Você pode criar uma interface com abas para múltiplos agentes:

```python
# exemplos/aula08/gradio_multi_agente.py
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
            examples=["SSH brute force de 185.220.101.45 — 47 tentativas em 60s"]
        )

if __name__ == "__main__":
    app.launch(server_port=7860)
```

---

### Gradio com streaming

```python
# exemplos/aula08/gradio_streaming.py
import gradio as gr
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat

load_dotenv()

agente = Agent(
    model=OpenAIChat(id="gpt-5.4"),
    description="Analista forense especializado.",
    markdown=True,
)

def responder_stream(mensagem: str, historico: list):
    """Gerador que faz streaming da resposta token a token."""
    resposta_parcial = ""
    for chunk in agente.run(mensagem, stream=True):
        if chunk.content:
            resposta_parcial += chunk.content
            yield resposta_parcial  # Gradio atualiza a UI a cada yield

interface = gr.ChatInterface(
    fn=responder_stream,
    title="🛡️ Analista Forense",
    description="Análise forense com streaming em tempo real.",
)

if __name__ == "__main__":
    interface.launch(server_port=7860)
```

---

## 6. Comparando as Opções

| | Terminal | AgentUI | shadcn + AI Elements | Gradio |
|--|---------|---------|----------------------|--------|
| **Setup** | Zero | Node.js + npm | Next.js + shadcn | `uv add gradio` |
| **Streaming** | ✅ | ✅ | ✅ | ✅ |
| **Multi-agente** | Manual | ✅ Nativo | Você implementa | ✅ Com abas |
| **Histórico visual** | ❌ | ✅ | ✅ | ✅ |
| **Tool calls visíveis** | ✅ (texto) | ✅ (visual) | ✅ (componente `Tool`) | Parcial |
| **Compartilhar na rede** | ❌ | ✅ | ✅ | ✅ |
| **Link público temporário** | ❌ | ❌ | ❌ | ✅ (`share=True`) |
| **Customização visual** | ❌ | Limitada | Total (código é seu) | Alta |
| **Quando usar** | Dev/debug | Deploy interno | Produto/UI própria | Demo/protótipo |

**Regra prática:**
- Desenvolvendo e testando → terminal
- Deploy interno com time de segurança → AgentUI
- Interface própria, com identidade visual ou dashboard de segurança → shadcn + AI Elements
- Demo rápida ou protótipo → Gradio

---

## ✅ Checklist do Dia 6

- [ ] AgentOS rodando em localhost:7777 com 3 agentes
- [ ] AgentUI ou Playground conectado e mostrando os agentes
- [ ] Entendeu o papel do shadcn/ui + AI Elements para um frontend customizado
- [ ] Sabe quais componentes de IA tornam tool calls e reasoning auditáveis (`Tool`, `Reasoning`)
- [ ] Gradio simples rodando em localhost:7860
- [ ] Gradio multi-agente com abas funcionando
- [ ] Testou streaming no Gradio (`yield` no gerador)
- [ ] Entendeu quando usar cada interface

---

## 📚 Referências

- [Agno — AgentOS](https://docs.agno.com/agent-os/introduction)
- [Agno — AgentUI](https://docs.agno.com/other/agent-ui)
- [AgentUI — GitHub](https://github.com/agno-agi/agent-ui)
- [shadcn/ui — Documentação](https://ui.shadcn.com)
- [AI Elements — Visão geral](https://elements.ai-sdk.dev/overview)
- [AI Elements — Setup e instalação](https://elements.ai-sdk.dev/setup)
- [Gradio — Documentação](https://www.gradio.app/docs)
- [Gradio — ChatInterface](https://www.gradio.app/docs/gradio/chatinterface)

---

> **Próxima aula (Dia 7):** OpenRouter — usando qualquer modelo de qualquer provedor com uma única API, comparando preços e capacidades em tempo real.
