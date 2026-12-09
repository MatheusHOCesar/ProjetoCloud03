STATUS_VALIDOS = {"Aberto", "Em Andamento", "Resolvido"}


def normalizar_texto(texto: str) -> str:
    return " ".join(texto.strip().split())


def validar_chamado(dados: dict) -> tuple[bool, str | None]:
    if not isinstance(dados, dict):
        return False, "Dados invalidos"

    titulo = dados.get("titulo")
    descricao = dados.get("descricao")
    usuario_id = dados.get("usuario_id")

    if not isinstance(titulo, str) or len(normalizar_texto(titulo)) < 3:
        return False, "Titulo deve ter pelo menos 3 caracteres"

    if not isinstance(descricao, str) or len(normalizar_texto(descricao)) < 5:
        return False, "Descricao deve ter pelo menos 5 caracteres"

    if isinstance(usuario_id, bool) or not isinstance(usuario_id, int) or usuario_id <= 0:
        return False, "usuario_id invalido"

    return True, None


def validar_status(status: str) -> bool:
    return isinstance(status, str) and status in STATUS_VALIDOS