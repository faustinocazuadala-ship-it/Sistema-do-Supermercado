"""
Tela do PDV — Ponto de Venda / Caixa
Interface principal de faturamento
"""
import tkinter as tk
from tkinter import ttk, messagebox
from views.tema import *
from views.widgets import *
from controllers.vendas_controller import (
    buscar_produto_por_codigo, buscar_produtos,
    registrar_venda, buscar_clientes, get_categorias
)


class TelaPDV(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG_BASE)
        self.itens_venda = []
        self.cliente_selecionado = None
        self._construir()
        self._atualizar_totais()

    # ── Layout ────────────────────────────────────────────────────────

    def _construir(self):
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        # Painel esquerdo — busca e lista de produtos
        esq = tk.Frame(self, bg=BG_PANEL, width=340)
        esq.grid(row=0, column=0, sticky="nsew", padx=(0, 1))
        esq.grid_propagate(False)
        self._painel_busca(esq)

        # Painel central — carrinho
        centro = tk.Frame(self, bg=BG_BASE)
        centro.grid(row=0, column=1, sticky="nsew", padx=1)
        centro.columnconfigure(0, weight=1)
        centro.rowconfigure(1, weight=1)
        self._painel_carrinho(centro)

        # Painel direito — pagamento
        dir_ = tk.Frame(self, bg=BG_PANEL, width=280)
        dir_.grid(row=0, column=2, sticky="nsew", padx=(1, 0))
        dir_.grid_propagate(False)
        self._painel_pagamento(dir_)

    # ── Painel busca ──────────────────────────────────────────────────

    def _painel_busca(self, parent):
        parent.rowconfigure(3, weight=1)
        parent.columnconfigure(0, weight=1)

        # Cabeçalho
        hdr = tk.Frame(parent, bg=BG_SIDEBAR, pady=PAD)
        hdr.grid(row=0, column=0, sticky="ew")
        tk.Label(hdr, text="BUSCAR PRODUTO", bg=BG_SIDEBAR,
                 fg=ACCENT, font=FONT_H3).pack(padx=PAD)

        # Campo código de barras
        bar_frame = tk.Frame(parent, bg=BG_PANEL, pady=8, padx=PAD)
        bar_frame.grid(row=1, column=0, sticky="ew")
        bar_frame.columnconfigure(0, weight=1)

        self._var_codigo = tk.StringVar()
        ent_cod = tk.Entry(bar_frame, textvariable=self._var_codigo,
                           bg=BG_INPUT, fg=TEXT_PRIMARY, insertbackground=ACCENT,
                           font=FONT_MONO_LG, relief="flat", bd=4,
                           selectbackground=ACCENT)
        ent_cod.grid(row=0, column=0, sticky="ew", padx=(0, PAD_SM))
        ent_cod.bind("<Return>", lambda e: self._adicionar_por_codigo())
        ent_cod.focus_set()

        BotaoAcao(bar_frame, "＋", self._adicionar_por_codigo, largura=3).grid(row=0, column=1)

        # Campo nome/pesquisa
        srch_frame = tk.Frame(parent, bg=BG_PANEL, padx=PAD, pady=4)
        srch_frame.grid(row=2, column=0, sticky="ew")
        srch_frame.columnconfigure(0, weight=1)

        self._var_busca = tk.StringVar()
        self._var_busca.trace_add("write", lambda *_: self._filtrar_produtos())
        ent_srch = tk.Entry(srch_frame, textvariable=self._var_busca,
                             bg=BG_INPUT, fg=TEXT_SECONDARY, insertbackground=ACCENT,
                             font=FONT_BODY, relief="flat", bd=4)
        ent_srch.grid(row=0, column=0, sticky="ew")
        tk.Label(srch_frame, text="🔍  Pesquisar por nome",
                 bg=BG_PANEL, fg=TEXT_MUTED, font=FONT_TINY).grid(row=1, column=0, sticky="w")

        # Lista de produtos
        lista_frame = tk.Frame(parent, bg=BG_PANEL)
        lista_frame.grid(row=3, column=0, sticky="nsew", padx=PAD, pady=(4, 0))
        lista_frame.rowconfigure(0, weight=1)
        lista_frame.columnconfigure(0, weight=1)

        vsb = ttk.Scrollbar(lista_frame, orient="vertical")
        self._lista_prod = tk.Listbox(
            lista_frame, bg=BG_CARD, fg=TEXT_PRIMARY,
            selectbackground=BG_SELECTED, selectforeground=TEXT_PRIMARY,
            activestyle="none", relief="flat", bd=0,
            font=FONT_BODY, yscrollcommand=vsb.set,
            highlightthickness=0
        )
        vsb.config(command=self._lista_prod.yview)
        self._lista_prod.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        self._lista_prod.bind("<Double-Button-1>", lambda e: self._adicionar_da_lista())
        self._lista_prod.bind("<Return>", lambda e: self._adicionar_da_lista())

        self._produtos_cache = []
        self._filtrar_produtos()

    # ── Painel carrinho ───────────────────────────────────────────────

    def _painel_carrinho(self, parent):
        # Header
        hdr = tk.Frame(parent, bg=BG_PANEL, pady=PAD_SM)
        hdr.grid(row=0, column=0, sticky="ew")
        hdr.columnconfigure(1, weight=1)

        tk.Label(hdr, text="  🛒  CARRINHO DE COMPRAS", bg=BG_PANEL,
                 fg=TEXT_PRIMARY, font=FONT_SUBTITLE).grid(row=0, column=0, sticky="w")

        # Cliente
        self._var_cliente_nome = tk.StringVar(value="Cliente Avulso")
        tk.Label(hdr, textvariable=self._var_cliente_nome,
                 bg=BG_PANEL, fg=ACCENT, font=FONT_SMALL).grid(row=0, column=1, padx=PAD, sticky="e")
        BotaoSecundario(hdr, "👤 Cliente", self._selecionar_cliente).grid(row=0, column=2, padx=(0, PAD_SM))
        BotaoSecundario(hdr, "🗑 Limpar", self._limpar_carrinho).grid(row=0, column=3, padx=(0, PAD_SM))

        # Tabela de itens
        cols = ("Cód.", "Produto", "Qtd", "P. Unit.", "Subtotal", "")
        largs = [80, 240, 60, 100, 110, 40]
        self._tabela_itens = TabelaBase(parent, cols, largs)
        self._tabela_itens.grid(row=1, column=0, sticky="nsew", padx=PAD_SM, pady=PAD_SM)
        self._tabela_itens.tree.bind("<Delete>", lambda e: self._remover_item())
        self._tabela_itens.tree.bind("<Double-Button-1>", lambda e: self._editar_quantidade())

        # Dica
        tk.Label(parent, text="  Enter = adicionar  |  Delete = remover item  |  Duplo clique = editar quantidade",
                 bg=BG_BASE, fg=TEXT_MUTED, font=FONT_TINY).grid(
            row=2, column=0, sticky="w", padx=PAD_SM, pady=(0, PAD_SM))

    # ── Painel pagamento ──────────────────────────────────────────────

    def _painel_pagamento(self, parent):
        parent.columnconfigure(0, weight=1)

        tk.Label(parent, text="RESUMO", bg=BG_PANEL, fg=ACCENT,
                 font=FONT_H3).pack(padx=PAD, pady=(PAD, 4), anchor="w")
        Separador(parent).pack(fill="x", padx=PAD)

        # KPIs
        kpi_frame = tk.Frame(parent, bg=BG_PANEL)
        kpi_frame.pack(fill="x", padx=PAD, pady=PAD_SM)
        kpi_frame.columnconfigure(1, weight=1)

        def linha_kpi(row, label, var, grande=False):
            font = FONT_KPI_SM if grande else FONT_BODY
            cor = ACCENT if grande else TEXT_SECONDARY
            tk.Label(kpi_frame, text=label, bg=BG_PANEL,
                     fg=TEXT_SECONDARY, font=FONT_SMALL).grid(row=row, column=0, sticky="w", pady=2)
            tk.Label(kpi_frame, textvariable=var, bg=BG_PANEL,
                     fg=cor, font=font).grid(row=row, column=1, sticky="e", pady=2)

        self._var_qtd_itens = tk.StringVar(value="0 itens")
        self._var_subtotal  = tk.StringVar(value="0,00 Kz")
        self._var_desconto  = tk.StringVar(value="0,00 Kz")
        self._var_total     = tk.StringVar(value="0,00 Kz")

        linha_kpi(0, "Itens:", self._var_qtd_itens)
        linha_kpi(1, "Subtotal:", self._var_subtotal)
        linha_kpi(2, "Desconto:", self._var_desconto)
        Separador(parent).pack(fill="x", padx=PAD)
        tk.Frame(parent, bg=BG_PANEL, height=4).pack()

        tk.Label(parent, text="TOTAL A PAGAR", bg=BG_PANEL,
                 fg=TEXT_SECONDARY, font=FONT_SMALL).pack(padx=PAD, anchor="w")
        tk.Label(parent, textvariable=self._var_total, bg=BG_PANEL,
                 fg=ACCENT, font=FONT_KPI).pack(padx=PAD, anchor="w", pady=(0, PAD))

        Separador(parent).pack(fill="x", padx=PAD)

        # Desconto
        desc_frame = tk.Frame(parent, bg=BG_PANEL)
        desc_frame.pack(fill="x", padx=PAD, pady=PAD_SM)
        desc_frame.columnconfigure(1, weight=1)
        tk.Label(desc_frame, text="Desconto (Kz):", bg=BG_PANEL,
                 fg=TEXT_SECONDARY, font=FONT_SMALL).grid(row=0, column=0, sticky="w")
        self._var_desc_input = tk.StringVar(value="0")
        ent_desc = tk.Entry(desc_frame, textvariable=self._var_desc_input,
                             bg=BG_INPUT, fg=TEXT_PRIMARY, insertbackground=ACCENT,
                             font=FONT_BODY, relief="flat", bd=4, width=10)
        ent_desc.grid(row=0, column=1, sticky="e")
        ent_desc.bind("<KeyRelease>", lambda e: self._atualizar_totais())

        # Forma de pagamento
        tk.Label(parent, text="Forma de Pagamento", bg=BG_PANEL,
                 fg=TEXT_SECONDARY, font=FONT_SMALL).pack(padx=PAD, anchor="w", pady=(PAD_SM, 2))

        self._var_forma = tk.StringVar(value="Dinheiro")
        formas = ["Dinheiro", "Multicaixa Express", "Transferência Bancária", "Crédito"]
        for forma in formas:
            tk.Radiobutton(
                parent, text=forma, variable=self._var_forma, value=forma,
                bg=BG_PANEL, fg=TEXT_PRIMARY, selectcolor=BG_CARD,
                activebackground=BG_PANEL, font=FONT_SMALL,
                command=self._toggle_troco
            ).pack(padx=PAD+4, anchor="w")

        Separador(parent).pack(fill="x", padx=PAD, pady=PAD_SM)

        # Valor pago / Troco
        pag_frame = tk.Frame(parent, bg=BG_PANEL)
        pag_frame.pack(fill="x", padx=PAD, pady=4)
        pag_frame.columnconfigure(1, weight=1)

        tk.Label(pag_frame, text="Valor recebido:", bg=BG_PANEL,
                 fg=TEXT_SECONDARY, font=FONT_SMALL).grid(row=0, column=0, sticky="w")
        self._var_pago = tk.StringVar(value="")
        self._ent_pago = tk.Entry(pag_frame, textvariable=self._var_pago,
                                   bg=BG_INPUT, fg=TEXT_PRIMARY, insertbackground=ACCENT,
                                   font=FONT_BODY, relief="flat", bd=4, width=12)
        self._ent_pago.grid(row=0, column=1, sticky="e")
        self._ent_pago.bind("<KeyRelease>", lambda e: self._calcular_troco())

        tk.Label(pag_frame, text="Troco:", bg=BG_PANEL,
                 fg=TEXT_SECONDARY, font=FONT_SMALL).grid(row=1, column=0, sticky="w", pady=4)
        self._var_troco = tk.StringVar(value="0,00 Kz")
        tk.Label(pag_frame, textvariable=self._var_troco, bg=BG_PANEL,
                 fg=SUCCESS, font=FONT_KPI_SM).grid(row=1, column=1, sticky="e")

        # Botão finalizar
        tk.Frame(parent, bg=BG_PANEL, height=PAD).pack()
        BotaoAcao(parent, "✔  FINALIZAR VENDA", self._finalizar_venda).pack(
            fill="x", padx=PAD, pady=4, ipady=8)
        BotaoDanger(parent, "✖  CANCELAR", self._limpar_carrinho).pack(
            fill="x", padx=PAD, pady=(0, PAD))

    # ── Lógica ────────────────────────────────────────────────────────

    def _filtrar_produtos(self, *_):
        termo = self._var_busca.get() if hasattr(self, '_var_busca') else ""
        self._produtos_cache = buscar_produtos(termo)
        self._lista_prod.delete(0, tk.END)
        for p in self._produtos_cache:
            linha = f"  {p['codigo'][:8]}  {p['nome'][:28]}  {fmt_kz(p['preco_venda'])}"
            self._lista_prod.insert(tk.END, linha)

    def _adicionar_por_codigo(self):
        codigo = self._var_codigo.get().strip()
        if not codigo:
            return
        prod = buscar_produto_por_codigo(codigo)
        if prod:
            self._adicionar_item(prod)
            self._var_codigo.set("")
        else:
            messagebox.showwarning("Produto não encontrado",
                                   f"Código '{codigo}' não localizado.", parent=self)

    def _adicionar_da_lista(self):
        idx = self._lista_prod.curselection()
        if not idx:
            return
        prod = self._produtos_cache[idx[0]]
        self._adicionar_item(prod)

    def _adicionar_item(self, prod):
        # Verifica se já existe no carrinho
        for item in self.itens_venda:
            if item['produto_id'] == prod['id']:
                item['quantidade'] += 1
                item['subtotal'] = item['quantidade'] * item['preco_unitario']
                self._redesenhar_carrinho()
                return

        if prod['estoque'] <= 0:
            messagebox.showwarning("Sem estoque",
                                   f"'{prod['nome']}' está sem estoque!", parent=self)
            return

        self.itens_venda.append({
            'produto_id': prod['id'],
            'codigo': prod['codigo'],
            'nome': prod['nome'],
            'quantidade': 1,
            'preco_unitario': prod['preco_venda'],
            'subtotal': prod['preco_venda'],
            'estoque': prod['estoque'],
        })
        self._redesenhar_carrinho()

    def _redesenhar_carrinho(self):
        self._tabela_itens.limpar()
        for item in self.itens_venda:
            self._tabela_itens.inserir((
                item['codigo'][:8],
                item['nome'][:32],
                fmt_qtd(item['quantidade']),
                fmt_kz(item['preco_unitario']),
                fmt_kz(item['subtotal']),
                "✕"
            ))
        self._atualizar_totais()

    def _remover_item(self):
        vals = self._tabela_itens.selecionado()
        if not vals:
            return
        cod = vals[0]
        self.itens_venda = [i for i in self.itens_venda if i['codigo'][:8] != str(cod)]
        self._redesenhar_carrinho()

    def _editar_quantidade(self):
        vals = self._tabela_itens.selecionado()
        if not vals:
            return
        cod = vals[0]
        item = next((i for i in self.itens_venda if i['codigo'][:8] == str(cod)), None)
        if not item:
            return

        dlg = tk.Toplevel(self)
        dlg.title("Editar Quantidade")
        dlg.configure(bg=BG_CARD)
        dlg.resizable(False, False)
        dlg.grab_set()
        dlg.geometry("300x160")

        tk.Label(dlg, text=item['nome'][:40], bg=BG_CARD,
                 fg=TEXT_PRIMARY, font=FONT_H3, wraplength=260).pack(pady=(PAD, 4), padx=PAD)
        tk.Label(dlg, text=f"Estoque disponível: {item['estoque']} {item.get('unidade','UN')}",
                 bg=BG_CARD, fg=TEXT_MUTED, font=FONT_SMALL).pack()

        var_qtd = tk.StringVar(value=str(item['quantidade']))
        ent = tk.Entry(dlg, textvariable=var_qtd, bg=BG_INPUT, fg=TEXT_PRIMARY,
                        insertbackground=ACCENT, font=FONT_SUBTITLE, relief="flat",
                        bd=4, justify="center", width=10)
        ent.pack(pady=PAD_SM)
        ent.select_range(0, tk.END)
        ent.focus_set()

        def confirmar():
            try:
                qtd = float(var_qtd.get().replace(",", "."))
                if qtd <= 0:
                    raise ValueError
                if qtd > item['estoque']:
                    messagebox.showwarning("Estoque insuficiente",
                                           f"Máximo: {item['estoque']}", parent=dlg)
                    return
                item['quantidade'] = qtd
                item['subtotal'] = round(qtd * item['preco_unitario'], 2)
                self._redesenhar_carrinho()
                dlg.destroy()
            except ValueError:
                messagebox.showerror("Erro", "Quantidade inválida.", parent=dlg)

        ent.bind("<Return>", lambda e: confirmar())
        BotaoAcao(dlg, "Confirmar", confirmar).pack(pady=4)

    def _limpar_carrinho(self):
        if self.itens_venda:
            if not messagebox.askyesno("Cancelar venda", "Limpar todos os itens?", parent=self):
                return
        self.itens_venda = []
        self.cliente_selecionado = None
        self._var_cliente_nome.set("Cliente Avulso")
        self._var_desc_input.set("0")
        self._var_pago.set("")
        self._redesenhar_carrinho()

    def _selecionar_cliente(self):
        clientes = buscar_clientes()
        dlg = tk.Toplevel(self)
        dlg.title("Selecionar Cliente")
        dlg.configure(bg=BG_CARD)
        dlg.geometry("480x400")
        dlg.grab_set()

        tk.Label(dlg, text="Selecionar Cliente", bg=BG_CARD,
                 fg=TEXT_PRIMARY, font=FONT_SUBTITLE).pack(pady=PAD, padx=PAD, anchor="w")

        var_srch = tk.StringVar()
        ent = tk.Entry(dlg, textvariable=var_srch, bg=BG_INPUT, fg=TEXT_PRIMARY,
                        insertbackground=ACCENT, relief="flat", bd=4, font=FONT_BODY)
        ent.pack(fill="x", padx=PAD, pady=(0, PAD_SM))

        lb_frame = tk.Frame(dlg, bg=BG_CARD)
        lb_frame.pack(fill="both", expand=True, padx=PAD)
        vsb = ttk.Scrollbar(lb_frame)
        lb = tk.Listbox(lb_frame, bg=BG_CARD2, fg=TEXT_PRIMARY,
                         selectbackground=BG_SELECTED, relief="flat",
                         font=FONT_BODY, yscrollcommand=vsb.set,
                         highlightthickness=0, activestyle="none")
        vsb.config(command=lb.yview)
        lb.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        clientes_filtrados = [clientes]

        def filtrar(*_):
            termo = var_srch.get()
            clientes_filtrados[0] = buscar_clientes(termo) if termo else clientes
            lb.delete(0, tk.END)
            for c in clientes_filtrados[0]:
                lb.insert(tk.END, f"  {c['nome']}  {c.get('nif') or ''}")

        var_srch.trace_add("write", filtrar)
        filtrar()

        def confirmar():
            idx = lb.curselection()
            if idx:
                c = clientes_filtrados[0][idx[0]]
                self.cliente_selecionado = c
                self._var_cliente_nome.set(f"👤 {c['nome']}")
                dlg.destroy()

        lb.bind("<Double-Button-1>", lambda e: confirmar())
        BotaoAcao(dlg, "Selecionar", confirmar).pack(pady=PAD)

    def _atualizar_totais(self):
        subtotal = sum(i['subtotal'] for i in self.itens_venda)
        try:
            desconto = float(self._var_desc_input.get().replace(",", ".") or 0)
        except ValueError:
            desconto = 0
        total = max(0, subtotal - desconto)
        qtd = sum(i['quantidade'] for i in self.itens_venda)

        self._var_qtd_itens.set(f"{fmt_qtd(qtd)} {'item' if qtd == 1 else 'itens'}")
        self._var_subtotal.set(fmt_kz(subtotal))
        self._var_desconto.set(fmt_kz(desconto))
        self._var_total.set(fmt_kz(total))
        self._calcular_troco()

    def _toggle_troco(self):
        forma = self._var_forma.get()
        state = "normal" if forma == "Dinheiro" else "disabled"
        self._ent_pago.config(state=state)
        self._calcular_troco()

    def _calcular_troco(self):
        try:
            total_str = self._var_total.get().replace(".", "").replace(",", ".").replace(" Kz", "")
            total = float(total_str)
        except:
            total = 0
        try:
            pago = float(self._var_pago.get().replace(",", ".") or 0)
        except:
            pago = 0
        troco = max(0, pago - total)
        self._var_troco.set(fmt_kz(troco))

    def _finalizar_venda(self):
        if not self.itens_venda:
            messagebox.showwarning("Carrinho vazio",
                                   "Adicione produtos antes de finalizar.", parent=self)
            return

        try:
            total_str = self._var_total.get().replace(".", "").replace(",", ".").replace(" Kz", "")
            total = float(total_str)
            desconto = float(self._var_desc_input.get().replace(",", ".") or 0)
        except:
            total = 0; desconto = 0

        forma = self._var_forma.get()
        if forma == "Dinheiro":
            try:
                pago = float(self._var_pago.get().replace(",", ".") or 0)
            except:
                pago = 0
            if pago < total:
                messagebox.showwarning("Valor insuficiente",
                                       f"Recebido {fmt_kz(pago)} é menor que o total {fmt_kz(total)}.",
                                       parent=self)
                return
        else:
            pago = total

        cliente_id = self.cliente_selecionado['id'] if self.cliente_selecionado else 1

        try:
            venda = registrar_venda(
                itens=self.itens_venda,
                cliente_id=cliente_id,
                forma_pagamento=forma,
                valor_pago=pago,
                desconto=desconto
            )
            self._mostrar_comprovante(venda)
            self._limpar_apos_venda()
        except Exception as e:
            messagebox.showerror("Erro", f"Falha ao registar venda:\n{e}", parent=self)

    def _limpar_apos_venda(self):
        self.itens_venda = []
        self.cliente_selecionado = None
        self._var_cliente_nome.set("Cliente Avulso")
        self._var_desc_input.set("0")
        self._var_pago.set("")
        self._redesenhar_carrinho()

    def _mostrar_comprovante(self, venda):
        dlg = tk.Toplevel(self)
        dlg.title("Comprovante de Venda")
        dlg.configure(bg=BG_CARD)
        dlg.resizable(False, False)
        dlg.grab_set()
        dlg.geometry("400x580")

        txt = tk.Text(dlg, bg=BG_BASE, fg=TEXT_PRIMARY, font=FONT_MONO,
                       relief="flat", bd=0, padx=PAD, pady=PAD, wrap="none")
        txt.pack(fill="both", expand=True, padx=PAD, pady=PAD)

        sep = "─" * 42
        linhas = [
            "           SUPERMERCADO TIULER",
            "        Sistema de Faturamento v1.0",
            sep,
            f"  Fatura Nº: {venda['numero']}",
            f"  Data:      {venda['data']}",
            f"  Operador:  {venda['operador']}",
            sep,
            f"  {'PRODUTO':<22} {'QTD':>4} {'TOTAL':>10}",
            sep,
        ]
        for item in venda['itens']:
            linhas.append(f"  {item['nome'][:22]:<22} {fmt_qtd(item['quantidade']):>4} {fmt_kz(item['subtotal']):>10}")

        linhas += [
            sep,
            f"  {'SUBTOTAL':<28} {fmt_kz(venda['subtotal']):>10}",
            f"  {'DESCONTO':<28} {fmt_kz(venda['desconto']):>10}",
            sep,
            f"  {'TOTAL':<28} {fmt_kz(venda['total']):>10}",
            sep,
            f"  Pagamento: {venda['forma_pagamento']}",
            f"  Recebido:  {fmt_kz(venda['valor_pago'])}",
            f"  Troco:     {fmt_kz(venda['troco'])}",
            sep,
            "",
            "      OBRIGADO PELA SUA PREFERÊNCIA!",
            "          Volte sempre  ◆",
        ]

        for linha in linhas:
            txt.insert(tk.END, linha + "\n")

        # Destacar total
        txt.tag_configure("total", foreground=ACCENT, font=FONT_MONO_LG)
        start = float(txt.index(f"1.0 + {len(linhas)-8}l"))
        txt.config(state="disabled")

        BotaoAcao(dlg, "✔  Nova Venda", dlg.destroy).pack(pady=PAD, padx=PAD, fill="x")
