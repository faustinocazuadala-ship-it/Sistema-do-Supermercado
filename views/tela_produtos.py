"""
Tela de Gestão de Produtos e Estoque
"""
import tkinter as tk
from tkinter import ttk, messagebox
from views.tema import *
from views.widgets import *
from controllers.vendas_controller import (
    buscar_produtos, salvar_produto, get_categorias, produtos_estoque_baixo
)


class TelaProdutos(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG_BASE)
        self._categorias = get_categorias()
        self._construir()
        self._carregar_produtos()

    def _construir(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        # Header
        hdr = tk.Frame(self, bg=BG_PANEL, pady=PAD_SM)
        hdr.grid(row=0, column=0, sticky="ew", padx=0)
        hdr.columnconfigure(1, weight=1)

        tk.Label(hdr, text="  📦  PRODUTOS E ESTOQUE",
                 bg=BG_PANEL, fg=TEXT_PRIMARY, font=FONT_SUBTITLE).grid(row=0, column=0, sticky="w")

        search_frame = tk.Frame(hdr, bg=BG_PANEL)
        search_frame.grid(row=0, column=1, padx=PAD)
        self._var_busca = tk.StringVar()
        self._var_busca.trace_add("write", lambda *_: self._carregar_produtos())
        ent = tk.Entry(search_frame, textvariable=self._var_busca, bg=BG_INPUT,
                        fg=TEXT_SECONDARY, insertbackground=ACCENT, relief="flat",
                        bd=4, font=FONT_BODY, width=30)
        ent.pack(side="left")
        tk.Label(search_frame, text="  🔍", bg=BG_PANEL, fg=TEXT_MUTED).pack(side="left")

        # Filtro categoria
        self._var_cat = tk.StringVar(value="Todas")
        cats = ["Todas"] + [c['nome'] for c in self._categorias]
        cb = ttk.Combobox(hdr, textvariable=self._var_cat, values=cats,
                           state="readonly", width=18, font=FONT_BODY)
        cb.grid(row=0, column=2, padx=PAD_SM)
        cb.bind("<<ComboboxSelected>>", lambda e: self._carregar_produtos())

        BotaoAcao(hdr, "＋ Novo Produto", self._novo_produto).grid(row=0, column=3, padx=PAD_SM)
        BotaoSecundario(hdr, "⚠ Estoque Baixo", self._mostrar_alerta_estoque).grid(row=0, column=4, padx=(0, PAD_SM))

        # Tabela
        cols = ("Código", "Nome", "Categoria", "P. Venda", "Estoque", "Unid.", "Mín.", "Status")
        largs = [100, 250, 120, 100, 80, 60, 60, 80]
        self._tabela = TabelaBase(self, cols, largs)
        self._tabela.grid(row=1, column=0, sticky="nsew", padx=PAD_SM, pady=PAD_SM)
        self._tabela.bind_duplo_clique(lambda e: self._editar_produto())

        # Rodapé
        rod = tk.Frame(self, bg=BG_PANEL, pady=4)
        rod.grid(row=2, column=0, sticky="ew")
        self._lbl_total = tk.Label(rod, text="", bg=BG_PANEL,
                                    fg=TEXT_SECONDARY, font=FONT_SMALL)
        self._lbl_total.pack(side="left", padx=PAD)
        BotaoSecundario(rod, "✏ Editar", self._editar_produto).pack(side="right", padx=PAD_SM)

    def _carregar_produtos(self, *_):
        termo = self._var_busca.get() if hasattr(self, '_var_busca') else ""
        cat_nome = self._var_cat.get() if hasattr(self, '_var_cat') else "Todas"
        cat_id = None
        if cat_nome != "Todas":
            cat_id = next((c['id'] for c in self._categorias if c['nome'] == cat_nome), None)

        prods = buscar_produtos(termo, cat_id)
        self._tabela.limpar()
        self._prods_cache = prods

        for p in prods:
            status = "OK"
            tag = None
            if p['estoque'] == 0:
                status = "Sem estoque"
                tag = "alert"
            elif p['estoque'] <= p['estoque_minimo']:
                status = "⚠ Baixo"
                tag = "alert"
            else:
                tag = None

            self._tabela.inserir((
                p['codigo'],
                p['nome'],
                p.get('categoria_nome', '-'),
                fmt_kz(p['preco_venda']),
                fmt_qtd(p['estoque']),
                p.get('unidade', 'UN'),
                str(p['estoque_minimo']),
                status,
            ), tag)

        self._lbl_total.config(text=f"{len(prods)} produto(s) encontrado(s)")

    def _novo_produto(self):
        self._form_produto(None)

    def _editar_produto(self):
        vals = self._tabela.selecionado()
        if not vals:
            messagebox.showinfo("Selecione", "Selecione um produto para editar.", parent=self)
            return
        cod = vals[0]
        prod = next((p for p in self._prods_cache if p['codigo'] == str(cod)), None)
        if prod:
            self._form_produto(prod)

    def _form_produto(self, prod):
        dlg = tk.Toplevel(self)
        dlg.title("Novo Produto" if not prod else "Editar Produto")
        dlg.configure(bg=BG_CARD)
        dlg.grab_set()
        dlg.geometry("480x500")
        dlg.resizable(False, False)

        tk.Label(dlg, text="Novo Produto" if not prod else "Editar Produto",
                 bg=BG_CARD, fg=ACCENT, font=FONT_SUBTITLE).pack(pady=PAD, padx=PAD, anchor="w")
        Separador(dlg).pack(fill="x", padx=PAD)

        form = tk.Frame(dlg, bg=BG_CARD, padx=PAD, pady=PAD)
        form.pack(fill="both", expand=True)
        form.columnconfigure(1, weight=1)

        campos = {}

        def campo(row, label, key, valor=""):
            tk.Label(form, text=label, bg=BG_CARD, fg=TEXT_SECONDARY, font=FONT_SMALL,
                     anchor="e", width=16).grid(row=row, column=0, sticky="e", pady=4)
            var = tk.StringVar(value=valor)
            ent = tk.Entry(form, textvariable=var, bg=BG_INPUT, fg=TEXT_PRIMARY,
                            insertbackground=ACCENT, relief="flat", bd=4, font=FONT_BODY)
            ent.grid(row=row, column=1, sticky="ew", pady=4, padx=(PAD_SM, 0))
            campos[key] = var
            return var

        campo(0, "Código de barras:", "codigo", prod['codigo'] if prod else "")
        campo(1, "Nome do produto:", "nome", prod['nome'] if prod else "")

        # Categoria
        tk.Label(form, text="Categoria:", bg=BG_CARD, fg=TEXT_SECONDARY, font=FONT_SMALL,
                 anchor="e", width=16).grid(row=2, column=0, sticky="e", pady=4)
        var_cat = tk.StringVar(value=prod.get('categoria_nome', self._categorias[0]['nome']) if prod else self._categorias[0]['nome'])
        cb = ttk.Combobox(form, textvariable=var_cat,
                           values=[c['nome'] for c in self._categorias],
                           state="readonly", font=FONT_BODY)
        cb.grid(row=2, column=1, sticky="ew", pady=4, padx=(PAD_SM, 0))

        campo(3, "Preço de compra:", "preco_compra", str(prod['preco_compra']) if prod else "0")
        campo(4, "Preço de venda:", "preco_venda", str(prod['preco_venda']) if prod else "0")
        campo(5, "Estoque atual:", "estoque", str(prod['estoque']) if prod else "0")
        campo(6, "Estoque mínimo:", "estoque_minimo", str(prod['estoque_minimo']) if prod else "5")

        tk.Label(form, text="Unidade:", bg=BG_CARD, fg=TEXT_SECONDARY, font=FONT_SMALL,
                 anchor="e", width=16).grid(row=7, column=0, sticky="e", pady=4)
        var_unid = tk.StringVar(value=prod.get('unidade', 'UN') if prod else 'UN')
        ttk.Combobox(form, textvariable=var_unid, values=["UN", "KG", "LT", "MT", "CX"],
                      state="readonly", font=FONT_BODY, width=8
                      ).grid(row=7, column=1, sticky="w", pady=4, padx=(PAD_SM, 0))

        def salvar():
            try:
                cat_id = next(c['id'] for c in self._categorias if c['nome'] == var_cat.get())
                dados = {
                    'codigo': campos['codigo'].get().strip(),
                    'nome': campos['nome'].get().strip(),
                    'categoria_id': cat_id,
                    'preco_compra': float(campos['preco_compra'].get().replace(",", ".") or 0),
                    'preco_venda': float(campos['preco_venda'].get().replace(",", ".") or 0),
                    'estoque': int(campos['estoque'].get() or 0),
                    'estoque_minimo': int(campos['estoque_minimo'].get() or 5),
                    'unidade': var_unid.get(),
                }
                if not dados['codigo'] or not dados['nome']:
                    messagebox.showerror("Erro", "Código e nome são obrigatórios.", parent=dlg)
                    return
                salvar_produto(dados, prod['id'] if prod else None)
                self._carregar_produtos()
                dlg.destroy()
            except Exception as e:
                messagebox.showerror("Erro", str(e), parent=dlg)

        btn_frame = tk.Frame(dlg, bg=BG_CARD, pady=PAD)
        btn_frame.pack(fill="x", padx=PAD)
        BotaoAcao(btn_frame, "💾  Salvar", salvar).pack(side="right")
        BotaoSecundario(btn_frame, "Cancelar", dlg.destroy).pack(side="right", padx=PAD_SM)

    def _mostrar_alerta_estoque(self):
        prods = produtos_estoque_baixo()
        dlg = tk.Toplevel(self)
        dlg.title("Alertas de Estoque")
        dlg.configure(bg=BG_CARD)
        dlg.geometry("520x400")
        dlg.grab_set()

        tk.Label(dlg, text=f"⚠  {len(prods)} produto(s) com estoque baixo ou zerado",
                 bg=BG_CARD, fg=DANGER, font=FONT_SUBTITLE).pack(pady=PAD, padx=PAD, anchor="w")

        cols = ("Código", "Nome", "Estoque Atual", "Mínimo")
        t = TabelaBase(dlg, cols, [90, 250, 110, 80])
        t.pack(fill="both", expand=True, padx=PAD, pady=(0, PAD))

        for p in prods:
            t.inserir((p['codigo'], p['nome'], fmt_qtd(p['estoque']), str(p['estoque_minimo'])),
                       tag="alert")

        BotaoSecundario(dlg, "Fechar", dlg.destroy).pack(pady=PAD)
