"""Registro e leitura de logs do sistema."""

from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
PASTA_LOGS = BASE_DIR / "logs"
CAMINHO_LOG = PASTA_LOGS / "sistema.log"


def registrar_log(mensagem: str) -> None:
    PASTA_LOGS.mkdir(parents=True, exist_ok=True)
    data_hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with CAMINHO_LOG.open("a", encoding="utf-8") as arquivo:
        arquivo.write(f"[{data_hora}] {mensagem}\n")


def mostrar_logs() -> None:
    try:
        conteudo = CAMINHO_LOG.read_text(encoding="utf-8")
    except FileNotFoundError:
        print("Nenhum log encontrado.")
        return

    if not conteudo.strip():
        print("Nenhum log registrado ainda.")
        return

    print("\n===== LOGS DO SISTEMA =====")
    print(conteudo, end="" if conteudo.endswith("\n") else "\n")
