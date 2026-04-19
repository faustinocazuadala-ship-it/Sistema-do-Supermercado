"""
Widgets reutilizáveis com estilo profissional
"""
import tkinter as tk
from tkinter import ttk
from views.tema import *


def aplicar_estilo_global(root):
    style = ttk.Style(root)
    style.theme_use("clam")

    style.configure(".", background=BG_BASE, foreground=TEXT_PRIMARY,
                    font=FONT_BODY, borderwidth=0, relief="flat")

    style.configure("TFrame", background=BG_BASE)
    style.configure("Card.TFrame", background=BG_CARD)
    style.configure("Panel.TFrame", background=BG_PANEL)
    style.configure("Sidebar.TFrame", background=BG_SIDEBAR)

    style.configure("TLabel", background=BG_BASE, foreground=TEXT_PRIMARY, font=FONT_BODY)
    style.configure("Card.TLabel", background=BG_CARD, foreground=TEXT_PRIMARY)
    style.configure("Muted.TLabel", background=BG_BASE, foreground=TEXT_SECONDARY, font=FONT_SMALL)
    style.configure("Accent.TLabel", background=BG_BASE, foreground=ACCENT, font=FONT_H3)

    style.configure("TEntry", fieldbackground=BG_INPUT, foreground=TEXT_PRIMARY,
                    insertcolor=ACCENT, borderwidth=1, relief="flat",
                    selectbackground=ACCENT, selectforeground=BG_BASE)

    style.configure("TCombobox", fieldbackground=BG_INPUT, foreground=TEXT_PRIMARY,
                    selectbackground=ACCENT, selectforeground=BG_BASE,
                    background=BG_CARD, arrowcolor=ACCENT)
    style.map("TCombobox", fieldbackground=[("readonly", BG_INPUT)])

    # Treeview
    style.configure("Treeview", background=BG_CARD, foreground=TEXT_PRIMARY,
                    fieldbackground=BG_CARD, rowheight=32,
                    borderwidth=0, relief="flat", font=FONT_BODY)
    style.configure("Treeview.Heading", background=BG_PANEL, foreground=ACCENT,
                    font=FONT_H3, relief="flat", borderwidth=0)
    style.map("Treeview",
              background=[("selected", BG_SELECTED)],
              foreground=[("selected", TEXT_PRIMARY)])
    style.map("Treeview.Heading",
              background=[("active", BG_HOVER)])

    # Scrollbar
    style.configure("Vertical.TScrollbar", background=BG_CARD2, troughcolor=BG_PANEL,
                    arrowcolor=TEXT_MUTED, borderwidth=0, width=8)
    style.map("Vertical.TScrollbar", background=[("active", ACCENT)])

    # Separator
    style.configure("TSeparator", background=BORDER)


class BotaoAcao(tk.Button):
    """Botão primário com cor âmbar."""
    def __init__(self, parent, texto, comando=None, cor=None, largura=None, **kw):
        bg = cor or ACCENT
        fg = BG_BASE if bg == ACCENT else TEXT_PRIMARY
        super().__init__(
            parent, text=texto, command=comando,
            bg=bg, fg=fg, activebackground=ACCENT_LIGHT,
            activeforeground=BG_BASE, font=FONT_H3,
            relief="flat", cursor="hand2",
            padx=PAD, pady=8, bd=0,
            width=largura or 0, **kw
        )
        self.bind("<Enter>", lambda e: self.config(bg=ACCENT_LIGHT if bg == ACCENT else BG_HOVER))
        self.bind("<Leave>", lambda e: self.config(bg=bg))


class BotaoSecundario(tk.Button):
    def __init__(self, parent, texto, comando=None, **kw):
        super().__init__(
            parent, text=texto, command=comando,
            bg=BG_CARD2, fg=TEXT_PRIMARY,
            activebackground=BG_HOVER, activeforeground=TEXT_PRIMARY,
            font=FONT_BODY, relief="flat", cursor="hand2",
            padx=PAD, pady=7, bd=0, **kw
        )
        self.bind("<Enter>", lambda e: self.config(bg=BG_HOVER))
        self.bind("<Leave>", lambda e: self.config(bg=BG_CARD2))


class BotaoDanger(tk.Button):
    def __init__(self, parent, texto, comando=None, **kw):
        super().__init__(
            parent, text=texto, command=comando,
            bg=DANGER, fg=TEXT_PRIMARY,
            activebackground="#C0392B", activeforeground=TEXT_PRIMARY,
            font=FONT_BODY, relief="flat", cursor="hand2",
            padx=PAD, pady=7, bd=0, **kw
        )
        self.bind("<Enter>", lambda e: self.config(bg="#C0392B"))
        self.bind("<Leave>", lambda e: self.config(bg=DANGER))


class CampoEntrada(ttk.Entry):
    def __init__(self, parent, placeholder="", largura=20, **kw):
        self._placeholder = placeholder
        self._var = kw.pop('textvariable', None) or tk.StringVar()
        super().__init__(parent, textvariable=self._var, width=largura, **kw)
        if placeholder and not self._var.get():
            self._var.set(placeholder)
            self.config(foreground=TEXT_MUTED)
        self.bind("<FocusIn>", self._on_focus_in)
        self.bind("<FocusOut>", self._on_focus_out)

    def _on_focus_in(self, e):
        if self._var.get() == self._placeholder:
            self._var.set("")
            self.config(foreground=TEXT_PRIMARY)

    def _on_focus_out(self, e):
        if not self._var.get():
            self._var.set(self._placeholder)
            self.config(foreground=TEXT_MUTED)

    def get_valor(self):
        v = self._var.get()
        return "" if v == self._placeholder else v


class KPICard(tk.Frame):
    """Card de indicador-chave."""
    def __init__(self, parent, titulo, valor, subtitulo="", cor_valor=None, icone="", **kw):
        super().__init__(parent, bg=BG_CARD, padx=PAD_LG, pady=PAD, **kw)
        self.config(highlightbackground=BORDER, highlightthickness=1)

        if icone:
            tk.Label(self, text=icone, bg=BG_CARD, fg=cor_valor or ACCENT,
                     font=(FONT_FAMILY, 20)).pack(anchor="w")

        tk.Label(self, text=titulo, bg=BG_CARD, fg=TEXT_SECONDARY,
                 font=FONT_SMALL).pack(anchor="w", pady=(0, 4))

        self._val_lbl = tk.Label(self, text=valor, bg=BG_CARD,
                                  fg=cor_valor or ACCENT, font=FONT_KPI)
        self._val_lbl.pack(anchor="w")

        if subtitulo:
            self._sub_lbl = tk.Label(self, text=subtitulo, bg=BG_CARD,
                                      fg=TEXT_SECONDARY, font=FONT_SMALL)
            self._sub_lbl.pack(anchor="w", pady=(2, 0))
        else:
            self._sub_lbl = None

    def atualizar(self, valor, subtitulo=None):
        self._val_lbl.config(text=valor)
        if subtitulo and self._sub_lbl:
            self._sub_lbl.config(text=subtitulo)


class Separador(tk.Frame):
    def __init__(self, parent, vertical=False, **kw):
        if vertical:
            super().__init__(parent, width=1, bg=BORDER, **kw)
        else:
            super().__init__(parent, height=1, bg=BORDER, **kw)


class TabelaBase(tk.Frame):
    """Treeview estilizado com scrollbar."""
    def __init__(self, parent, colunas, larguras=None, **kw):
        super().__init__(parent, bg=BG_CARD, **kw)
        self.config(highlightbackground=BORDER, highlightthickness=1)

        # Scrollbars
        vsb = ttk.Scrollbar(self, orient="vertical")
        hsb = ttk.Scrollbar(self, orient="horizontal")
        self.tree = ttk.Treeview(
            self, columns=colunas, show="headings",
            yscrollcommand=vsb.set, xscrollcommand=hsb.set,
            selectmode="browse"
        )
        vsb.config(command=self.tree.yview)
        hsb.config(command=self.tree.xview)

        for i, col in enumerate(colunas):
            larg = larguras[i] if larguras else 120
            self.tree.heading(col, text=col)
            self.tree.column(col, width=larg, minwidth=40)

        self.tree.tag_configure("alt", background=BG_CARD2)
        self.tree.tag_configure("alert", background="#3D1515", foreground="#FF6B6B")
        self.tree.tag_configure("success", background="#0D3320", foreground="#4CAF50")

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")

        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

    def limpar(self):
        self.tree.delete(*self.tree.get_children())

    def inserir(self, valores, tag=None):
        tags = (tag,) if tag else ()
        idx = len(self.tree.get_children())
        if not tag:
            tags = ("alt",) if idx % 2 else ()
        return self.tree.insert("", "end", values=valores, tags=tags)

    def selecionado(self):
        sel = self.tree.selection()
        if sel:
            return self.tree.item(sel[0])['values']
        return None

    def bind_duplo_clique(self, func):
        self.tree.bind("<Double-Button-1>", func)


class BarraProgresso(tk.Canvas):
    def __init__(self, parent, largura=200, altura=8, valor=0, maximo=100, cor=ACCENT, **kw):
        kw.setdefault("bg", BG_CARD2)
        super().__init__(parent, width=largura, height=altura,
                         highlightthickness=0, **kw)
        self._largura = largura
        self._altura = altura
        self._maximo = maximo
        self._cor = cor
        self.atualizar(valor)

    def atualizar(self, valor):
        self.delete("all")
        pct = min(1.0, max(0.0, valor / self._maximo)) if self._maximo else 0
        fill_w = int(self._largura * pct)
        if fill_w > 0:
            self.create_rectangle(0, 0, fill_w, self._altura,
                                   fill=self._cor, outline="")
