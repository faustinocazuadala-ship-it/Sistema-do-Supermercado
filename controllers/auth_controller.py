"""
Controller de Autenticação e Gestão de Utilizadores
Perfis: Admin > Gerente > Operador
"""
from database.models import get_connection, hash_senha, verificar_senha
from datetime import datetime

# Permissões por perfil
PERMISSOES = {
    "Admin":    {"dashboard", "pdv", "produtos", "vendas", "clientes", "utilizadores"},
    "Gerente":  {"dashboard", "pdv", "produtos", "vendas", "clientes"},
    "Operador": {"pdv", "vendas"},
}

# Utilizador logado na sessão atual
_sessao = {
    "id": None,
    "nome": None,
    "username": None,
    "perfil": None,
}


# ── Sessão ────────────────────────────────────────────────────────────

def sessao_atual():
    return dict(_sessao)


def esta_logado():
    return _sessao["id"] is not None


def tem_permissao(modulo: str) -> bool:
    perfil = _sessao.get("perfil") or ""
    return modulo in PERMISSOES.get(perfil, set())


def encerrar_sessao():
    for k in _sessao:
        _sessao[k] = None


# ── Login ─────────────────────────────────────────────────────────────

def fazer_login(username: str, senha: str):
    """
    Retorna (True, dict_utilizador) em caso de sucesso,
    ou (False, mensagem_erro) em caso de falha.
    """
    if not username or not senha:
        return False, "Preencha o utilizador e a senha."

    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT * FROM utilizadores WHERE username = ?",
            (username.strip().lower(),)
        ).fetchone()

        agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if not row:
            _registar_log(conn, None, username, "LOGIN", "FALHA - utilizador não existe")
            conn.commit()
            return False, "Utilizador ou senha incorretos."

        if not row["ativo"]:
            _registar_log(conn, row["id"], username, "LOGIN", "FALHA - conta desativada")
            conn.commit()
            return False, "Esta conta está desativada.\nContacte o administrador."

        if not verificar_senha(senha, row["salt"], row["senha_hash"]):
            _registar_log(conn, row["id"], username, "LOGIN", "FALHA - senha incorreta")
            conn.commit()
            return False, "Utilizador ou senha incorretos."

        # Sucesso — atualiza sessão e último acesso
        conn.execute(
            "UPDATE utilizadores SET ultimo_acesso = ? WHERE id = ?",
            (agora, row["id"])
        )
        _registar_log(conn, row["id"], username, "LOGIN", "SUCESSO")
        conn.commit()

        _sessao["id"]       = row["id"]
        _sessao["nome"]     = row["nome"]
        _sessao["username"] = row["username"]
        _sessao["perfil"]   = row["perfil"]

        return True, dict(row)

    finally:
        conn.close()


def _registar_log(conn, uid, username, acao, resultado):
    conn.execute(
        "INSERT INTO log_acessos (utilizador_id, username, acao, resultado, criado_em) VALUES (?,?,?,?,?)",
        (uid, username, acao, resultado, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    )


# ── CRUD Utilizadores ─────────────────────────────────────────────────

def listar_utilizadores():
    conn = get_connection()
    rows = conn.execute(
        "SELECT id, nome, username, perfil, ativo, ultimo_acesso, criado_em FROM utilizadores ORDER BY nome"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def salvar_utilizador(dados: dict, uid=None):
    """Cria ou edita utilizador. Se senha vazia na edição, mantém a atual."""
    conn = get_connection()
    try:
        if uid:
            # Edição
            if dados.get("senha"):
                salt, senha_hash = hash_senha(dados["senha"])
                conn.execute(
                    "UPDATE utilizadores SET nome=?, username=?, salt=?, senha_hash=?, perfil=?, ativo=? WHERE id=?",
                    (dados["nome"], dados["username"].lower(), salt, senha_hash,
                     dados["perfil"], int(dados.get("ativo", 1)), uid)
                )
            else:
                conn.execute(
                    "UPDATE utilizadores SET nome=?, username=?, perfil=?, ativo=? WHERE id=?",
                    (dados["nome"], dados["username"].lower(),
                     dados["perfil"], int(dados.get("ativo", 1)), uid)
                )
        else:
            # Novo
            if not dados.get("senha"):
                raise ValueError("A senha é obrigatória para novo utilizador.")
            salt, senha_hash = hash_senha(dados["senha"])
            conn.execute(
                "INSERT INTO utilizadores (nome, username, salt, senha_hash, perfil) VALUES (?,?,?,?,?)",
                (dados["nome"], dados["username"].lower(), salt, senha_hash, dados["perfil"])
            )
        conn.commit()
    finally:
        conn.close()


def alterar_propria_senha(uid: int, senha_atual: str, nova_senha: str):
    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM utilizadores WHERE id=?", (uid,)).fetchone()
        if not row:
            return False, "Utilizador não encontrado."
        if not verificar_senha(senha_atual, row["salt"], row["senha_hash"]):
            return False, "Senha atual incorreta."
        if len(nova_senha) < 6:
            return False, "A nova senha deve ter pelo menos 6 caracteres."
        salt, senha_hash = hash_senha(nova_senha)
        conn.execute(
            "UPDATE utilizadores SET salt=?, senha_hash=? WHERE id=?",
            (salt, senha_hash, uid)
        )
        conn.commit()
        return True, "Senha alterada com sucesso."
    finally:
        conn.close()


def listar_log_acessos(limite=100):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM log_acessos ORDER BY criado_em DESC LIMIT ?", (limite,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]
