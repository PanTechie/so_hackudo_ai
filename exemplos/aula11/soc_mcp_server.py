# exemplos/aula11/soc_mcp_server.py
# Aula 11 — Servidor MCP de SOC com FastMCP
# Requer:  uv add fastmcp
# Rodar direto:        uv run python exemplos/aula11/soc_mcp_server.py
# Conectar no Claude:  claude mcp add soc-tools -- uv run python exemplos/aula11/soc_mcp_server.py
import os
import socket
import subprocess

import httpx
from fastmcp import FastMCP

mcp = FastMCP("SOC Tools 🛡️")


@mcp.tool
def verificar_ip_abuseipdb(ip: str) -> str:
    """Reputação de um IP no AbuseIPDB: score de abuso, reports e país."""
    api_key = os.getenv("ABUSEIPDB_API_KEY", "")
    if not api_key:
        return "ABUSEIPDB_API_KEY não configurada."
    try:
        with httpx.Client(timeout=10) as client:
            resp = client.get(
                "https://api.abuseipdb.com/api/v2/check",
                headers={"Key": api_key, "Accept": "application/json"},
                params={"ipAddress": ip, "maxAgeInDays": 90},
            )
            dados = resp.json()["data"]
        return (
            f"IP: {ip}\n"
            f"País: {dados.get('countryCode')}\n"
            f"Score de abuso: {dados['abuseConfidenceScore']}%\n"
            f"Total de reports: {dados['totalReports']}\n"
            f"ISP: {dados.get('isp')}"
        )
    except Exception as e:
        return f"Erro: {e}"


@mcp.tool
def verificar_hash_malwarebazaar(hash_value: str) -> str:
    """Verifica se um hash (MD5/SHA1/SHA256) é malware conhecido no MalwareBazaar."""
    try:
        with httpx.Client(timeout=15) as client:
            resp = client.post(
                "https://mb-api.abuse.ch/api/v1/",
                data={"query": "get_info", "hash": hash_value},
            )
            resultado = resp.json()
        if resultado["query_status"] == "hash_not_found":
            return "Hash não encontrado no MalwareBazaar. (Não garante benignidade)"
        info = resultado["data"][0]
        return (
            f"⚠️ MALWARE CONFIRMADO\n"
            f"Nome: {info.get('file_name')}\n"
            f"Família: {info.get('signature')}\n"
            f"Tipo: {info.get('file_type')}\n"
            f"Tags: {', '.join(info.get('tags') or [])}"
        )
    except Exception as e:
        return f"Erro: {e}"


@mcp.tool
def verificar_porta(host: str, porta: int) -> str:
    """Verifica se uma porta TCP está aberta em um host."""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(3)
        resultado = sock.connect_ex((host, porta))
        sock.close()
        return f"Porta {porta} em {host}: {'ABERTA' if resultado == 0 else 'FECHADA'}"
    except Exception as e:
        return f"Erro: {e}"


@mcp.tool
def listar_conexoes_suspeitas() -> str:
    """Lista conexões de rede ativas e destaca portas incomuns (4444, 1337, 31337…)."""
    try:
        result = subprocess.run(["ss", "-tunp"], capture_output=True, text=True)
        linhas = result.stdout.strip().split("\n")
        PORTAS_SUSPEITAS = {4444, 1337, 31337, 8080, 9001}
        suspeitas = [
            f"⚠️  {linha}"
            for linha in linhas[1:]
            if any(f":{p}" in linha for p in PORTAS_SUSPEITAS)
        ]
        if suspeitas:
            return "Conexões suspeitas:\n" + "\n".join(suspeitas)
        return f"Nenhuma conexão suspeita. {len(linhas) - 1} conexões ativas."
    except Exception as e:
        return f"Erro: {e}"


if __name__ == "__main__":
    mcp.run()  # stdio por padrão — compatível com Claude Code, Cursor, etc.
