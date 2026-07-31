# 🛡️ Agentes de IA para Blue Teams — Dia 10: Skills, Superpowers e Metodologia

> **Duração estimada:** ~1 hora  
> **Pré-requisito:** Dias 1 a 6 concluídos  
> **Objetivo:** Entender o ecossistema de skills e MCP para potencializar agentes de código, conhecer as metodologias que separam times que escalam IA com qualidade dos que acumulam dívida

---

## 📋 O que vamos fazer hoje

1. O que são Skills — e como elas funcionam nos agentes de código
2. Superpowers — framework de skills para desenvolvimento agêntico
3. Graphify — transformar qualquer codebase em grafo de conhecimento
4. SDD — Spec-Driven Development
5. Harness Engineering — o que separa times que escalam IA dos que acumulam dívida

---

## 1. O que são Skills?

No contexto de agentes de código (Claude Code, Cursor, Codex, Gemini CLI), uma **skill** é um arquivo de instrução — geralmente um `SKILL.md` ou similar — que ensina ao agente como executar uma tarefa específica de forma padronizada.

Diferente de um prompt solto no chat, uma skill:
- Fica **persistida no repositório** (`.claude/skills/`, `.cursor/rules/`, etc.)
- É **carregada automaticamente** pelo agente quando relevante
- Define um **processo completo** — não só o que fazer, mas como, em que ordem, o que verificar
- Pode ser **compartilhada** com o time via Git

**Analogia para blue team:** Uma skill é como um playbook de resposta a incidentes, mas para o agente de IA. Em vez de o analista seguir o playbook, o agente segue a skill — e você auditou o processo antes de rodar.

### Estrutura típica de uma skill

```markdown
# SKILL: analyze-log

## Quando usar
Ative esta skill quando o usuário pedir análise de logs de segurança.

## Processo
1. Leia o arquivo de log completo
2. Identifique padrões: brute force, logins suspeitos, comandos maliciosos
3. Para cada achado, registre: linha, timestamp, severidade, evidência
4. Gere um relatório em formato JSON seguindo o template em /templates/log-report.json
5. Salve o relatório em /reports/YYYY-MM-DD-log-analysis.json

## Restrições
- Nunca modifique o arquivo de log original
- Se encontrar severidade CRÍTICO, interrompa e avise o usuário antes de continuar
```

### Criando skills sem escrever na mão: o `skill-creator`

Você não precisa redigir o `SKILL.md` do zero. O Claude Code traz uma skill chamada **`skill-creator`**, cujo papel é justamente **criar, editar, otimizar e medir** outras skills.

Em vez de você escrever a instrução e torcer para o agente ativá-la na hora certa, o `skill-creator`:
- Faz perguntas sobre **quando** a skill deve disparar e **o que** ela deve fazer
- Gera o arquivo `SKILL.md` já com o frontmatter correto (`name`, `description`)
- Ajuda a afinar a `description` — é ela que o agente usa para decidir se a skill é relevante
- Permite rodar **evals** para medir se a skill dispara nos casos certos (e não nos errados)

```bash
# Dentro do Claude Code, invoque a skill pelo nome:
/skill-creator

# Exemplos de pedido:
# "Crie uma skill para triagem de alertas do nosso SIEM"
# "Melhore a description da skill analyze-log — ela não está disparando"
# "Rode um eval na skill de resposta a incidentes"
```

> 💡 **Para blue team:** a maior dor de uma skill mal feita não é o conteúdo — é ela **não disparar** quando deveria, ou disparar fora de hora. O `skill-creator` trata a `description` como o ponto crítico de qualidade e ainda deixa você **testar** o gatilho antes de confiar a skill a um processo de segurança.

---

## 2. Superpowers — Framework de Skills para Desenvolvimento Agentico

**Repositório:** https://github.com/obra/superpowers  
**Stars:** 209k | **Forks:** 18.6k

Superpowers é um framework completo de skills e metodologia de desenvolvimento para agentes de código. É um dos projetos mais estrelados no GitHub de 2025/2026.

### O que é

É um conjunto de skills composáveis que, ao serem instaladas no seu agente (Claude Code, Cursor, Codex, Gemini CLI, etc.), mudam completamente como ele trabalha:

Em vez de pular direto para gerar código, o agente:
1. **Para** e entende o que você realmente quer construir
2. **Propõe uma especificação** em partes curtas para você validar
3. **Cria um plano de implementação** detalhado com tarefas granulares
4. **Executa com subagentes** em paralelo, revisando cada entrega
5. **Testa com TDD** — RED → GREEN → REFACTOR, sem exceção

### Skills incluídas

| Skill | O que faz |
|-------|-----------|
| `brainstorming` | Refinamento da ideia via perguntas antes de qualquer código |
| `writing-plans` | Plano detalhado com tarefas de 2-5 min, arquivos e verificações |
| `test-driven-development` | Ciclo RED-GREEN-REFACTOR obrigatório |
| `subagent-driven-development` | Subagentes para cada tarefa com revisão em 2 estágios |
| `systematic-debugging` | Processo de 4 fases para root cause |
| `requesting-code-review` | Checklist antes de pedir revisão |
| `using-git-worktrees` | Branch isolada para cada feature |
| `brainstorming` | Design colaborativo via perguntas socráticas |

### Instalando no Claude Code

```bash
# Via marketplace oficial da Anthropic
/plugin install superpowers@claude-plugins-official

# Ou via marketplace do Superpowers
/plugin marketplace add obra/superpowers-marketplace
/plugin install superpowers@superpowers-marketplace
```

### O fluxo na prática

Sem Superpowers, você diz "crie um endpoint de análise de logs" e o agente sai gerando código.

Com Superpowers, o agente pergunta:
- "Que tipo de logs? Qual o formato de entrada?"
- "Qual o formato de saída esperado?"
- "Existe autenticação? Quais permissões?"
- "Como você quer testar isso?"

Só depois de validar a spec, ele cria o plano e começa a implementar — em tarefas pequenas e testáveis.

> 💡 **Para blue team:** O Superpowers resolve o maior problema de usar IA em produção de segurança: o agente que "acha" que entendeu e gera código que parece certo mas não está. O processo de spec e revisão força alinhamento antes de qualquer linha de código.

---

## 3. Graphify — Codebase como Grafo de Conhecimento

**Repositório:** https://github.com/safishamsi/graphify  
**Stars:** 53.2k | **YC S26**

Graphify é uma skill para agentes de código que transforma qualquer pasta — código, SQL, documentação, PDFs, imagens, vídeos — em um **grafo de conhecimento consultável**.

### O problema que resolve

Quando um agente de IA trabalha em um repositório grande, ele precisa ler muitos arquivos para entender o contexto. Isso é lento, caro em tokens e impreciso. O Graphify faz esse trabalho uma vez, cria uma representação estruturada, e o agente consulta o grafo em vez de reler o código.

```bash
# Instalar
uv tool install graphifyy

# Registrar a skill no Claude Code
graphify install

# Dentro do Claude Code, mapear o projeto:
/graphify .
```

Isso gera:
```
graphify-out/
├── graph.html       ← visualização interativa no browser
├── GRAPH_REPORT.md  ← destaques: conceitos-chave, conexões, perguntas sugeridas
└── graph.json       ← grafo completo — consultável sem reler os arquivos
```

### Consultando o grafo

```bash
/graphify query "o que conecta autenticação ao banco de dados?"
/graphify path "UserService" "DatabasePool"
/graphify explain "RateLimiter"
```

### Aplicações em segurança

```bash
# Mapear um repositório de infraestrutura
/graphify ./infra

# Consultar conexões críticas
/graphify query "quais serviços têm acesso direto ao banco de dados?"
/graphify query "onde as credenciais são passadas como argumento?"
/graphify query "quais endpoints não têm validação de autenticação?"
```

> 💡 O código é processado **localmente via tree-sitter** — nenhuma linha de código sai da sua máquina. Apenas docs, PDFs e imagens passam pela API do modelo. Isso é documentado na seção de privacidade do Graphify.

### Instalando para o projeto inteiro (não só localmente)

```bash
# Instala a skill no repositório — fica no Git para toda a equipe
graphify install --project
git add .claude/skills/graphify/
git commit -m "feat: adiciona skill do Graphify para toda a equipe"
```

---

## 4. SDD — Spec-Driven Development

### O problema do "vibe coding"

"Vibe coding" é quando você descreve vagamente o que quer e aceita o que o modelo gera. Funciona para protótipos rápidos, mas em produção — especialmente em segurança — gera:

- Código que parece funcionar mas tem falhas de lógica
- Decisões arquiteturais que ninguém sabe por que foram tomadas
- Impossibilidade de auditar o raciocínio por trás do sistema
- Dívida técnica que se acumula silenciosamente

### O que é SDD

Spec-Driven Development (SDD) é uma metodologia onde a especificação — não o código — é o artefato central. Você investe tempo definindo e documentando o que o sistema deve fazer antes de qualquer implementação.

Birgitta Böckeler (Martin Fowler's blog) define três níveis:

| Nível | Descrição | Quando usar |
|-------|-----------|-------------|
| **Spec-first** | Spec bem escrita antes de começar, mas pode ser abandonada depois | Maioria dos projetos |
| **Spec-anchored** | Spec é mantida e atualizada durante toda a vida do projeto | Projetos de médio/longo prazo |
| **Spec-as-source** | Spec é o único artefato editado; código é 100% gerado | Casos específicos, ainda emergente |

### Na prática com Claude Code

```
Fluxo SDD com Claude Code:

1. Você redige a spec (pode ser em Markdown, no CLAUDE.md ou num arquivo separado)
   ↓
2. Claude Code lê a spec e faz perguntas de clarificação
   ↓
3. Você valida e atualiza a spec com base nas perguntas
   ↓
4. Claude Code cria o plano de implementação
   ↓
5. Você revisa o plano antes de qualquer código
   ↓
6. Implementação em pequenas etapas testáveis
   ↓
7. Ao final, a spec é atualizada com as decisões tomadas
```

### O arquivo CLAUDE.md

Todo projeto com Claude Code deve ter um `CLAUDE.md` na raiz — é o documento que o Claude Code lê automaticamente ao iniciar qualquer sessão. É onde você coloca:

```markdown
# CLAUDE.md

## Contexto do projeto
Sistema de triagem de alertas de segurança para o SOC da empresa X.

## Arquitetura
- FastAPI como servidor HTTP
- Agno para orquestração de agentes
- PostgreSQL para persistência
- Redis para cache de sessões

## Convenções de código
- Type hints obrigatórios em todas as funções
- Docstrings em português
- Testes com pytest, cobertura mínima de 80%

## Restrições importantes
- Nunca logar credenciais ou tokens
- Endpoints de análise exigem autenticação JWT
- Modelos de dados seguem o schema em /docs/schema.md

## Como rodar
uv run fastapi dev src/main.py
uv run pytest tests/
```

### Memória persistente: `MEMORY.md`

O `CLAUDE.md` guarda o contexto **estável** do projeto — arquitetura, convenções, restrições. Mas e o que o agente **aprende ao longo do tempo**? Para isso o Claude Code mantém uma **memória persistente baseada em arquivos**.

A ideia: cada fato relevante vira **um arquivo só dele**, com frontmatter, dentro de uma pasta de memória. Um índice central — o `MEMORY.md` — lista todos eles em uma linha cada, e é esse índice que o agente carrega no início de cada sessão.

```markdown
---
name: politica-de-logs
description: Regra do SOC sobre o que nunca pode ser logado
metadata:
  type: project
---

Nenhum agente pode logar credenciais, tokens JWT ou PII de cliente.
Achados sensíveis vão para o cofre, não para o stdout. Ver [[schema-de-alertas]].
```

E o índice `MEMORY.md` ganha uma linha apontando para o fato:

```markdown
- [Política de logs](politica-de-logs.md) — o que nunca pode ser logado no SOC
```

Diferenças em relação ao `CLAUDE.md`:

| `CLAUDE.md` | Memória / `MEMORY.md` |
|-------------|------------------------|
| Um arquivo único na raiz | Uma pasta com um arquivo por fato + índice |
| Contexto estável do projeto | Fatos que se acumulam sessão após sessão |
| Você edita à mão | O agente registra e atualiza conforme aprende |
| Carregado por inteiro | Índice carregado sempre; cada fato lido sob demanda |

Os tipos de memória mais úteis para um time de segurança:
- **`project`** — decisões e restrições do trabalho em andamento (ex.: política de logs acima)
- **`feedback`** — correções que você deu ao agente, com o **porquê** (para ele não repetir o erro)
- **`reference`** — ponteiros para recursos externos (dashboards, tickets, runbooks)
- **`user`** — quem é você e como prefere trabalhar

> 💡 **Conexão com Harness Engineering:** a memória é o pilar de **iteração** virando concreto — cada lição aprendida deixa de se perder no fim da sessão e passa a ser um arquivo auditável, versionável no Git e revisável pelo time.

### Lições aprendidas (do artigo de referência)

- **Tempo em planejamento = menos retrabalho.** Projetos iniciados com spec detalhada têm muito menos "wholesales changes" durante a implementação
- **Build in small, testable chunks.** Pequenas etapas são mais fáceis de revisar, testar e corrigir
- **Segurança deve ser incorporada cedo.** Adicionar OAuth no final força redeploy completo; na spec, você define isso antes
- **Revisitar e atualizar a spec continuamente.** A spec não é um documento estático — evolui com o projeto

---

## 5. Harness Engineering

### O que é

Harness Engineering é o nome que tem sido dado ao conjunto de práticas de engenharia necessárias para usar agentes de IA de forma **confiável e auditável** em produção.

O termo vem de uma analogia: um harness (arnês) é o sistema de controle que mantém um veículo poderoso dentro de limites seguros. O agente de IA é o veículo — rápido e capaz. O harness é o que garante que ele não saiu da pista.

Times que tratam IA como aceleração sem proteção tendem a escalar dívida. Times que constroem harness consistente conseguem escalar velocidade com mais confiança.

### Os pilares do Harness Engineering

**1. Feedforward guides (guias de entrada)**

São as instruções, specs e contextos que você fornece **antes** do agente agir:
- `CLAUDE.md` — contexto do projeto
- `MEMORY.md` e a memória persistente — lições acumuladas de sessões anteriores
- Skills — processos padronizados
- Specs — o que deve ser construído
- Restrições explícitas — o que nunca fazer

**2. Feedback sensors (sensores de saída)**

São os mecanismos que verificam se o agente fez a coisa certa:
- Testes automatizados (unit, integration, e2e)
- Linting e type checking (Ruff, Ty)
- Code review — humano ou automatizado
- Logs estruturados das ações do agente

**3. Iterative harness (ciclo contínuo)**

O harness não é construído uma vez — é refinado continuamente:
- Cada erro do agente vira uma nova restrição ou test
- Cada pattern bom vira uma nova skill
- O `CLAUDE.md` é atualizado com as lições aprendidas

### A analogia da torre de controle

O harness é a torre de controle. O avião (agente) pode ser rápido e poderoso, mas sem plano de voo, comunicação e regras de aproximação, a chance de colisão aumenta rápido.

### Na prática para blue team

| Sem Harness | Com Harness |
|-------------|-------------|
| Agente gera código sem contexto de segurança | CLAUDE.md define restrições de segurança |
| Ninguém sabe por que o agente tomou uma decisão | Spec documenta o raciocínio antes do código |
| Bug de segurança descoberto em produção | Testes e type checking pegam antes do deploy |
| Agente muda comportamento entre sessões | Skills garantem processo consistente |
| Código que ninguém entende em 6 meses | Spec atualizada serve de documentação viva |

### O papel do desenvolvedor muda

O papel do desenvolvedor e do líder técnico evolui de executor de sintaxe para designer de sistema de controle.

Você não está mais escrevendo cada linha de código — você está **desenhando o sistema** que garante que o código gerado é correto, seguro e auditável. Para um time de segurança, isso é natural: vocês já pensam em sistemas, não em linhas individuais.

---

## 6. Tudo junto: o Workflow Completo

```
Projeto novo
     ↓
1. Crie o CLAUDE.md com contexto, arquitetura e restrições
     ↓
2. Instale o Superpowers no Claude Code
   /plugin install superpowers@claude-plugins-official
     ↓
3. Mapeie o codebase existente com Graphify (se houver)
   graphify install --project
   /graphify .
     ↓
4. Escreva a spec do que vai construir (SDD)
     ↓
5. Deixe o Superpowers guiar o processo:
   brainstorming → spec → plano → implementação com TDD
     ↓
6. Itere: cada lição aprendida vira skill, restrição ou test
     ↓
= Harness Engineering em ação
```

---

## ✅ Checklist do Dia 10

- [ ] Entendeu o que é uma skill e por que ela é diferente de um prompt solto
- [ ] Criou ou ajustou uma skill com o `skill-creator` (incluindo a `description`)
- [ ] Instalou o Superpowers no Claude Code
- [ ] Entendeu o fluxo do Superpowers: brainstorming → spec → plano → TDD
- [ ] Instalou o Graphify e mapeou um repositório com `/graphify .`
- [ ] Criou ou revisou o `CLAUDE.md` do projeto
- [ ] Entendeu a diferença entre `CLAUDE.md` e a memória persistente (`MEMORY.md`)
- [ ] Entendeu os 3 pilares do Harness Engineering (feedforward, feedback, iteração)

---

## 📚 Referências

- [Superpowers — GitHub](https://github.com/obra/superpowers)
- [Graphify — GitHub](https://github.com/safishamsi/graphify)
- [SDD — Birgitta Böckeler (Martin Fowler's blog)](https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html)
- [Harness Engineering — Martin Fowler](https://martinfowler.com/articles/harness-engineering.html)
- [Harness Engineering — OpenAI](https://openai.com/index/harness-engineering/)
- [Harness Engineering — NDD Tech](https://making.ndd.tech/harness-engineering-o-que-separa-times-que-escalam-ia-dos-que-escalam-d%C3%ADvida-d7cdd5eee4bd)
- [SDD com Claude Code — Heeki Park](https://heeki.medium.com/using-spec-driven-development-with-claude-code-4a1ebe5d9f29)

---

> **Próxima aula (Dia 11) — Projeto Final!** Você agora tem as ferramentas técnicas e as metodologias para construir agentes de IA de forma estruturada, auditável e sustentável. No dia 11, vamos juntar tudo isso em um projeto completo: o PanHacker AI.
