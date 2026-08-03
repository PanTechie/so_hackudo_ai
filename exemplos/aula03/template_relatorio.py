# exemplos/aula03/template_relatorio.py
# Dia 3 — Preenchimento de um template de relatório
# Rode a partir da raiz:  uv run python exemplos/aula03/template_relatorio.py
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat

load_dotenv()

TEMPLATE = """## Relatório de Incidente

**Severidade:** [SEVERIDADE]
**Tipo:** [TIPO_ATAQUE]

### Resumo Executivo
[RESUMO_2_FRASES]

### Evidências
[LISTA_EVIDENCIAS]

### Análise Técnica
[ANALISE_DETALHADA]

### Ações Recomendadas
[LISTA_ACOES]"""

agente = Agent(
    model=OpenAIChat(id="gpt-5.4-mini"),
    description="""Você gera relatórios de incidente preenchendo templates.
    Substitua cada [PLACEHOLDER] pelo conteúdo apropriado.
    Mantenha EXATAMENTE a estrutura markdown do template.""",
    markdown=True,
)

eventos = """
03:14 - SSH root login de 185.220.101.45 (RU)
03:17 - Download de script malicioso via wget
03:18 - Execução do script, conexão C2 estabelecida
03:21 - Acesso a /etc/shadow
"""

agente.print_response(
    f"Preencha o template com base nestes eventos:\n\n"
    f"TEMPLATE:\n{TEMPLATE}\n\n"
    f"EVENTOS:\n{eventos}\n\n"
    f"Relatório preenchido:"
)
