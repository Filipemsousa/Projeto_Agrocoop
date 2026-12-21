"""Persistência em SQLite: usuários, atendimentos, caderno de campo e compras."""
import csv
import hashlib
import hmac
import os
import re
import sqlite3
from contextlib import closing
from datetime import datetime

DB_PATH = "agrocoop.db"
CSV_ANTIGO = "logs_atendimento.csv"


def executar(sql, params=()):
    with closing(sqlite3.connect(DB_PATH)) as con, con:
        con.row_factory = sqlite3.Row
        return con.execute(sql, params).fetchall()


def iniciar():
    executar("""CREATE TABLE IF NOT EXISTS usuarios(
        email TEXT PRIMARY KEY, nome TEXT, perfil TEXT, salt BLOB, senha BLOB)""")
    executar("""CREATE TABLE IF NOT EXISTS atendimentos(
        id INTEGER PRIMARY KEY, data_hora TEXT, email TEXT,
        pergunta TEXT, resposta TEXT, modulo TEXT)""")
    executar("""CREATE TABLE IF NOT EXISTS caderno(
        id INTEGER PRIMARY KEY, email TEXT, data TEXT, talhao TEXT,
        cultura TEXT, atividade TEXT, custo REAL)""")
    executar("""CREATE TABLE IF NOT EXISTS compras(
        email TEXT, item TEXT, PRIMARY KEY(email, item))""")
    importar_csv()
    migrar_conversas()


def migrar_conversas():
    """Acrescenta conversa_id e junta o histórico antigo em uma conversa por usuário."""
    if any(c["name"] == "conversa_id" for c in executar("PRAGMA table_info(atendimentos)")):
        return
    executar("ALTER TABLE atendimentos ADD COLUMN conversa_id INTEGER")
    executar("UPDATE atendimentos SET conversa_id="
             "(SELECT MIN(a.id) FROM atendimentos a WHERE a.email=atendimentos.email)")


def listar_conversas(email):
    """Conversas do usuário, da mais recente para a mais antiga. O título é a primeira pergunta."""
    return executar(
        "SELECT c.conversa_id id, a.pergunta titulo FROM "
        "(SELECT conversa_id, MAX(id) ultima FROM atendimentos WHERE email=? GROUP BY conversa_id) c "
        "JOIN atendimentos a ON a.id=c.conversa_id ORDER BY c.ultima DESC", (email,))


def mensagens(email, conversa_id):
    return executar("SELECT pergunta, resposta FROM atendimentos WHERE email=? AND conversa_id=? ORDER BY id",
                    (email, conversa_id))


def apagar_conversas(email, conversa_id=None):
    """Apaga uma conversa do usuário ou, sem conversa_id, todas as dele."""
    if conversa_id is None:
        executar("DELETE FROM atendimentos WHERE email=?", (email,))
    else:
        executar("DELETE FROM atendimentos WHERE email=? AND conversa_id=?", (email, conversa_id))


def importar_csv():
    """Traz o histórico do protótipo uma única vez, com o banco ainda vazio."""
    if not os.path.exists(CSV_ANTIGO) or executar("SELECT 1 FROM atendimentos LIMIT 1"):
        return
    with open(CSV_ANTIGO, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            executar(
                "INSERT INTO atendimentos(data_hora,email,pergunta,resposta,modulo) VALUES(?,?,?,?,?)",
                (r["Data_Hora"], "importado", r["Pergunta"], r["Resposta"], r["Modulo_Consultado"]),
            )


def _hash(senha, salt):
    return hashlib.pbkdf2_hmac("sha256", senha.encode(), salt, 600_000)


def criar_usuario(nome, email, senha, perfil):
    salt = os.urandom(16)
    try:
        executar("INSERT INTO usuarios VALUES(?,?,?,?,?)",
                 (email, nome, perfil, salt, _hash(senha, salt)))
        return True
    except sqlite3.IntegrityError:
        return False


def autenticar(email, senha):
    linhas = executar("SELECT * FROM usuarios WHERE email=?", (email,))
    if linhas and hmac.compare_digest(linhas[0]["senha"], _hash(senha, linhas[0]["salt"])):
        u = linhas[0]
        return {"email": u["email"], "nome": u["nome"], "perfil": u["perfil"]}
    return None


def registrar_atendimento(email, pergunta, resposta, conversa_id=None):
    """Salva a troca e devolve o id da conversa (cria uma nova se conversa_id for None)."""
    citados = sorted(set(re.findall(r"PROC-AGRO-\d{2}", resposta)))
    with closing(sqlite3.connect(DB_PATH)) as con, con:
        novo = con.execute(
            "INSERT INTO atendimentos(data_hora,email,pergunta,resposta,modulo,conversa_id) VALUES(?,?,?,?,?,?)",
            (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), email, pergunta, resposta,
             ", ".join(citados) or "Fora de escopo / Geral", conversa_id),
        ).lastrowid
        if conversa_id is None:
            conversa_id = novo
            con.execute("UPDATE atendimentos SET conversa_id=? WHERE id=?", (novo, novo))
    return conversa_id
