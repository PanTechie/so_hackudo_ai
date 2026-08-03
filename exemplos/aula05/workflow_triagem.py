# exemplos/aula05/workflow_triagem.py
# Dia 5 — Workflow determinístico de triagem (classificação → enriquecimento → ticket)
# Rode a partir da raiz:  uv run python exemplos/aula05/workflow_triagem.py
from pathlib import Path

from dotenv import load_dotenv

from agno.agent import Agent
from agno.db.sqlite import SqliteDb
from agno.models.openai import OpenAIChat
from agno.workflow import Workflow
from agno.workflow.step import Step
from agno.workflow.types import StepInput, StepOutput


load_dotenv()

# Garante que o diretório do banco exista.
Path("tmp").mkdir(parents=True, exist_ok=True)


# ────────────────────────────────────────────────────────────────
# Agentes especializados
# ────────────────────────────────────────────────────────────────

classificador = Agent(
    name="Classificador",
    model=OpenAIChat(id="gpt-4o-mini"),
    instructions=[
        (
            "Classifique o alerta em: tipo, severidade "
            "(CRÍTICO/ALTO/MÉDIO/BAIXO) e se é provável falso positivo."
        ),
        (
            "Responda somente em JSON válido com os campos: "
            "tipo, severidade, falso_positivo e confianca."
        ),
    ],
)

enriquecedor = Agent(
    name="Enriquecedor",
    model=OpenAIChat(id="gpt-4o-mini"),
    instructions=[
        (
            "Adicione contexto ao alerta: técnicas MITRE ATT&CK, "
            "TTPs, possível impacto e indicadores relevantes."
        ),
        "Considere a classificação recebida na análise.",
    ],
)

gerador_ticket = Agent(
    name="Gerador de Ticket",
    model=OpenAIChat(id="gpt-4o-mini"),
    instructions=[
        (
            "Gere um ticket de incidente estruturado contendo: título, "
            "descrição, severidade, evidências, ações imediatas e "
            "responsável sugerido."
        ),
        "Use linguagem clara para analistas L1 e L2.",
    ],
)


# ────────────────────────────────────────────────────────────────
# Etapa 1: classificação
# ────────────────────────────────────────────────────────────────


def executar_classificacao(step_input: StepInput) -> StepOutput:
    alerta = str(step_input.input or "").strip()

    if not alerta:
        return StepOutput(
            content="Nenhum alerta foi fornecido.",
            success=False,
            stop=True,
        )

    resposta = classificador.run(
        f"Classifique o seguinte alerta de segurança:\n\n{alerta}",
        stream=False,
    )

    if resposta.content is None:
        return StepOutput(
            content="O agente classificador não retornou conteúdo.",
            success=False,
            stop=True,
        )

    return StepOutput(
        content=str(resposta.content),
    )


# ────────────────────────────────────────────────────────────────
# Etapa 2: enriquecimento
# ────────────────────────────────────────────────────────────────


def executar_enriquecimento(step_input: StepInput) -> StepOutput:
    alerta = str(step_input.input or "")

    classificacao = step_input.get_step_content("classificacao")

    if not classificacao:
        return StepOutput(
            content="A classificação do alerta não está disponível.",
            success=False,
            stop=True,
        )

    resposta = enriquecedor.run(
        f"""
Alerta original:
{alerta}

Classificação:
{classificacao}

Adicione contexto de threat intelligence, possível impacto,
TTPs e técnicas MITRE ATT&CK relacionadas.
""".strip(),
        stream=False,
    )

    if resposta.content is None:
        return StepOutput(
            content="O agente enriquecedor não retornou conteúdo.",
            success=False,
            stop=True,
        )

    return StepOutput(
        content=str(resposta.content),
    )


# ────────────────────────────────────────────────────────────────
# Etapa 3: geração do ticket
# ────────────────────────────────────────────────────────────────


def executar_geracao_ticket(step_input: StepInput) -> StepOutput:
    alerta = str(step_input.input or "")

    classificacao = step_input.get_step_content("classificacao")
    enriquecimento = step_input.get_step_content("enriquecimento")

    if not classificacao or not enriquecimento:
        return StepOutput(
            content="Os resultados das etapas anteriores estão incompletos.",
            success=False,
            stop=True,
        )

    resposta = gerador_ticket.run(
        f"""
Gere o ticket de incidente com base na análise abaixo.

## Alerta original

{alerta}

## Classificação

{classificacao}

## Enriquecimento e contexto

{enriquecimento}
""".strip(),
        stream=False,
    )

    if resposta.content is None:
        return StepOutput(
            content="O agente gerador de ticket não retornou conteúdo.",
            success=False,
            stop=True,
        )

    return StepOutput(
        content=str(resposta.content),
    )


# ────────────────────────────────────────────────────────────────
# Workflow
# ────────────────────────────────────────────────────────────────

workflow = Workflow(
    name="Triagem de Alertas de Segurança",
    description=(
        "Pipeline de classificação, enriquecimento e geração "
        "de ticket para alertas de segurança."
    ),
    db=SqliteDb(
        session_table="triagem_workflow",
        db_file="tmp/workflows.db",
    ),
    steps=[
        Step(
            name="classificacao",
            description="Etapa 1/3: classificação inicial do alerta",
            executor=executar_classificacao,
        ),
        Step(
            name="enriquecimento",
            description="Etapa 2/3: enriquecimento com contexto",
            executor=executar_enriquecimento,
        ),
        Step(
            name="geracao_ticket",
            description="Etapa 3/3: geração do ticket de incidente",
            executor=executar_geracao_ticket,
        ),
    ],
)


alerta_exemplo = """
ALERTA SIEM - ID: SEC-2025-0847
Timestamp: 2025-03-15 03:14:22 UTC
Severidade detectada: HIGH
Evento: SSH_LOGIN_ROOT_EXTERNAL
Host: prod-web-01 (192.168.10.5)
IP Origem: 185.220.101.45 (AS: Tor Project, País: RU)
Usuário: root
Método auth: password
Tentativas anteriores: 47 (últimos 5 min)
"""


if __name__ == "__main__":
    workflow.print_response(
        input=alerta_exemplo,
        stream=True,
        stream_events=True,
        markdown=True,
    )
