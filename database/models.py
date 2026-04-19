"""
Modelos do banco de dados - Sistema de Faturamento
"""
import sqlite3
import os
import hashlib
import secrets
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "supermercado.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn


def hash_senha(senha: str, salt: str = None):
    """Gera hash seguro usando PBKDF2-HMAC-SHA256 (sem dependências externas)."""
    if salt is None:
        salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", senha.encode("utf-8"), salt.encode("utf-8"), 260000)
    return salt, dk.hex()


def verificar_senha(senha: str, salt: str, hash_armazenado: str) -> bool:
    _, dk = hash_senha(senha, salt)
    return dk == hash_armazenado


def inicializar_banco():
    conn = get_connection()
    c = conn.cursor()

    c.executescript("""
        CREATE TABLE IF NOT EXISTS utilizadores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            username TEXT NOT NULL UNIQUE,
            salt TEXT NOT NULL,
            senha_hash TEXT NOT NULL,
            perfil TEXT NOT NULL DEFAULT 'Operador',
            ativo INTEGER DEFAULT 1,
            ultimo_acesso TEXT,
            criado_em TEXT DEFAULT (datetime('now','localtime'))
        );

        CREATE TABLE IF NOT EXISTS log_acessos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            utilizador_id INTEGER REFERENCES utilizadores(id),
            username TEXT,
            acao TEXT,
            resultado TEXT,
            ip TEXT,
            criado_em TEXT DEFAULT (datetime('now','localtime'))
        );

        CREATE TABLE IF NOT EXISTS categorias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL UNIQUE,
            cor TEXT DEFAULT '#4A90D9'
        );

        CREATE TABLE IF NOT EXISTS produtos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT NOT NULL UNIQUE,
            nome TEXT NOT NULL,
            categoria_id INTEGER REFERENCES categorias(id),
            preco_compra REAL NOT NULL DEFAULT 0,
            preco_venda REAL NOT NULL DEFAULT 0,
            estoque INTEGER NOT NULL DEFAULT 0,
            estoque_minimo INTEGER NOT NULL DEFAULT 5,
            unidade TEXT DEFAULT 'UN',
            ativo INTEGER DEFAULT 1,
            criado_em TEXT DEFAULT (datetime('now','localtime'))
        );

        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            telefone TEXT,
            email TEXT,
            nif TEXT UNIQUE,
            endereco TEXT,
            criado_em TEXT DEFAULT (datetime('now','localtime'))
        );

        CREATE TABLE IF NOT EXISTS vendas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            numero TEXT NOT NULL UNIQUE,
            cliente_id INTEGER REFERENCES clientes(id),
            operador TEXT DEFAULT 'Caixa 01',
            subtotal REAL NOT NULL DEFAULT 0,
            desconto REAL NOT NULL DEFAULT 0,
            total REAL NOT NULL DEFAULT 0,
            forma_pagamento TEXT DEFAULT 'Dinheiro',
            valor_pago REAL DEFAULT 0,
            troco REAL DEFAULT 0,
            status TEXT DEFAULT 'Concluída',
            criado_em TEXT DEFAULT (datetime('now','localtime'))
        );

        CREATE TABLE IF NOT EXISTS itens_venda (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            venda_id INTEGER NOT NULL REFERENCES vendas(id) ON DELETE CASCADE,
            produto_id INTEGER NOT NULL REFERENCES produtos(id),
            codigo TEXT NOT NULL,
            nome TEXT NOT NULL,
            quantidade REAL NOT NULL,
            preco_unitario REAL NOT NULL,
            subtotal REAL NOT NULL
        );

        CREATE TABLE IF NOT EXISTS caixa (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT NOT NULL,
            abertura REAL DEFAULT 0,
            total_vendas REAL DEFAULT 0,
            total_dinheiro REAL DEFAULT 0,
            total_multicaixa REAL DEFAULT 0,
            total_transferencia REAL DEFAULT 0,
            status TEXT DEFAULT 'Aberto',
            operador TEXT DEFAULT 'Caixa 01'
        );
    """)

    # ── Utilizadores padrão ─────────────────────────────────────────
    c.execute("SELECT COUNT(*) FROM utilizadores")
    if c.fetchone()[0] == 0:
        usuarios_padrao = [
            ("Administrador",  "admin",    "admin123",   "Admin"),
            ("Gerente Geral",  "gerente",  "gerente123", "Gerente"),
            ("Operador Caixa", "caixa",    "caixa123",   "Operador"),
        ]
        for nome, username, senha, perfil in usuarios_padrao:
            salt, senha_hash = hash_senha(senha)
            c.execute(
                "INSERT INTO utilizadores (nome, username, salt, senha_hash, perfil) VALUES (?,?,?,?,?)",
                (nome, username, salt, senha_hash, perfil)
            )

    # ── Categorias ──────────────────────────────────────────────────
    c.execute("SELECT COUNT(*) FROM categorias")
    if c.fetchone()[0] == 0:
        cats = [
            ("Bebidas", "#2196F3"),
            ("Mercearia", "#4CAF50"),
            ("Laticínios", "#FF9800"),
            ("Higiene", "#9C27B0"),
            ("Limpeza", "#00BCD4"),
            ("Carnes", "#F44336"),
            ("Padaria", "#795548"),
            ("Frutas e Legumes", "#8BC34A"),
        ]
        c.executemany("INSERT INTO categorias (nome, cor) VALUES (?, ?)", cats)

    # ── Produtos ────────────────────────────────────────────────────
    c.execute("SELECT COUNT(*) FROM produtos")
    if c.fetchone()[0] == 0:
        prods = [
            ("7891000315507", "Coca-Cola 2L", 1, 180, 350, 48, 10, "UN"),
            ("7891000100400", "Água Mineral 1,5L", 1, 60, 120, 120, 20, "UN"),
            ("7891910000197", "Cerveja Cuca 340ml", 1, 150, 300, 200, 30, "UN"),
            ("7891000244608", "Sumo de Laranja 1L", 1, 220, 420, 60, 10, "UN"),
            ("7891910010028", "Arroz 5kg", 2, 450, 850, 80, 15, "KG"),
            ("7891152505069", "Feijão Preto 1kg", 2, 200, 380, 60, 10, "KG"),
            ("7896005800027", "Óleo de Soja 900ml", 2, 280, 520, 40, 8, "UN"),
            ("7896036090046", "Açúcar 1kg", 2, 150, 280, 100, 20, "KG"),
            ("7896336403619", "Farinha de Trigo 1kg", 2, 130, 250, 70, 10, "KG"),
            ("7891000053508", "Leite Integral 1L", 3, 120, 220, 150, 25, "UN"),
            ("7896261301017", "Iogurte Natural 170g", 3, 80, 150, 60, 12, "UN"),
            ("7896261304018", "Queijo Prato 200g", 3, 350, 650, 30, 8, "UN"),
            ("7891234567890", "Manteiga 200g", 3, 280, 520, 40, 8, "UN"),
            ("7896036092026", "Sabonete Dove 90g", 4, 90, 170, 80, 15, "UN"),
            ("7891010247981", "Shampoo Seda 350ml", 4, 220, 420, 40, 8, "UN"),
            ("7891010035626", "Pasta de Dente 90g", 4, 130, 250, 60, 12, "UN"),
            ("7896025801017", "Detergente Ypê 500ml", 5, 80, 150, 100, 20, "UN"),
            ("7896025819012", "Sabão em Pó Omo 1kg", 5, 350, 650, 50, 10, "KG"),
            ("7891152301019", "Frango Inteiro kg", 6, 380, 720, 30, 8, "KG"),
            ("7891152301026", "Carne Bovina kg", 6, 650, 1200, 20, 5, "KG"),
        ]
        c.executemany(
            "INSERT INTO produtos (codigo, nome, categoria_id, preco_compra, preco_venda, estoque, estoque_minimo, unidade) VALUES (?,?,?,?,?,?,?,?)",
            prods
        )

    # ── Clientes ────────────────────────────────────────────────────
    c.execute("SELECT COUNT(*) FROM clientes")
    if c.fetchone()[0] == 0:
        clientes = [
            ("Cliente Avulso", None, None, None, None),
            ("João Baptista Silva", "923456789", "joao@email.com", "001234567LA056", "Rua da Missão, 45 - Luanda"),
            ("Maria Fernanda Costa", "912345678", "maria@email.com", "009876543LA034", "Av. Lenin, 123 - Luanda"),
            ("António José Neto", "934567890", "antonio@email.com", "005678901LA012", "Rua Amilcar Cabral, 67 - Luanda"),
        ]
        c.executemany(
            "INSERT INTO clientes (nome, telefone, email, nif, endereco) VALUES (?,?,?,?,?)",
            clientes
        )

    conn.commit()
    conn.close()
