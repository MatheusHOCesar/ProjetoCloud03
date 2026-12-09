import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))

from app import app
from validators import normalizar_texto, validar_chamado, validar_status


def test_01_normalizar_texto_remove_espacos_extras():
    assert normalizar_texto("   Internet   caindo   ") == "Internet caindo"


def test_02_validar_chamado_aceita_payload_valido():
    ok, err = validar_chamado(
        {"titulo": "Internet caindo", "descricao": "Wi-Fi desconecta toda hora", "usuario_id": 1}
    )
    assert ok is True
    assert err is None


def test_03_validar_chamado_rejeita_titulo_curto():
    ok, err = validar_chamado(
        {"titulo": "PC", "descricao": "Computador nao liga", "usuario_id": 1}
    )
    assert ok is False
    assert "Titulo" in err


def test_04_validar_chamado_rejeita_descricao_curta():
    ok, err = validar_chamado(
        {"titulo": "Sem som", "descricao": "oi", "usuario_id": 2}
    )
    assert ok is False
    assert "Descricao" in err


def test_05_validar_chamado_rejeita_usuario_invalido():
    ok, err = validar_chamado(
        {"titulo": "Mouse quebrado", "descricao": "Botao esquerdo travado", "usuario_id": 0}
    )
    assert ok is False
    assert "usuario_id" in err


def test_06_validar_status_aceita_apenas_opcoes_do_sistema():
    assert validar_status("Aberto") is True
    assert validar_status("Em Andamento") is True
    assert validar_status("Resolvido") is True
    assert validar_status("Cancelado") is False


def test_07_endpoint_health_retorna_200():
    client = app.test_client()
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.get_json() == {"status": "ok"}