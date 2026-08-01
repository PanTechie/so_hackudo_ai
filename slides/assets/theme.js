/* PanHacker AI — tema Tailwind compartilhado (Play CDN).
   Carregue logo após <script src="https://cdn.tailwindcss.com"></script>.
   Assim os utilitários do Tailwind já saem com as cores/fontes do template. */
tailwind.config = {
  // O template já tem seu próprio reset em panhacker.css; desligar o Preflight
  // evita que o reset do Tailwind sobrescreva h1/h2 e demais estilos de marca.
  corePlugins: { preflight: false },
  theme: {
    extend: {
      colors: {
        bg: '#161615', bg2: '#1c1c1a', panel: '#26251f', panel2: '#2c2b27',
        line: '#34332d',
        ink: '#E6DDD2', 'ink-dim': '#cfc6ba', muted: '#9a938a',
        terra: '#d05840', 'terra-soft': '#e0876f', 'terra-tint': '#ecb9ab',
        olive: '#a9b57a', gold: '#d9a05b',
      },
      fontFamily: {
        sans: ['Manrope', 'system-ui', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'ui-monospace', 'monospace'],
      },
      maxWidth: { deck: '1180px' },
    },
  },
};
