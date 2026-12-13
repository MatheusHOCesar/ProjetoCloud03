import os
import requests

BASE_URL = os.getenv("API_BASE_URL", "http://localhost:5000")


def test_01_post_e_get_chamado_persiste_no_mysql():
    payload = {
        "titulo": "Falha no servidor DHCP",
        "descricao": "Maquinas do lab 04 sem IP automatico",
        "usuario_id": 1,
    }
    post_res = requests.post(f"{BASE_URL}/api/chamados", json=payload, timeout=5)
    assert post_res.status_code == 201
    chamado_id = post_res.json()["id"]

    get_res = requests.get(f"{BASE_URL}/api/chamados", timeout=5)
    assert get_res.status_code == 200
    chamados = get_res.json()
    assert any(
        c["id"] == chamado_id and c["titulo"] == payload["titulo"] and c["status"] == "Aberto"
        for c in chamados
    )


def test_02_put_atualiza_status_do_chamado_no_mysql():
    post_res = requests.post(
        f"{BASE_URL}/api/chamados",
        json={"titulo": "Troca de teclado", "descricao": "Tecla Enter quebrada", "usuario_id": 2},
        timeout=5,
    )
    chamado_id = post_res.json()["id"]

    put_res = requests.put(
        f"{BASE_URL}/api/chamados/{chamado_id}",
        json={"status": "Resolvido"},
        timeout=5,
    )
    assert put_res.status_code == 200

    get_res = requests.get(f"{BASE_URL}/api/chamados", timeout=5)
    chamado = next(c for c in get_res.json() if c["id"] == chamado_id)
    assert chamado["status"] == "Resolvido"


def test_03_validacao_de_erros_400_e_404_na_api():
    bad_post = requests.post(
        f"{BASE_URL}/api/chamados",
        json={"titulo": "A", "descricao": "B"},
        timeout=5,
    )
    assert bad_post.status_code == 400

    not_found_put = requests.put(
        f"{BASE_URL}/api/chamados/999999",
        json={"status": "Resolvido"},
        timeout=5,
    )
    assert not_found_put.status_code == 404