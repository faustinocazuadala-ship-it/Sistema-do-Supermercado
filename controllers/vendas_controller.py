"""
Controllers - Lógica de negócio do sistema de faturamento
"""
from database.models import get_connection
from datetime import datetime
import random
import string


# ──────────────────────────────────────────
# PRODUTOS
# ──────────────────────────────────────────

def buscar_produto_por_codigo(codigo):
    conn = get_connection()
    row = conn.execute(
        """SELECT p.*, c.nome as categoria_nome, c.cor as categoria_cor
           FROM produtos p LEFT JOIN categorias c ON p.categoria_id = c.id
           WHERE p.codigo = ? AND p.ativo = 1""",
        (codigo,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def buscar_produtos(termo="", categoria_id=None):
    conn = get_connection()
    q = """SELECT p.*, c.nome as categoria_nome, c.cor as categoria_cor
           FROM produtos p LEFT JOIN categorias c ON p.categoria_id = c.id
           WHERE p.ativo = 1"""
    params = []
    if termo:
        q += " AND (p.nome LIKE ? OR p.codigo LIKE ?)"
        params += [f"%{termo}%", f"%{termo}%"]
    if categoria_id:
        q += " AND p.categoria_id = ?"
        params.append(categoria_id)
    q += " ORDER BY p.nome"
    rows = conn.execute(q, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def salvar_produto(dados, produto_id=None):
    conn = get_connection()
    if produto_id:
        conn.execute("""
            UPDATE produtos SET codigo=?, nome=?, categoria_id=?, preco_compra=?,
            preco_venda=?, estoque=?, estoque_minimo=?, unidade=? WHERE id=?
        """, (dados['codigo'], dados['nome'], dados['categoria_id'],
              dados['preco_compra'], dados['preco_venda'], dados['estoque'],
              dados['estoque_minimo'], dados['unidade'], produto_id))
    else:
        conn.execute("""
            INSERT INTO produtos (codigo, nome, categoria_id, preco_compra, preco_venda, estoque, estoque_minimo, unidade)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (dados['codigo'], dados['nome'], dados['categoria_id'],
              dados['preco_compra'], dados['preco_venda'], dados['estoque'],
              dados['estoque_minimo'], dados['unidade']))
    conn.commit()
    conn.close()


def get_categorias():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM categorias ORDER BY nome").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def produtos_estoque_baixo():
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM produtos WHERE estoque <= estoque_minimo AND ativo=1 ORDER BY estoque"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ──────────────────────────────────────────
# CLIENTES
# ──────────────────────────────────────────

def buscar_clientes(termo=""):
    conn = get_connection()
    if termo:
        rows = conn.execute(
            "SELECT * FROM clientes WHERE nome LIKE ? OR nif LIKE ? OR telefone LIKE ? ORDER BY nome",
            (f"%{termo}%", f"%{termo}%", f"%{termo}%")
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM clientes ORDER BY nome").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def salvar_cliente(dados, cliente_id=None):
    conn = get_connection()
    if cliente_id:
        conn.execute("""
            UPDATE clientes SET nome=?, telefone=?, email=?, nif=?, endereco=? WHERE id=?
        """, (dados['nome'], dados.get('telefone'), dados.get('email'),
              dados.get('nif'), dados.get('endereco'), cliente_id))
    else:
        conn.execute("""
            INSERT INTO clientes (nome, telefone, email, nif, endereco)
            VALUES (?, ?, ?, ?, ?)
        """, (dados['nome'], dados.get('telefone'), dados.get('email'),
              dados.get('nif'), dados.get('endereco')))
    conn.commit()
    conn.close()


# ──────────────────────────────────────────
# VENDAS / FATURAMENTO
# ──────────────────────────────────────────

def gerar_numero_venda():
    hoje = datetime.now().strftime("%Y%m%d")
    sufixo = ''.join(random.choices(string.digits, k=4))
    return f"FAT-{hoje}-{sufixo}"


def registrar_venda(itens, cliente_id, forma_pagamento, valor_pago, desconto=0, operador="Caixa 01"):
    """Registra venda e baixa estoque. Retorna dict com dados da venda."""
    conn = get_connection()
    try:
        subtotal = sum(i['subtotal'] for i in itens)
        total = subtotal - desconto
        troco = max(0, valor_pago - total)
        numero = gerar_numero_venda()

        cursor = conn.execute("""
            INSERT INTO vendas (numero, cliente_id, operador, subtotal, desconto, total,
                                forma_pagamento, valor_pago, troco, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Concluída')
        """, (numero, cliente_id, operador, subtotal, desconto, total,
              forma_pagamento, valor_pago, troco))
        venda_id = cursor.lastrowid

        for item in itens:
            conn.execute("""
                INSERT INTO itens_venda (venda_id, produto_id, codigo, nome, quantidade, preco_unitario, subtotal)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (venda_id, item['produto_id'], item['codigo'], item['nome'],
                  item['quantidade'], item['preco_unitario'], item['subtotal']))
            conn.execute(
                "UPDATE produtos SET estoque = estoque - ? WHERE id = ?",
                (item['quantidade'], item['produto_id'])
            )

        conn.commit()
        return {
            'id': venda_id,
            'numero': numero,
            'subtotal': subtotal,
            'desconto': desconto,
            'total': total,
            'forma_pagamento': forma_pagamento,
            'valor_pago': valor_pago,
            'troco': troco,
            'itens': itens,
            'data': datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
            'operador': operador,
        }
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def listar_vendas(data_ini=None, data_fim=None, limite=100):
    conn = get_connection()
    q = """SELECT v.*, c.nome as cliente_nome
           FROM vendas v LEFT JOIN clientes c ON v.cliente_id = c.id
           WHERE 1=1"""
    params = []
    if data_ini:
        q += " AND date(v.criado_em) >= ?"
        params.append(data_ini)
    if data_fim:
        q += " AND date(v.criado_em) <= ?"
        params.append(data_fim)
    q += " ORDER BY v.criado_em DESC LIMIT ?"
    params.append(limite)
    rows = conn.execute(q, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def detalhe_venda(venda_id):
    conn = get_connection()
    venda = dict(conn.execute(
        "SELECT v.*, c.nome as cliente_nome FROM vendas v LEFT JOIN clientes c ON v.cliente_id=c.id WHERE v.id=?",
        (venda_id,)
    ).fetchone())
    itens = [dict(r) for r in conn.execute(
        "SELECT * FROM itens_venda WHERE venda_id=?", (venda_id,)
    ).fetchall()]
    conn.close()
    venda['itens'] = itens
    return venda


# ──────────────────────────────────────────
# DASHBOARD / RELATÓRIOS
# ──────────────────────────────────────────

def resumo_hoje():
    conn = get_connection()
    hoje = datetime.now().strftime("%Y-%m-%d")
    row = conn.execute("""
        SELECT COUNT(*) as qtd_vendas,
               COALESCE(SUM(total),0) as total_faturado,
               COALESCE(AVG(total),0) as ticket_medio
        FROM vendas WHERE date(criado_em)=? AND status='Concluída'
    """, (hoje,)).fetchone()

    formas = conn.execute("""
        SELECT forma_pagamento, COALESCE(SUM(total),0) as total
        FROM vendas WHERE date(criado_em)=? AND status='Concluída'
        GROUP BY forma_pagamento
    """, (hoje,)).fetchall()

    top_produtos = conn.execute("""
        SELECT iv.nome, SUM(iv.quantidade) as qtd, SUM(iv.subtotal) as total
        FROM itens_venda iv
        JOIN vendas v ON iv.venda_id = v.id
        WHERE date(v.criado_em)=? AND v.status='Concluída'
        GROUP BY iv.produto_id ORDER BY qtd DESC LIMIT 5
    """, (hoje,)).fetchall()

    vendas_hora = conn.execute("""
        SELECT strftime('%H', criado_em) as hora, COUNT(*) as qtd, COALESCE(SUM(total),0) as total
        FROM vendas WHERE date(criado_em)=? AND status='Concluída'
        GROUP BY hora ORDER BY hora
    """, (hoje,)).fetchall()

    conn.close()
    return {
        'qtd_vendas': row['qtd_vendas'],
        'total_faturado': row['total_faturado'],
        'ticket_medio': row['ticket_medio'],
        'formas_pagamento': [dict(f) for f in formas],
        'top_produtos': [dict(p) for p in top_produtos],
        'vendas_hora': [dict(h) for h in vendas_hora],
    }


def resumo_semana():
    conn = get_connection()
    rows = conn.execute("""
        SELECT date(criado_em) as dia,
               COUNT(*) as qtd,
               COALESCE(SUM(total),0) as total
        FROM vendas
        WHERE criado_em >= date('now','-6 days') AND status='Concluída'
        GROUP BY dia ORDER BY dia
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]
