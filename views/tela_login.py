"""
Tela de Login — janela frameless, mesma cor do fundo, sempre centrada.
"""
import tkinter as tk
from views.tema import *
from views.janela_base import JanelaBase
from controllers.auth_controller import fazer_login
from datetime import datetime


class TelaLogin(JanelaBase):
    """Janela de autenticação sem barra nativa do SO."""

    def __init__(self):
        super().__init__(titulo="Tiuler — Autenticação", cor_barra=BG_BASE)
        self.configure(bg=BG_BASE)
        self._login_ok = False
        self._construir()
        self.centrar(440, 600)
        self.bind("<Return>", lambda e: self._tentar_login())

    # ── Conteúdo ──────────────────────────────────────────────────────

    def _construir(self):
        # Faixa de destaque âmbar
        tk.Frame(self, bg=ACCENT, height=4).pack(fill="x")

        # Logo
        logo = tk.Frame(self, bg=BG_BASE, pady=28)
        logo.pack(fill="x")
        tk.Label(logo, text="◆", bg=BG_BASE, fg=ACCENT,
                 font=(FONT_FAMILY, 38, "bold")).pack()
        tk.Label(logo, text="Tiuler", bg=BG_BASE, fg=TEXT_PRIMARY,
                 font=(FONT_FAMILY, 20, "bold")).pack(pady=(2, 0))
        tk.Label(logo, text="Sistema de Faturamento", bg=BG_BASE,
                 fg=TEXT_MUTED, font=FONT_SMALL).pack()

        # Card formulário
        card = tk.Frame(self, bg=BG_CARD, padx=36, pady=26)
        card.pack(fill="x", padx=30)
        card.config(highlightbackground=BORDER, highlightthickness=1)

        tk.Label(card, text="Entrar na sua conta", bg=BG_CARD,
                 fg=TEXT_PRIMARY, font=FONT_SUBTITLE).pack(anchor="w", pady=(0, 18))

        # Campo utilizador
        tk.Label(card, text="Utilizador", bg=BG_CARD,
                 fg=TEXT_SECONDARY, font=FONT_SMALL).pack(anchor="w")
        self._var_user = tk.StringVar()
        self._ent_user = tk.Entry(
            card, textvariable=self._var_user,
            bg=BG_INPUT, fg=TEXT_PRIMARY, insertbackground=ACCENT,
            font=FONT_BODY, relief="flat", bd=0
        )
        self._ent_user.pack(fill="x", pady=(4, 12), ipady=9)
        self._ent_user.config(highlightbackground=BORDER, highlightthickness=1)
        self._ent_user.focus_set()

        # Campo senha
        tk.Label(card, text="Senha", bg=BG_CARD,
                 fg=TEXT_SECONDARY, font=FONT_SMALL).pack(anchor="w")
        senha_row = tk.Frame(card, bg=BG_INPUT,
                              highlightbackground=BORDER, highlightthickness=1)
        senha_row.pack(fill="x", pady=(4, 6))
        senha_row.columnconfigure(0, weight=1)

        self._var_senha = tk.StringVar()
        self._ent_senha = tk.Entry(
            senha_row, textvariable=self._var_senha, show="●",
            bg=BG_INPUT, fg=TEXT_PRIMARY, insertbackground=ACCENT,
            font=FONT_BODY, relief="flat", bd=0
        )
        self._ent_senha.grid(row=0, column=0, sticky="ew", padx=8, ipady=9)

        self._btn_olho = tk.Button(
            senha_row, text="👁", bg=BG_INPUT, fg=TEXT_MUTED,
            relief="flat", bd=0, cursor="hand2", font=FONT_SMALL,
            command=self._toggle_senha, activebackground=BG_INPUT
        )
        self._btn_olho.grid(row=0, column=1, padx=(0, 8))

        # Mensagem de erro
        self._var_erro = tk.StringVar()
        tk.Label(card, textvariable=self._var_erro, bg=BG_CARD, fg=DANGER,
                 font=FONT_SMALL, wraplength=320, justify="left"
                 ).pack(anchor="w", pady=(4, 0))

        # Botão Entrar
        tk.Frame(card, bg=BG_CARD, height=8).pack()
        self._btn_entrar = tk.Button(
            card, text="ENTRAR", command=self._tentar_login,
            bg=ACCENT, fg=BG_BASE,
            activebackground=ACCENT_LIGHT, activeforeground=BG_BASE,
            font=(FONT_FAMILY, 12, "bold"), relief="flat", bd=0, cursor="hand2"
        )
        self._btn_entrar.pack(fill="x", ipady=11)
        self._btn_entrar.bind("<Enter>", lambda e: self._btn_entrar.config(bg=ACCENT_LIGHT))
        self._btn_entrar.bind("<Leave>", lambda e: self._btn_entrar.config(bg=ACCENT))

        # Credenciais de demo
        demo = tk.Frame(self, bg=BG_BASE, pady=12)
        demo.pack(fill="x", padx=30)
        tk.Label(demo, text="Credenciais de demonstração:",
                 bg=BG_BASE, fg=TEXT_MUTED, font=FONT_TINY).pack(anchor="w")

        for (perfil, user, pw), cor in zip(
            [("Admin","admin","admin123"),
             ("Gerente","gerente","gerente123"),
             ("Operador","caixa","caixa123")],
            [DANGER, WARNING, INFO]
        ):
            row = tk.Frame(demo, bg=BG_BASE)
            row.pack(fill="x", pady=1)
            tk.Label(row, text=f"  ◆  {perfil:<10}", bg=BG_BASE,
                     fg=cor, font=FONT_TINY).pack(side="left")
            btn = tk.Button(
                row, text=f"{user} / {pw}",
                bg=BG_CARD2, fg=TEXT_SECONDARY, relief="flat", bd=0,
                cursor="hand2", font=FONT_TINY, padx=8, pady=2,
                command=lambda u=user, p=pw: self._preencher(u, p)
            )
            btn.pack(side="left", padx=4)
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=BG_HOVER))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg=BG_CARD2))

        # Rodapé
        tk.Label(self, text=f"Tiuler v1.0  ◆  {datetime.now().strftime('%d/%m/%Y')}",
                 bg=BG_BASE, fg=TEXT_MUTED, font=FONT_TINY).pack(pady=(4, 14))

    # ── Lógica ────────────────────────────────────────────────────────

    def _toggle_senha(self):
        atual = self._ent_senha.cget("show")
        self._ent_senha.config(show="" if atual else "●")
        self._btn_olho.config(fg=ACCENT if not atual else TEXT_MUTED)

    def _preencher(self, user, senha):
        self._var_user.set(user)
        self._var_senha.set(senha)
        self._ent_senha.focus_set()

    def _tentar_login(self):
        self._var_erro.set("")
        username = self._var_user.get().strip()
        senha    = self._var_senha.get()

        self._btn_entrar.config(text="A verificar...", state="disabled", bg=TEXT_MUTED)
        self.update()

        ok, resultado = fazer_login(username, senha)

        if ok:
            self._login_ok = True
            self.destroy()
        else:
            self._var_erro.set(f"⚠  {resultado}")
            self._btn_entrar.config(text="ENTRAR", state="normal", bg=ACCENT)
            self._var_senha.set("")
            self._ent_senha.focus_set()
            self._ent_user.config(highlightbackground=DANGER)
            self._ent_senha.master.config(highlightbackground=DANGER)
            self.after(1500, self._resetar_bordas)

    def _resetar_bordas(self):
        self._ent_user.config(highlightbackground=BORDER)
        self._ent_senha.master.config(highlightbackground=BORDER)

    def _fechar(self):
        """Botão X fecha direto sem confirmação (é só o login)."""
        self.destroy()

    def login_bem_sucedido(self):
        return self._login_ok
