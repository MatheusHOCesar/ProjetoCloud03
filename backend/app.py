import os
import time
from flask import Flask, jsonify, request
import mysql.connector
from mysql.connector import Error
from validators import normalizar_texto, validar_chamado, validar_status

app = Flask(__name__)


def get_db_connection():
    try:
        conn = mysql.connector.connect(
            host=os.getenv("DB_HOST", "mysql-service"),
            port=int(os.getenv("DB_PORT", "3306")),
            database=os.getenv("DB_NAME", "helpdesk_db"),
            user=os.getenv("DB_USER", "user_api"),
            password=os.getenv("DB_PASSWORD", "j1j2m3"),
        )
        return conn
    except Error as e:
        print(f"Erro de banco: {e}")
        return None


def init_db(retries: int = 15, delay: int = 2) -> None:
    for attempt in range(retries):
        conn = get_db_connection()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    CREATE TABLE IF NOT EXISTS usuarios (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        nome VARCHAR(100) NOT NULL,
                        setor VARCHAR(100) NOT NULL
                    )
                    """
                )
                cursor.execute(
                    """
                    INSERT IGNORE INTO usuarios (id, nome, setor) VALUES
                    (1, 'Mike', 'Engenharia'),
                    (2, 'Ana', 'RH')
                    """
                )
                cursor.execute(
                    """
                    CREATE TABLE IF NOT EXISTS chamados (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        titulo VARCHAR(150) NOT NULL,
                        descricao TEXT NOT NULL,
                        usuario_id INT NOT NULL,
                        status VARCHAR(30) NOT NULL DEFAULT 'Aberto',
                        data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
                    )
                    """
                )
                conn.commit()
                cursor.close()
                conn.close()
                return
            except Error as e:
                print(f"Erro ao inicializar tabelas: {e}")
                conn.close()

        if attempt == retries - 1:
            raise RuntimeError("Nao foi possivel conectar ao MySQL.")
        time.sleep(delay)


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200


@app.route("/api/chamados", methods=["GET"])
def listar_chamados():
    conn = get_db_connection()
    if not conn:
        return jsonify({"erro": "Banco indisponivel"}), 500

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM chamados ORDER BY data_criacao DESC, id DESC")
        chamados = cursor.fetchall()
        return jsonify(chamados), 200
    finally:
        cursor.close()
        conn.close()


@app.route("/api/chamados", methods=["POST"])
def abrir_chamado():
    dados = request.get_json(silent=True)
    valido, erro = validar_chamado(dados)
    if not valido:
        return jsonify({"erro": erro}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({"erro": "Banco indisponivel"}), 500

    try:
        cursor = conn.cursor()
        query = "INSERT INTO chamados (titulo, descricao, usuario_id) VALUES (%s, %s, %s)"
        cursor.execute(
            query,
            (
                normalizar_texto(dados["titulo"]),
                normalizar_texto(dados["descricao"]),
                dados["usuario_id"],
            ),
        )
        conn.commit()
        return jsonify({"id": cursor.lastrowid, "mensagem": "Chamado aberto!"}), 201
    finally:
        cursor.close()
        conn.close()


@app.route("/api/chamados/<int:id>", methods=["PUT"])
def atualizar_status(id):
    dados = request.get_json(silent=True)
    if not dados or not validar_status(dados.get("status")):
        return jsonify({"erro": "Status invalido ou nao fornecido"}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({"erro": "Banco indisponivel"}), 500

    try:
        cursor = conn.cursor()
        query = "UPDATE chamados SET status = %s WHERE id = %s"
        cursor.execute(query, (dados["status"], id))
        conn.commit()
        if cursor.rowcount == 0:
            return jsonify({"erro": "Chamado nao encontrado"}), 404
        return jsonify({"mensagem": "Status atualizado!"}), 200
    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)