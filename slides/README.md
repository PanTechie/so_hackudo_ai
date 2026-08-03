# 🖥️ Slides — Agentes de IA para Blue Teams

Decks de apresentação do curso, no tema **PanHacker** (terracota `#d05840`, fundo
escuro, Manrope + JetBrains Mono). Um HTML por aula.

## Como usar

Abra qualquer arquivo no navegador — comece por **[`index.html`](index.html)**, que
lista todas as aulas.

**Navegação:** `←` `→` `↑` `↓` `espaço` `PageUp/Down` `Home` `End` · setas/pontos na
tela · swipe no toque. Deep-link por slide via `#N` (ex.: `aula-06-agentos.html#5`).
`Ctrl/⌘+P` imprime um slide por página (PDF).

## Estrutura

```
slides/
├── index.html                     ← landing com todas as aulas
├── assets/
│   ├── panhacker.css              ← tema, componentes, animações e acessibilidade
│   ├── fonts.css + fonts/         ← Manrope + JetBrains Mono self-hosted (offline)
│   └── deck.js                    ← motor de navegação (teclado/toque/aria)
├── aula-01-setup.html             ┐
├── aula-02-chat-roles.html        │ Fundação (01–05)
├── aula-03-prompt-engineering.html│
├── aula-04-tools.html             │
├── aula-05-agno-avancado.html     ┘
├── aula-06-agentos.html           ┐ Interfaces (06–08)
├── aula-07-agentui-shadcn.html    │
├── aula-08-gradio.html            ┘
├── aula-09-openrouter.html        ┐ Modelos (09–10)
├── aula-10-omniroute.html         ┘
├── aula-11-mcp-fastmcp.html       ┐ Integração & API (11–13)
├── aula-12-context7.html          │
├── aula-13-fastapi.html           ┘
├── aula-14-skills-superpowers.html┐ Metodologia (14–16)
├── aula-15-graphify.html          │
├── aula-16-sdd-harness.html       ┘
└── projeto-final-panhacker.html   ← Capstone
```

## Stack

- **`panhacker.css`** — tema (cores + fontes), componentes de marca e acessibilidade
  (foco visível, `prefers-reduced-motion`, alvos de toque 44px, `text-wrap:balance`,
  `@media print`).
- **Fontes self-hosted** — Manrope + JetBrains Mono em `assets/fonts/` (woff2, subset
  latin) via `assets/fonts.css`.
- **`deck.js`** — navegação acessível (controles são `<button>` com `aria-label`,
  `aria-live` anuncia a troca, deep-link `#N`).

> 100% **offline** — sem CDN nem Google Fonts. Para editar o visual de **todas** as
> aulas de uma vez, mexa só em `assets/`.

## Recursos por aula

- 🔨 **Construindo o PanHacker** — a partir da aula 04, cada deck fecha com um
  checkpoint que soma uma peça ao projeto final (incremental).
- Os exemplos de código referenciados vivem em [`../exemplos/`](../exemplos/); os
  roteiros completos, em [`../docs/`](../docs/).
