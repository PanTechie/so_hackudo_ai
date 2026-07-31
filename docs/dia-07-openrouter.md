# 🛡️ Agentes de IA para Blue Teams — Dia 7: OpenRouter — Um Endpoint, Todos os Modelos

> **Duração estimada:** ~1 hora  
> **Pré-requisito:** Dias 1 a 6 concluídos  
> **Objetivo:** Usar qualquer modelo de qualquer provedor através de uma única API, entender como o OpenRouter simplifica a troca e comparação de modelos

---

## 📋 O que vamos fazer hoje

1. O problema de múltiplos provedores
2. O que é o OpenRouter
3. Configurando OpenRouter no Agno
4. Comparando modelos lado a lado
5. Estratégias de fallback e roteamento inteligente
6. Boas práticas de custo e segurança

---

## 1. O Problema de Múltiplos Provedores

Nos dias anteriores usamos modelos da OpenAI. Mas no mundo real você vai querer testar diferentes modelos para diferentes tarefas — ou precisar de fallback quando um provedor cair.

O problema:

```python
# Para usar OpenAI:
from agno.models.openai import OpenAIChat
model = OpenAIChat(id="gpt-5.4-mini")
# OPENAI_API_KEY no .env  (openai já vem com o agno)

# Para usar Anthropic:  requer  uv add anthropic
from agno.models.anthropic import Claude
model = Claude(id="claude-sonnet-4-5")
# ANTHROPIC_API_KEY no .env

# Para usar Google:  requer  uv add google-genai
from agno.models.google import Gemini
model = Gemini(id="gemini-2.0-flash")
# GOOGLE_API_KEY no .env

# Para usar Mistral:  requer  uv add mistralai
from agno.models.mistral import MistralChat
model = MistralChat(id="mistral-large-latest")
# MISTRAL_API_KEY no .env
```

Cada provedor tem sua própria chave de API, SDK, formato de resposta e billing. Para um time que quer avaliar e comparar modelos, isso vira um pesadelo operacional.

> ⚠️ Note os `uv add` acima: cada provedor direto exige instalar o SDK correspondente (o `agno` só embute o `openai`). É justamente essa fricção que o OpenRouter elimina — com ele, **um único pacote** (`openai`, já instalado) acessa todos os provedores.

---

## 2. O que é o OpenRouter

OpenRouter (https://openrouter.ai) é um proxy unificado que dá acesso a **mais de 300 modelos** de todos os principais provedores através de **uma única API**, **uma única chave** e **um único billing**.

```
Seu código
    ↓ uma API (formato OpenAI)
OpenRouter
    ↓ roteia para o provedor correto
OpenAI | Anthropic | Google | Mistral | Meta | Cohere | ...
```

**Por que isso importa:**
- Uma `OPENROUTER_API_KEY` substitui 10 chaves diferentes
- Troca de modelo = trocar uma string
- Comparar custo real de diferentes modelos em um dashboard
- Fallback automático se um provedor cair
- Acesso a modelos open-source (Llama, Qwen, DeepSeek) sem infraestrutura própria

### Criando conta e chave

1. Acesse https://openrouter.ai
2. Crie uma conta e adicione créditos
3. Vá em **Keys** → **Create Key**
4. Adicione ao `.env`:

```env
OPENROUTER_API_KEY=sk-or-sua-chave-aqui
```

---

## 3. Usando OpenRouter no Agno

O OpenRouter é compatível com a API da OpenAI, então o Agno tem suporte nativo:

```python
# openrouter_basico.py
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openrouter import OpenRouter

load_dotenv()

agente = Agent(
    model=OpenRouter(id="openai/gpt-5.4-mini"),
    description="Analista de segurança blue team.",
    markdown=True,
)

agente.print_response(
    "Liste os 5 IoCs mais comuns em ataques de ransomware."
)
```

### IDs dos modelos no OpenRouter

O formato é sempre `provedor/modelo`:

```python
# OpenAI
"openai/gpt-5.4-mini"
"openai/gpt-5.4"
"openai/gpt-5.5"

# Anthropic
"anthropic/claude-sonnet-4-5"
"anthropic/claude-opus-4-6"

# Google
"google/gemini-2.0-flash"
"google/gemini-2.5-pro"

# Meta (open-source, sem custo de licença)
"meta-llama/llama-3.3-70b-instruct"
"meta-llama/llama-4-maverick"

# DeepSeek
"deepseek/deepseek-chat"
"deepseek/deepseek-r1"

# Mistral
"mistralai/mistral-large"
"mistralai/codestral-latest"
```

> 💡 Lista completa e atualizada: https://openrouter.ai/models

---

## 4. Comparando Modelos Lado a Lado

Uma das maiores vantagens do OpenRouter é poder comparar modelos com o mesmo código:

```python
# comparar_modelos.py
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openrouter import OpenRouter

load_dotenv()

TAREFA = """
Analise o seguinte alerta e classifique a severidade:

Failed password for root from 185.220.101.45 port 4892 ssh2 — 47 attempts in 60s.
Conectado com sucesso às 03:17. Seguido de download de script via wget.

Responda: severidade, tipo de ataque e 3 ações imediatas.
"""

modelos = [
    ("openai/gpt-5.4-mini",               "GPT-5.4 mini (OpenAI)"),
    ("anthropic/claude-sonnet-4-5",        "Claude Sonnet 4.5 (Anthropic)"),
    ("google/gemini-2.0-flash",            "Gemini 2.0 Flash (Google)"),
    ("meta-llama/llama-3.3-70b-instruct",  "Llama 3.3 70B (Meta, open-source)"),
    ("deepseek/deepseek-chat",             "DeepSeek Chat"),
]

for model_id, nome in modelos:
    print(f"\n{'='*60}")
    print(f"🤖 {nome}")
    print('='*60)

    agente = Agent(
        model=OpenRouter(id=model_id),
        markdown=False,
    )
    agente.print_response(TAREFA)
```

---

## 5. Fallback e Roteamento Inteligente

### Fallback manual

Se um modelo falhar ou estiver indisponível, tente outro:

```python
# fallback.py
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openrouter import OpenRouter

load_dotenv()

MODELOS_FALLBACK = [
    "openai/gpt-5.4",
    "anthropic/claude-sonnet-4-5",
    "google/gemini-2.0-flash",
]

def criar_agente_com_fallback(tarefa: str) -> str:
    for model_id in MODELOS_FALLBACK:
        try:
            agente = Agent(
                model=OpenRouter(id=model_id),
                markdown=False,
            )
            resposta = agente.run(tarefa, stream=False)
            print(f"✅ Respondido por: {model_id}")
            return resposta.content
        except Exception as e:
            print(f"⚠️  {model_id} falhou: {e}. Tentando próximo...")

    return "Todos os modelos falharam."

resultado = criar_agente_com_fallback(
    "Classifique: SSH brute force de IP estrangeiro às 3h. Severidade?"
)
print(resultado)
```

### Roteamento por tarefa

Use modelos diferentes para tarefas diferentes, otimizando custo:

```python
# roteamento.py
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openrouter import OpenRouter

load_dotenv()

def agente_para_tarefa(tipo: str) -> Agent:
    """Escolhe o modelo certo para cada tipo de tarefa."""

    modelos = {
        # Triagem rápida — barato e rápido
        "triagem":     "openai/gpt-5.4-mini",
        # Análise técnica — melhor custo-benefício
        "analise":     "anthropic/claude-sonnet-4-5",
        # Relatório executivo — melhor qualidade de escrita
        "relatorio":   "google/gemini-2.5-pro",
        # Código e scripts — especializado
        "codigo":      "mistralai/codestral-latest",
        # Sem custo de API — open-source
        "opensource":  "meta-llama/llama-3.3-70b-instruct",
    }

    model_id = modelos.get(tipo, "openai/gpt-5.4-mini")

    return Agent(
        model=OpenRouter(id=model_id),
        markdown=True,
    )

# Triagem de 100 alertas — usa modelo barato
agente_triagem = agente_para_tarefa("triagem")
agente_triagem.print_response(
    "Classifique: port scan de 10.0.0.50 para 10.0.0.0/24"
)

# Análise forense — usa modelo mais capaz
agente_analise = agente_para_tarefa("analise")
agente_analise.print_response(
    "Analise em profundidade: servidor web com download de payload às 3h, "
    "seguido de conexão C2 persistente e leitura de /etc/shadow."
)
```

---

## 6. Boas Práticas de Custo e Segurança

### Monitorando custos

O OpenRouter tem um dashboard em https://openrouter.ai/activity onde você vê:
- Custo por modelo
- Tokens consumidos por chamada
- Histórico completo de requisições

### Limitando gastos

```python
# Defina um budget máximo no .env ou direto no modelo
agente = Agent(
    model=OpenRouter(
        id="openai/gpt-5.4",
        max_tokens=1000,  # limita tokens de saída por chamada
    ),
    markdown=True,
)
```

### Modelos gratuitos para desenvolvimento

O OpenRouter oferece alguns modelos gratuitos (com rate limits) — úteis para desenvolvimento sem gastar créditos:

```python
# Modelos gratuitos (verificar disponibilidade em openrouter.ai/models?q=free)
"meta-llama/llama-3.3-70b-instruct:free"
"google/gemini-2.0-flash-exp:free"
"deepseek/deepseek-chat:free"
```

```python
# desenvolvimento_gratuito.py
agente = Agent(
    model=OpenRouter(id="meta-llama/llama-3.3-70b-instruct:free"),
    description="Analista de segurança para testes.",
    markdown=True,
)

agente.print_response("O que é um ataque de pass-the-hash?")
```

### Segurança da chave

```env
# .env — nunca commitar!
OPENROUTER_API_KEY=sk-or-sua-chave

# Boas práticas:
# - Crie chaves separadas para dev e produção
# - Configure limite de gasto na dashboard do OpenRouter
# - Rotacione chaves periodicamente
# - Monitore o uso diariamente
```

---

## 7. OpenRouter vs SDK Direto — Quando Usar Cada Um

| | SDK Direto (OpenAI, Anthropic...) | OpenRouter |
|--|----------------------------------|------------|
| **Chaves** | Uma por provedor | Uma única |
| **Billing** | Um por provedor | Centralizado |
| **Latência** | Menor (sem proxy) | +10-50ms |
| **Disponibilidade** | Depende do provedor | Fallback automático |
| **Modelos** | Só do provedor | 300+ modelos |
| **Quando usar** | Produção com modelo fixo | Experimentação, multi-modelo, fallback |

---

## ✅ Checklist do Dia 7

- [ ] Conta no OpenRouter criada e `OPENROUTER_API_KEY` no `.env`
- [ ] Primeira chamada com `OpenRouter(id="openai/gpt-5.4-mini")` funcionando
- [ ] Comparação de 3+ modelos para a mesma tarefa de segurança
- [ ] Fallback entre modelos implementado
- [ ] Roteamento por tipo de tarefa funcionando
- [ ] Entendeu quando usar OpenRouter vs SDK direto

---

## 📚 Referências

- [OpenRouter — Site](https://openrouter.ai)
- [OpenRouter — Lista de modelos](https://openrouter.ai/models)
- [OpenRouter — Dashboard de uso](https://openrouter.ai/activity)
- [Agno — OpenRouter](https://docs.agno.com/models/openrouter)

---

> **Próxima aula (Dia 8):** MCP, FastMCP e Context7 — o protocolo padrão para conectar agentes a qualquer ferramenta, como criar servidores em minutos com FastMCP, e como o Context7 fornece documentação atualizada para seus agentes de código.
