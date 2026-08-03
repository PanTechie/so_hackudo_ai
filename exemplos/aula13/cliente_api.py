# exemplos/aula13/cliente_api.py
# Aula 13 — Cliente Python que consome a API (completa e streaming)
# Suba a API em outro terminal (api_agente.py ou api_streaming.py) antes.
# Rode a partir da raiz:  uv run python exemplos/aula13/cliente_api.py
import json

import httpx

BASE_URL = "http://localhost:8000"


def analisar(alerta: str) -> dict:
    with httpx.Client() as client:
        resp = client.post(f"{BASE_URL}/analisar", json={"alerta": alerta})
        resp.raise_for_status()
        return resp.json()


def analisar_streaming(alerta: str) -> None:
    with httpx.Client() as client:
        with client.stream(
            "POST",
            f"{BASE_URL}/analisar/stream",
            json={"alerta": alerta},
            timeout=60,
        ) as resp:
            for linha in resp.iter_lines():
                if linha.startswith("data: "):
                    dados = json.loads(linha[6:])
                    if "chunk" in dados:
                        print(dados["chunk"], end="", flush=True)
                    elif dados.get("done"):
                        print("\n[fim]")


if __name__ == "__main__":
    # Requer a api_agente.py rodando:
    print(analisar("Mimikatz detectado em WORKSTATION-42"))
    # Requer a api_streaming.py rodando:
    # analisar_streaming("SSH brute force detectado — 200 tentativas em 30s")
