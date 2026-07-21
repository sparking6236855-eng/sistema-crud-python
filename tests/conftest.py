from pathlib import Path

import pytest

import banco
import logs.logs as modulo_logs


@pytest.fixture(autouse=True)
def ambiente_temporario(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    caminho_banco = tmp_path / "teste.db"
    pasta_logs = tmp_path / "logs"

    monkeypatch.setattr(banco, "CAMINHO_BANCO", caminho_banco)
    monkeypatch.setattr(modulo_logs, "PASTA_LOGS", pasta_logs)
    monkeypatch.setattr(modulo_logs, "CAMINHO_LOG", pasta_logs / "sistema.log")

    assert banco.criar_banco()
