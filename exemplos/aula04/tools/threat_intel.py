# exemplos/aula04/tools/threat_intel.py
# Dia 4 — Tools personalizadas de Threat Intelligence com @tool + httpx
import os
import httpx
from agno.tools import tool


@tool
def verificar_ip_abuseipdb(ip: str) -> str:
    """
    Consulta o AbuseIPDB para verificar se um IP foi reportado como abusivo.
    Retorna score de abuso, total de reports e país de origem.
    """
    api_key = os.getenv("ABUSEIPDB_API_KEY")
    if not api_key:
        return "ABUSEIPDB_API_KEY não configurada no .env"

    try:
        with httpx.Client(timeout=10.0) as client:
            response = client.get(
                "https://api.abuseipdb.com/api/v2/check",
                headers={"Key": api_key, "Accept": "application/json"},
                params={"ipAddress": ip, "maxAgeInDays": 90},
            )
            response.raise_for_status()
            dados = response.json()["data"]

        return (
            f"IP: {ip}\n"
            f"País: {dados.get('countryCode', 'Desconhecido')}\n"
            f"Score de abuso: {dados['abuseConfidenceScore']}%\n"
            f"Total de reports: {dados['totalReports']}\n"
            f"ISP: {dados.get('isp', 'N/A')}\n"
            f"Último report: {dados.get('lastReportedAt', 'Nunca')}"
        )
    except httpx.RequestError as e:
        return f"Erro de conexão: {e}"


@tool
def verificar_hash_malwarebazaar(hash_value: str) -> str:
    """
    Consulta o MalwareBazaar para verificar se um hash é malware conhecido.
    Aceita MD5, SHA1 ou SHA256.
    """
    try:
        with httpx.Client(timeout=15.0) as client:
            response = client.post(
                "https://mb-api.abuse.ch/api/v1/",
                data={"query": "get_info", "hash": hash_value},
            )
            resultado = response.json()

        if resultado["query_status"] == "hash_not_found":
            return "Hash não encontrado no MalwareBazaar. (Não garante benignidade)"

        info = resultado["data"][0]
        return (
            f"⚠️  MALWARE CONFIRMADO\n"
            f"Nome: {info.get('file_name', 'N/A')}\n"
            f"Família: {info.get('signature', 'N/A')}\n"
            f"Tipo: {info.get('file_type', 'N/A')}\n"
            f"Tags: {', '.join(info.get('tags') or ['Nenhuma'])}\n"
            f"Primeira submissão: {info.get('first_seen', 'N/A')}"
        )
    except httpx.RequestError as e:
        return f"Erro de conexão: {e}"
