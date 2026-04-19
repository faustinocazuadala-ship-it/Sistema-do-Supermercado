"""
Sistema de Faturamento de Supermercado
Janela principal — frameless, maximizada, barra de título customizada
"""
import tkinter as tk
from tkinter import messagebox
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.models import inicializar_banco
from views.tema import *
from views.widgets import aplicar_estilo_global, BotaoDanger, BotaoSecundario
from views.janela_base import JanelaBase
from controllers.auth_controller import sessao_atual, encerrar_sessao, tem_permissao
from datetime import datetime


class SistemaSuperMercado(JanelaBase):

    def __init__(self):
        # Barra de título usa a cor da sidebar para fundir visualmente
        super().__init__(titulo="Tiuler — Sistema de Faturamento",
                         cor_barra=BG_SIDEBAR)
        self.configure(bg=BG_BASE)
        self.minsize(1100, 660)

        aplicar_estilo_global(self)

        self._sessao       = sessao_atual()
        self._tela_atual   = None
        self._botoes_nav   = {}
        self._frames_telas = {}

        self._construir_layout()
        self._primeira_tela()
        self._verificar_alertas()

        # Abre sempre maximizado
        self.arrancar_maximizado()

    # ── Fechar com confirmação ────────────────────────────────────────

    def _fechar(self):
        if messagebox.askyesno("Sair", "Deseja encerrar a sessão e sair?",
                                parent=self):
            encerrar_sessao()
            self.destroy()

    # ── Layout ────────────────────────────────────────────────────────

    def _construir_layout(self):
        # Frame contentor que ocupa toda a área abaixo da barra de título
        self._contentor = tk.Frame(self, bg=BG_BASE)
        self._contentor.pack(fill="both", expand=True)
        self._contentor.columnconfigure(1, weight=1)
        self._contentor.rowconfigure(0, weight=1)

        sidebar = tk.Frame(self._contentor, bg=BG_SIDEBAR, width=220)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)
        self._construir_sidebar(sidebar)

        self._area_principal = tk.Frame(self._contentor, bg=BG_BASE)
        self._area_principal.grid(row=0, column=1, sticky="nsew")
        self._area_principal.columnconfigure(0, weight=1)
        self._area_principal.rowconfigure(0, weight=1)

    def _construir_sidebar(self, parent):
        parent.columnconfigure(0, weight=1)

        # Logo
        logo = tk.Frame(parent, bg=BG_SIDEBAR, pady=PAD_LG)
        logo.pack(fill="x")
        tk.Label(logo, text="◆", bg=BG_SIDEBAR, fg=ACCENT,
                 font=(FONT_FAMILY, 24, "bold")).pack()
        tk.Label(logo, text="Tiuler", bg=BG_SIDEBAR, fg=TEXT_PRIMARY,
                 font=(FONT_FAMILY, 16, "bold")).pack()
        tk.Label(logo, text="Sistema de Faturamento", bg=BG_SIDEBAR,
                 fg=TEXT_MUTED, font=FONT_TINY).pack()

        # Utilizador logado
        user_frame = tk.Frame(parent, bg=BG_CARD2, padx=PAD, pady=PAD_SM)
        user_frame.pack(fill="x", padx=PAD_SM, pady=(0, PAD_SM))
        user_frame.config(highlightbackground=BORDER, highlightthickness=1)

        cores_perfil = {"Admin": DANGER, "Gerente": WARNING, "Operador": INFO}
        cor_perfil   = cores_perfil.get(self._sessao.get("perfil", ""), TEXT_SECONDARY)

        tk.Label(user_frame, text=self._sessao.get("nome", "—"), bg=BG_CARD2,
                 fg=TEXT_PRIMARY, font=FONT_H3).pack(anchor="w")
        tk.Label(user_frame, text=self._sessao.get("perfil", "—"), bg=BG_CARD2,
                 fg=cor_perfil, font=FONT_TINY).pack(anchor="w")

        tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", padx=PAD, pady=(0, PAD_SM))

        # Menus filtrados por perfil
        todos_menus = [
            ("dashboard",    "📊", "Dashboard"),
            ("pdv",          "🛒", "PDV / Caixa"),
            ("produtos",     "📦", "Produtos"),
            ("vendas",       "🧾", "Vendas"),
            ("clientes",     "👥", "Clientes"),
            ("utilizadores", "🔐", "Utilizadores"),
        ]
        for key, icon, label in todos_menus:
            if not tem_permissao(key):
                continue
            btn = tk.Button(
                parent, text=f"  {icon}  {label}",
                command=lambda k=key: self._navegar(k),
                bg=BG_SIDEBAR, fg=TEXT_SECONDARY,
                activebackground=BG_HOVER, activeforeground=TEXT_PRIMARY,
                relief="flat", bd=0, font=FONT_BODY,
                anchor="w", padx=PAD, pady=10, cursor="hand2"
            )
            btn.pack(fill="x")
            btn.bind("<Enter>",
                     lambda e, b=btn: b.config(bg=BG_HOVER, fg=TEXT_PRIMARY)
                     if b != self._botoes_nav.get(self._tela_atual) else None)
            btn.bind("<Leave>",
                     lambda e, b=btn, k=key: b.config(
                         bg=BG_SELECTED if k == self._tela_atual else BG_SIDEBAR,
                         fg=TEXT_PRIMARY if k == self._tela_atual else TEXT_SECONDARY))
            self._botoes_nav[key] = btn

        # Spacer
        tk.Frame(parent, bg=BG_SIDEBAR).pack(fill="both", expand=True)
        tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", padx=PAD)

        # Alerta de estoque
        self._lbl_alerta = tk.Label(parent, text="", bg=BG_SIDEBAR,
                                     fg=DANGER, font=FONT_TINY, wraplength=190)
        self._lbl_alerta.pack(pady=4, padx=PAD_SM)

        # Relógio
        rodape = tk.Frame(parent, bg=BG_SIDEBAR, pady=PAD_SM)

        rodape.pack(fill="x")
        tk.Label(rodape, text="v1.0  ◆  Luanda, Angola",
                 bg=BG_SIDEBAR, fg=TEXT_MUTED, font=FONT_TINY).pack()
        self._lbl_relogio = tk.Label(rodape, text="", bg=BG_SIDEBAR,
                                      fg=TEXT_MUTED, font=FONT_TINY)
        self._lbl_relogio.pack()
        self._tick_relogio()

        BotaoSecundario(rodape, "🔑 Alterar Senha", self._alterar_senha_rapida).pack(
            fill="x", padx=PAD, pady=(4, 2))
        BotaoDanger(rodape, "↩  Sair do Sistema", self._fechar).pack(
            fill="x", padx=PAD, pady=(0, PAD))

    # ── Navegação ─────────────────────────────────────────────────────

    def _primeira_tela(self):
        if tem_permissao("dashboard"):
            self._navegar("dashboard")
        elif tem_permissao("pdv"):
            self._navegar("pdv")
        else:
            self._navegar("vendas")

    def _navegar(self, tela):
        if not tem_permissao(tela):
            messagebox.showwarning("Acesso negado",
                                   "O seu perfil não tem acesso a este módulo.",
                                   parent=self)
            return

        for key, btn in self._botoes_nav.items():
            btn.config(bg=BG_SELECTED if key == tela else BG_SIDEBAR,
                       fg=TEXT_PRIMARY if key == tela else TEXT_SECONDARY)

        if tela not in self._frames_telas:
            self._frames_telas[tela] = self._criar_tela(tela)

        if self._tela_atual and self._tela_atual in self._frames_telas:
            self._frames_telas[self._tela_atual].grid_remove()

        self._frames_telas[tela].grid(row=0, column=0, sticky="nsew")
        self._tela_atual = tela

        if tela == "dashboard":
            self._frames_telas[tela].atualizar()

    def _criar_tela(self, key):
        from views.tela_dashboard    import TelaDashboard
        from views.tela_pdv          import TelaPDV
        from views.tela_produtos     import TelaProdutos
        from views.tela_vendas       import TelaVendas, TelaClientes
        from views.tela_utilizadores import TelaUtilizadores

        mapa = {
            "dashboard":    TelaDashboard,
            "pdv":          TelaPDV,
            "produtos":     TelaProdutos,
            "vendas":       TelaVendas,
            "clientes":     TelaClientes,
            "utilizadores": TelaUtilizadores,
        }
        cls = mapa.get(key)
        return cls(self._area_principal) if cls else tk.Frame(self._area_principal, bg=BG_BASE)

    # ── Utilitários ───────────────────────────────────────────────────

    def _tick_relogio(self):
        self._lbl_relogio.config(text=datetime.now().strftime("%d/%m/%Y  %H:%M:%S"))
        self.after(1000, self._tick_relogio)

    def _verificar_alertas(self):
        from controllers.vendas_controller import produtos_estoque_baixo
        alertas = produtos_estoque_baixo()
        if alertas:
            self._lbl_alerta.config(
                text=f"⚠ {len(alertas)} produto(s) estoque baixo", fg=DANGER)
        else:
            self._lbl_alerta.config(text="✓ Estoque normalizado", fg=SUCCESS)
        self.after(60000, self._verificar_alertas)

    def _alterar_senha_rapida(self):
        from controllers.auth_controller import alterar_propria_senha
        from views.widgets import BotaoAcao, BotaoSecundario, Separador

        dlg = tk.Toplevel(self)
        dlg.title("Alterar Senha")
        dlg.configure(bg=BG_CARD)
        dlg.geometry("360x280")
        dlg.resizable(False, False)
        dlg.grab_set()

        tk.Label(dlg, text="Alterar Minha Senha", bg=BG_CARD,
                 fg=ACCENT, font=FONT_SUBTITLE).pack(pady=PAD, padx=PAD, anchor="w")
        Separador(dlg).pack(fill="x", padx=PAD)

        form = tk.Frame(dlg, bg=BG_CARD, padx=PAD, pady=PAD)
        form.pack(fill="both", expand=True)
        form.columnconfigure(1, weight=1)
        campos = {}

        for row, (label, key) in enumerate([
            ("Senha atual:", "atual"),
            ("Nova senha:", "nova"),
            ("Confirmar:", "confirmar"),
        ]):
            tk.Label(form, text=label, bg=BG_CARD, fg=TEXT_SECONDARY,
                     font=FONT_SMALL, width=14, anchor="e").grid(
                row=row, column=0, sticky="e", pady=6)
            var = tk.StringVar()
            tk.Entry(form, textvariable=var, show="●", bg=BG_INPUT,
                     fg=TEXT_PRIMARY, insertbackground=ACCENT,
                     relief="flat", bd=4, font=FONT_BODY).grid(
                row=row, column=1, sticky="ew", pady=6, padx=(PAD_SM, 0))
            campos[key] = var

        def confirmar():
            nova = campos["nova"].get()
            if nova != campos["confirmar"].get():
                messagebox.showerror("Erro", "As novas senhas não coincidem.", parent=dlg)
                return
            ok, msg = alterar_propria_senha(
                self._sessao["id"], campos["atual"].get(), nova)
            if ok:
                messagebox.showinfo("Sucesso", msg, parent=dlg)
                dlg.destroy()
            else:
                messagebox.showerror("Erro", msg, parent=dlg)

        btn_f = tk.Frame(dlg, bg=BG_CARD, pady=PAD)
        btn_f.pack(fill="x", padx=PAD)
        BotaoAcao(btn_f, "💾 Alterar", confirmar).pack(side="right")
        BotaoSecundario(btn_f, "Cancelar", dlg.destroy).pack(side="right", padx=PAD_SM)


# ── Ponto de entrada ──────────────────────────────────────────────────

if __name__ == "__main__":
    inicializar_banco()

    from views.tela_login import TelaLogin
    login = TelaLogin()
    login.mainloop()

    if login.login_bem_sucedido():
        app = SistemaSuperMercado()
        app.mainloop()
