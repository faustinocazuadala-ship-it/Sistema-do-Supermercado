"""
Tela de Gestão de Utilizadores — acesso exclusivo Admin
Inclui: listar, criar, editar, ativar/desativar, log de acessos, alterar senha própria
"""
import tkinter as tk
from tkinter import ttk, messagebox
from views.tema import *
from views.widgets import *
from controllers.auth_controller import (
    listar_utilizadores, salvar_utilizador,
    sessao_atual, alterar_propria_senha, listar_log_acessos
)


class TelaUtilizadores(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG_BASE)
        self._sessao = sessao_atual()
        self._construir()
        self._carregar()

    def _construir(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        # ── Header ────────────────────────────────────────────────
        hdr = tk.Frame(self, bg=BG_PANEL, pady=PAD_SM)
        hdr.grid(row=0, column=0, sticky="ew")
        hdr.columnconfigure(1, weight=1)

        tk.Label(hdr, text="  🔐  UTILIZADORES E ACESSOS",
                 bg=BG_PANEL, fg=TEXT_PRIMARY, font=FONT_SUBTITLE).grid(row=0, column=0, sticky="w")

        btn_f = tk.Frame(hdr, bg=BG_PANEL)
        btn_f.grid(row=0, column=2, padx=PAD_SM)

        BotaoAcao(btn_f, "＋ Novo Utilizador", self._novo).pack(side="left", padx=4)
        BotaoSecundario(btn_f, "🔑 Alterar Minha Senha", self._alterar_propria_senha).pack(side="left", padx=4)
        BotaoSecundario(btn_f, "📋 Log de Acessos", self._ver_log).pack(side="left", padx=4)

        # ── Tabela ────────────────────────────────────────────────
        cols   = ("Nome Completo", "Utilizador", "Perfil", "Estado", "Último Acesso", "Criado em")
        largs  = [200, 120, 100, 80, 150, 130]
        self._tabela = TabelaBase(self, cols, largs)
        self._tabela.grid(row=1, column=0, sticky="nsew", padx=PAD_SM, pady=PAD_SM)
        self._tabela.bind_duplo_clique(lambda e: self._editar())

        # ── Rodapé ────────────────────────────────────────────────
        rod = tk.Frame(self, bg=BG_PANEL, pady=4)
        rod.grid(row=2, column=0, sticky="ew")
        self._lbl_total = tk.Label(rod, text="", bg=BG_PANEL,
                                    fg=TEXT_SECONDARY, font=FONT_SMALL)
        self._lbl_total.pack(side="left", padx=PAD)

        BotaoSecundario(rod, "✏ Editar", self._editar).pack(side="right", padx=4)
        BotaoDanger(rod, "⊘ Ativar/Desativar", self._toggle_ativo).pack(side="right", padx=4)

    # ── Dados ─────────────────────────────────────────────────────

    def _carregar(self):
        self._users = listar_utilizadores()
        self._tabela.limpar()
        for u in self._users:
            ativo = "✔ Ativo" if u["ativo"] else "✖ Inativo"
            tag = None if u["ativo"] else "alert"
            acesso = (u.get("ultimo_acesso") or "—")[:16]
            self._tabela.inserir((
                u["nome"], u["username"], u["perfil"],
                ativo, acesso, (u.get("criado_em") or "")[:10]
            ), tag)
        self._lbl_total.config(text=f"{len(self._users)} utilizador(es) registado(s)")

    def _selecionado(self):
        vals = self._tabela.selecionado()
        if not vals:
            return None
        username = vals[1]
        return next((u for u in self._users if u["username"] == str(username)), None)

    # ── Formulário ────────────────────────────────────────────────

    def _novo(self):
        self._form(None)

    def _editar(self):
        u = self._selecionado()
        if not u:
            messagebox.showinfo("Selecione", "Selecione um utilizador para editar.", parent=self)
            return
        self._form(u)

    def _form(self, user):
        dlg = tk.Toplevel(self)
        dlg.title("Novo Utilizador" if not user else f"Editar — {user['username']}")
        dlg.configure(bg=BG_CARD)
        dlg.geometry("440x420")
        dlg.resizable(False, False)
        dlg.grab_set()

        tk.Label(dlg, text="Dados do Utilizador", bg=BG_CARD,
                 fg=ACCENT, font=FONT_SUBTITLE).pack(pady=PAD, padx=PAD, anchor="w")
        Separador(dlg).pack(fill="x", padx=PAD)

        form = tk.Frame(dlg, bg=BG_CARD, padx=PAD, pady=PAD)
        form.pack(fill="both", expand=True)
        form.columnconfigure(1, weight=1)
        campos = {}

        def linha(row, label, key, valor="", senha=False):
            tk.Label(form, text=label, bg=BG_CARD, fg=TEXT_SECONDARY,
                     font=FONT_SMALL, width=16, anchor="e").grid(row=row, column=0, sticky="e", pady=5)
            var = tk.StringVar(value=valor or "")
            kw  = dict(show="●") if senha else {}
            ent = tk.Entry(form, textvariable=var, bg=BG_INPUT, fg=TEXT_PRIMARY,
                            insertbackground=ACCENT, relief="flat", bd=4, font=FONT_BODY, **kw)
            ent.grid(row=row, column=1, sticky="ew", pady=5, padx=(PAD_SM, 0))
            campos[key] = var

        linha(0, "Nome completo *:", "nome",     user["nome"]     if user else "")
        linha(1, "Utilizador *:",    "username", user["username"] if user else "")

        if user:
            linha(2, "Nova senha:", "senha", "", senha=True)
            tk.Label(form, text="(deixe vazio para manter a atual)",
                     bg=BG_CARD, fg=TEXT_MUTED, font=FONT_TINY).grid(
                row=3, column=1, sticky="w", padx=(PAD_SM, 0))
        else:
            linha(2, "Senha *:", "senha", "", senha=True)
            linha(3, "Confirmar senha *:", "senha2", "", senha=True)

        # Perfil
        tk.Label(form, text="Perfil *:", bg=BG_CARD, fg=TEXT_SECONDARY,
                 font=FONT_SMALL, width=16, anchor="e").grid(row=4, column=0, sticky="e", pady=5)
        var_perfil = tk.StringVar(value=user["perfil"] if user else "Operador")
        ttk.Combobox(form, textvariable=var_perfil,
                     values=["Admin", "Gerente", "Operador"],
                     state="readonly", font=FONT_BODY
                     ).grid(row=4, column=1, sticky="ew", pady=5, padx=(PAD_SM, 0))

        # Ativo
        var_ativo = tk.BooleanVar(value=bool(user["ativo"]) if user else True)
        tk.Checkbutton(form, text="Conta ativa", variable=var_ativo,
                       bg=BG_CARD, fg=TEXT_PRIMARY, selectcolor=BG_CARD,
                       activebackground=BG_CARD, font=FONT_SMALL
                       ).grid(row=5, column=1, sticky="w", padx=(PAD_SM, 0), pady=4)

        def salvar():
            nome     = campos["nome"].get().strip()
            username = campos["username"].get().strip()
            senha    = campos["senha"].get()

            if not nome or not username:
                messagebox.showerror("Erro", "Nome e utilizador são obrigatórios.", parent=dlg)
                return

            if not user and not senha:
                messagebox.showerror("Erro", "A senha é obrigatória.", parent=dlg)
                return

            if not user:
                senha2 = campos.get("senha2", tk.StringVar()).get()
                if senha != senha2:
                    messagebox.showerror("Erro", "As senhas não coincidem.", parent=dlg)
                    return
                if len(senha) < 6:
                    messagebox.showerror("Erro", "A senha deve ter pelo menos 6 caracteres.", parent=dlg)
                    return

            try:
                salvar_utilizador({
                    "nome": nome, "username": username,
                    "senha": senha, "perfil": var_perfil.get(),
                    "ativo": var_ativo.get(),
                }, user["id"] if user else None)
                self._carregar()
                dlg.destroy()
            except Exception as e:
                messagebox.showerror("Erro", str(e), parent=dlg)

        btn_f = tk.Frame(dlg, bg=BG_CARD, pady=PAD)
        btn_f.pack(fill="x", padx=PAD)
        BotaoAcao(btn_f, "💾 Salvar", salvar).pack(side="right")
        BotaoSecundario(btn_f, "Cancelar", dlg.destroy).pack(side="right", padx=PAD_SM)

    def _toggle_ativo(self):
        u = self._selecionado()
        if not u:
            messagebox.showinfo("Selecione", "Selecione um utilizador.", parent=self)
            return
        if u["username"] == self._sessao["username"]:
            messagebox.showwarning("Atenção", "Não pode desativar a sua própria conta.", parent=self)
            return
        novo_estado = not u["ativo"]
        acao = "ativar" if novo_estado else "desativar"
        if not messagebox.askyesno("Confirmar", f"Deseja {acao} o utilizador '{u['nome']}'?", parent=self):
            return
        salvar_utilizador({
            "nome": u["nome"], "username": u["username"],
            "senha": "", "perfil": u["perfil"], "ativo": novo_estado,
        }, u["id"])
        self._carregar()

    # ── Alterar senha própria ─────────────────────────────────────

    def _alterar_propria_senha(self):
        dlg = tk.Toplevel(self)
        dlg.title("Alterar Minha Senha")
        dlg.configure(bg=BG_CARD)
        dlg.geometry("360x280")
        dlg.resizable(False, False)
        dlg.grab_set()

        tk.Label(dlg, text="Alterar Senha", bg=BG_CARD,
                 fg=ACCENT, font=FONT_SUBTITLE).pack(pady=PAD, padx=PAD, anchor="w")
        Separador(dlg).pack(fill="x", padx=PAD)

        form = tk.Frame(dlg, bg=BG_CARD, padx=PAD, pady=PAD)
        form.pack(fill="both", expand=True)
        form.columnconfigure(1, weight=1)

        campos = {}
        for row, (label, key) in enumerate([
            ("Senha atual:",   "atual"),
            ("Nova senha:",    "nova"),
            ("Confirmar:",     "confirmar"),
        ]):
            tk.Label(form, text=label, bg=BG_CARD, fg=TEXT_SECONDARY,
                     font=FONT_SMALL, width=14, anchor="e").grid(row=row, column=0, sticky="e", pady=6)
            var = tk.StringVar()
            tk.Entry(form, textvariable=var, show="●", bg=BG_INPUT, fg=TEXT_PRIMARY,
                     insertbackground=ACCENT, relief="flat", bd=4, font=FONT_BODY
                     ).grid(row=row, column=1, sticky="ew", pady=6, padx=(PAD_SM, 0))
            campos[key] = var

        def confirmar():
            atual    = campos["atual"].get()
            nova     = campos["nova"].get()
            confirmar_ = campos["confirmar"].get()
            if nova != confirmar_:
                messagebox.showerror("Erro", "As novas senhas não coincidem.", parent=dlg)
                return
            ok, msg = alterar_propria_senha(self._sessao["id"], atual, nova)
            if ok:
                messagebox.showinfo("Sucesso", msg, parent=dlg)
                dlg.destroy()
            else:
                messagebox.showerror("Erro", msg, parent=dlg)

        btn_f = tk.Frame(dlg, bg=BG_CARD, pady=PAD)
        btn_f.pack(fill="x", padx=PAD)
        BotaoAcao(btn_f, "💾 Alterar Senha", confirmar).pack(side="right")
        BotaoSecundario(btn_f, "Cancelar", dlg.destroy).pack(side="right", padx=PAD_SM)

    # ── Log de acessos ────────────────────────────────────────────

    def _ver_log(self):
        logs = listar_log_acessos(200)
        dlg = tk.Toplevel(self)
        dlg.title("Log de Acessos")
        dlg.configure(bg=BG_CARD)
        dlg.geometry("620x460")
        dlg.grab_set()

        tk.Label(dlg, text="📋  Histórico de Acessos", bg=BG_CARD,
                 fg=ACCENT, font=FONT_SUBTITLE).pack(pady=PAD, padx=PAD, anchor="w")

        cols  = ("Data/Hora", "Utilizador", "Ação", "Resultado")
        largs = [140, 120, 80, 240]
        t = TabelaBase(dlg, cols, largs)
        t.pack(fill="both", expand=True, padx=PAD, pady=(0, PAD))

        for lg in logs:
            tag = "success" if "SUCESSO" in (lg.get("resultado") or "") else "alert"
            t.inserir((
                (lg.get("criado_em") or "")[:16],
                lg.get("username") or "—",
                lg.get("acao") or "—",
                lg.get("resultado") or "—",
            ), tag)

        BotaoSecundario(dlg, "Fechar", dlg.destroy).pack(pady=(0, PAD))
