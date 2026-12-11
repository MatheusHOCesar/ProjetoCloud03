import os
from playwright.sync_api import sync_playwright

FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:8080")


def test_01_e2e_abrir_chamado_pelo_navegador():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(FRONTEND_URL)

        page.fill("#titulo", "Erro no projetor da sala 12")
        page.fill("#descricao", "Projetor nao reconhece cabo HDMI")
        page.select_option("#usuario_id", "1")
        page.click("#formChamado button[type='submit']")

        page.wait_for_selector("#tabelaChamados tr:has-text('Erro no projetor da sala 12')")
        tabela_texto = page.locator("#tabelaChamados").inner_text()
        assert "Erro no projetor da sala 12" in tabela_texto
        assert "Projetor nao reconhece cabo HDMI" in tabela_texto
        browser.close()


def test_02_e2e_alterar_status_e_persistir_apos_reload():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(FRONTEND_URL)

        page.fill("#titulo", "Reset de senha do Canvas")
        page.fill("#descricao", "Conta bloqueada apos tentativas incorretas")
        page.select_option("#usuario_id", "2")
        page.click("#formChamado button[type='submit']")

        linha = page.locator("#tabelaChamados tr", has_text="Reset de senha do Canvas").first
        linha.wait_for()
        linha.locator("select").select_option("Resolvido")

        page.wait_for_timeout(500)
        page.reload()

        linha_recarregada = page.locator("#tabelaChamados tr", has_text="Reset de senha do Canvas").first
        linha_recarregada.wait_for()
        assert linha_recarregada.locator("select").input_value() == "Resolvido"
        browser.close()