"""
Tela de Histórico de Vendas e Clientes
"""
import tkinter as tk
from tkinter import ttk, messagebox
from views.tema import *
from views.widgets import *
from controllers.vendas_controller import listar_vendas, detalhe_venda, buscar_clientes, salvar_cliente
from datetime import datetime, timedelta


class TelaVendas(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG_BASE)
        self._construir()
        self._carregar_vendas()

    def _construir(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        # Header
        hdr = tk.Frame(self, bg=BG_PANEL, pady=PAD_SM)
        hdr.grid(row=0, column=0, sticky="ew")
        hdr.columnconfigure(3, weight=1)

        tk.Label(hdr, text="  🧾  HISTÓRICO DE VENDAS",
                 bg=BG_PANEL, fg=TEXT_PRIMARY, font=FONT_SUBTITLE).grid(row=0, column=0, sticky="w")

        tk.Label(hdr, text="De:", bg=BG_PANEL, fg=TEXT_SECONDARY,
                 font=FONT_SMALL).grid(row=0, column=1, padx=(PAD, 4))
        self._var_dt_ini = tk.StringVar(value=(datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d"))
        tk.Entry(hdr, textvariable=self._var_dt_ini, bg=BG_INPUT, fg=TEXT_PRIMARY,
                  insertbackground=ACCENT, relief="flat", bd=4, font=FONT_BODY, width=12
                  ).grid(row=0, column=2, padx=(0, PAD_SM))

        tk.Label(hdr, text="Até:", bg=BG_PANEL, fg=TEXT_SECONDARY,
                 font=FONT_SMALL).grid(row=0, column=3, padx=(0, 4), sticky="e")
        self._var_dt_fim = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        tk.Entry(hdr, textvariable=self._var_dt_fim, bg=BG_INPUT, fg=TEXT_PRIMARY,
                  insertbackground=ACCENT, relief="flat", bd=4, font=FONT_BODY, width=12
                  ).grid(row=0, column=4, padx=(0, PAD_SM))

        BotaoSecundario(hdr, "🔍 Filtrar", self._carregar_vendas).grid(row=0, column=5, padx=PAD_SM)
        BotaoSecundario(hdr, "Hoje", lambda: self._filtro_rapido(0)).grid(row=0, column=6, padx=2)
        BotaoSecundario(hdr, "7 dias", lambda: self._filtro_rapido(7)).grid(row=0, column=7, padx=2)
        BotaoSecundario(hdr, "30 dias", lambda: self._filtro_rapido(30)).grid(row=0, column=8, padx=(2, PAD_SM))

        # Tabela
        cols = ("Nº Fatura", "Data/Hora", "Cliente", "Itens", "Subtotal", "Desconto", "Total", "Pagamento", "Status")
        largs = [130, 140, 170, 50, 110, 90, 110, 150, 80]
        self._tabela = TabelaBase(self, cols, largs)
        self._tabela.grid(row=1, column=0, sticky="nsew", padx=PAD_SM, pady=PAD_SM)
        self._tabela.bind_duplo_clique(lambda e: self._ver_detalhe())

        # Rodapé
        rod = tk.Frame(self, bg=BG_PANEL, pady=4)
        rod.grid(row=2, column=0, sticky="ew")
        rod.columnconfigure(0, weight=1)

        self._lbl_resumo = tk.Label(rod, text="", bg=BG_PANEL,
                                     fg=TEXT_SECONDARY, font=FONT_SMALL)
        self._lbl_resumo.grid(row=0, column=0, sticky="w", padx=PAD)
        BotaoSecundario(rod, "👁 Ver detalhe", self._ver_detalhe).grid(row=0, column=1, padx=PAD_SM)

    def _filtro_rapido(self, dias):
        fim = datetime.now()
        ini = fim - timedelta(days=dias)
        self._var_dt_ini.set(ini.strftime("%Y-%m-%d"))
        self._var_dt_fim.set(fim.strftime("%Y-%m-%d"))
        self._carregar_vendas()

    def _carregar_vendas(self):
        ini = self._var_dt_ini.get()
        fim = self._var_dt_fim.get()
        vendas = listar_vendas(ini, fim, limite=500)
        self._vendas_cache = vendas
        self._tabela.limpar()

        total_acum = 0
        for v in vendas:
            self._tabela.inserir((
                v['numero'],
                v['criado_em'][:16],
                (v.get('cliente_nome') or 'Avulso')[:20],
                "—",
                fmt_kz(v['subtotal']),
                fmt_kz(v['desconto']),
                fmt_kz(v['total']),
                v['forma_pagamento'],
                v['status'],
            ))
            total_acum += v['total']

        self._lbl_resumo.config(
            text=f"{len(vendas)} venda(s)  |  Total: {fmt_kz(total_acum)}"
        )

    def _ver_detalhe(self):
        vals = self._tabela.selecionado()
        if not vals:
            messagebox.showinfo("Selecione", "Selecione uma venda.", parent=self)
            return
        numero = vals[0]
        venda = next((v for v in self._vendas_cache if v['numero'] == str(numero)), None)
        if not venda:
            return
        det = detalhe_venda(venda['id'])

        dlg = tk.Toplevel(self)
        dlg.title(f"Detalhe — {det['numero']}")
        dlg.configure(bg=BG_CARD)
        dlg.geometry("500x560")
        dlg.grab_set()

        tk.Label(dlg, text=f"Fatura {det['numero']}", bg=BG_CARD,
                 fg=ACCENT, font=FONT_SUBTITLE).pack(pady=PAD, padx=PAD, anchor="w")

        info = tk.Frame(dlg, bg=BG_CARD, padx=PAD)
        info.pack(fill="x")
        info.columnconfigure(1, weight=1)
        infos = [
            ("Data:", det['criado_em'][:16]),
            ("Cliente:", det.get('cliente_nome') or 'Avulso'),
            ("Operador:", det['operador']),
            ("Pagamento:", det['forma_pagamento']),
        ]
        for i, (lbl, val) in enumerate(infos):
            tk.Label(info, text=lbl, bg=BG_CARD, fg=TEXT_SECONDARY,
                     font=FONT_SMALL, anchor="e", width=12).grid(row=i, column=0, sticky="e", pady=2)
            tk.Label(info, text=val, bg=BG_CARD, fg=TEXT_PRIMARY,
                     font=FONT_SMALL).grid(row=i, column=1, sticky="w", padx=PAD_SM, pady=2)

        Separador(dlg).pack(fill="x", padx=PAD, pady=PAD_SM)

        cols = ("Produto", "Qtd", "P. Unit.", "Subtotal")
        t = TabelaBase(dlg, cols, [230, 60, 100, 100])
        t.pack(fill="both", expand=True, padx=PAD)

        for item in det['itens']:
            t.inserir((item['nome'][:35], fmt_qtd(item['quantidade']),
                        fmt_kz(item['preco_unitario']), fmt_kz(item['subtotal'])))

        Separador(dlg).pack(fill="x", padx=PAD, pady=PAD_SM)

        tot_frame = tk.Frame(dlg, bg=BG_CARD, padx=PAD)
        tot_frame.pack(fill="x")
        tot_frame.columnconfigure(0, weight=1)

        for lbl, val, grande in [
            ("Subtotal:", fmt_kz(det['subtotal']), False),
            ("Desconto:", fmt_kz(det['desconto']), False),
            ("TOTAL:", fmt_kz(det['total']), True),
            ("Recebido:", fmt_kz(det['valor_pago']), False),
            ("Troco:", fmt_kz(det['troco']), False),
        ]:
            f = tk.Frame(tot_frame, bg=BG_CARD)
            f.pack(fill="x", pady=1)
            font = FONT_KPI_SM if grande else FONT_SMALL
            cor = ACCENT if grande else TEXT_SECONDARY
            tk.Label(f, text=lbl, bg=BG_CARD, fg=TEXT_SECONDARY, font=FONT_SMALL).pack(side="left")
            tk.Label(f, text=val, bg=BG_CARD, fg=cor, font=font).pack(side="right")

        BotaoSecundario(dlg, "Fechar", dlg.destroy).pack(pady=PAD)


class TelaClientes(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG_BASE)
        self._construir()
        self._carregar_clientes()

    def _construir(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        hdr = tk.Frame(self, bg=BG_PANEL, pady=PAD_SM)
        hdr.grid(row=0, column=0, sticky="ew")
        hdr.columnconfigure(1, weight=1)

        tk.Label(hdr, text="  👥  CLIENTES", bg=BG_PANEL,
                 fg=TEXT_PRIMARY, font=FONT_SUBTITLE).grid(row=0, column=0, sticky="w")

        self._var_busca = tk.StringVar()
        self._var_busca.trace_add("write", lambda *_: self._carregar_clientes())
        ent = tk.Entry(hdr, textvariable=self._var_busca, bg=BG_INPUT, fg=TEXT_SECONDARY,
                        insertbackground=ACCENT, relief="flat", bd=4, font=FONT_BODY, width=30)
        ent.grid(row=0, column=1, padx=PAD)

        BotaoAcao(hdr, "＋ Novo Cliente", self._novo_cliente).grid(row=0, column=2, padx=PAD_SM)

        cols = ("Nome", "NIF", "Telefone", "Email", "Cadastro")
        largs = [220, 140, 120, 200, 120]
        self._tabela = TabelaBase(self, cols, largs)
        self._tabela.grid(row=1, column=0, sticky="nsew", padx=PAD_SM, pady=PAD_SM)
        self._tabela.bind_duplo_clique(lambda e: self._editar_cliente())

        rod = tk.Frame(self, bg=BG_PANEL, pady=4)
        rod.grid(row=2, column=0, sticky="ew")
        self._lbl_total = tk.Label(rod, text="", bg=BG_PANEL, fg=TEXT_SECONDARY, font=FONT_SMALL)
        self._lbl_total.pack(side="left", padx=PAD)
        BotaoSecundario(rod, "✏ Editar", self._editar_cliente).pack(side="right", padx=PAD_SM)

    def _carregar_clientes(self, *_):
        termo = self._var_busca.get() if hasattr(self, '_var_busca') else ""
        self._clientes_cache = buscar_clientes(termo)
        self._tabela.limpar()
        for c in self._clientes_cache:
            self._tabela.inserir((
                c['nome'], c.get('nif') or '-', c.get('telefone') or '-',
                c.get('email') or '-', (c.get('criado_em') or '')[:10]
            ))
        self._lbl_total.config(text=f"{len(self._clientes_cache)} cliente(s)")

    def _novo_cliente(self):
        self._form_cliente(None)

    def _editar_cliente(self):
        vals = self._tabela.selecionado()
        if not vals:
            messagebox.showinfo("Selecione", "Selecione um cliente.", parent=self)
            return
        nome = vals[0]
        c = next((x for x in self._clientes_cache if x['nome'] == str(nome)), None)
        if c:
            self._form_cliente(c)

    def _form_cliente(self, cliente):
        dlg = tk.Toplevel(self)
        dlg.title("Novo Cliente" if not cliente else "Editar Cliente")
        dlg.configure(bg=BG_CARD)
        dlg.geometry("420x360")
        dlg.grab_set()
        dlg.resizable(False, False)

        tk.Label(dlg, text="Dados do Cliente", bg=BG_CARD,
                 fg=ACCENT, font=FONT_SUBTITLE).pack(pady=PAD, padx=PAD, anchor="w")
        Separador(dlg).pack(fill="x", padx=PAD)

        form = tk.Frame(dlg, bg=BG_CARD, padx=PAD, pady=PAD)
        form.pack(fill="both", expand=True)
        form.columnconfigure(1, weight=1)
        campos = {}

        def campo(row, label, key, valor=""):
            tk.Label(form, text=label, bg=BG_CARD, fg=TEXT_SECONDARY,
                     font=FONT_SMALL, width=14, anchor="e").grid(row=row, column=0, sticky="e", pady=4)
            var = tk.StringVar(value=valor or "")
            ent = tk.Entry(form, textvariable=var, bg=BG_INPUT, fg=TEXT_PRIMARY,
                            insertbackground=ACCENT, relief="flat", bd=4, font=FONT_BODY)
            ent.grid(row=row, column=1, sticky="ew", pady=4, padx=(PAD_SM, 0))
            campos[key] = var

        campo(0, "Nome *:", "nome", cliente['nome'] if cliente else "")
        campo(1, "NIF:", "nif", cliente.get('nif', '') if cliente else "")
        campo(2, "Telefone:", "telefone", cliente.get('telefone', '') if cliente else "")
        campo(3, "Email:", "email", cliente.get('email', '') if cliente else "")
        campo(4, "Endereço:", "endereco", cliente.get('endereco', '') if cliente else "")

        def salvar():
            nome = campos['nome'].get().strip()
            if not nome:
                messagebox.showerror("Erro", "Nome é obrigatório.", parent=dlg)
                return
            dados = {k: v.get().strip() or None for k, v in campos.items()}
            dados['nome'] = nome
            try:
                salvar_cliente(dados, cliente['id'] if cliente else None)
                self._carregar_clientes()
                dlg.destroy()
            except Exception as e:
                messagebox.showerror("Erro", str(e), parent=dlg)

        btn_f = tk.Frame(dlg, bg=BG_CARD, pady=PAD)
        btn_f.pack(fill="x", padx=PAD)
        BotaoAcao(btn_f, "💾 Salvar", salvar).pack(side="right")
        BotaoSecundario(btn_f, "Cancelar", dlg.destroy).pack(side="right", padx=PAD_SM)
