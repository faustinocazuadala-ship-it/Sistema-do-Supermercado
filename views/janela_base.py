"""
JanelaBase — barra de título customizada, mesma cor do fundo,
arrastar para mover, maximizar/minimizar/fechar com botões próprios.
Aplica-se a qualquer tk.Tk() via herança.
"""
import tkinter as tk
from views.tema import (
    BG_BASE, BG_SIDEBAR, BG_CARD2, BG_HOVER,
    ACCENT, ACCENT_LIGHT, DANGER, TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED,
    FONT_FAMILY, FONT_SMALL, FONT_TINY
)


class JanelaBase(tk.Tk):
    """
    Janela sem barra de título nativa do SO.
    Fornece:
      - Barra de título customizada na mesma cor do fundo
      - Botões fechar / maximizar / minimizar estilizados
      - Arrastar a janela clicando na barra de título
      - Método zoom() para maximizar/restaurar
      - Método arrancar_maximizado() para abrir sempre maximizado
    """

    def __init__(self, titulo="Tiuler", cor_barra=None):
        super().__init__()

        # Remove borda nativa do SO
        self.overrideredirect(True)

        # Guarda estado
        self._maximizado   = False
        self._rect_normal  = None          # (x, y, w, h) antes de maximizar
        self._drag_x       = 0
        self._drag_y       = 0
        self._titulo_texto = titulo
        self._cor_barra    = cor_barra or BG_BASE

        self.configure(bg=self._cor_barra)

        # Barra de título customizada (linha fina no topo)
        self._barra = tk.Frame(self, bg=self._cor_barra, height=36)
        self._barra.pack(fill="x", side="top")
        self._barra.pack_propagate(False)

        self._construir_barra()

        # Ligar eventos de arrasto
        self._barra.bind("<ButtonPress-1>",   self._drag_inicio)
        self._barra.bind("<B1-Motion>",        self._drag_mover)
        self._barra.bind("<Double-Button-1>",  self._toggle_zoom)

        # Atalhos de teclado
        self.bind("<Alt-F4>",  lambda e: self._fechar())
        self.bind("<F11>",     lambda e: self._toggle_zoom())

    # ── Construção da barra ───────────────────────────────────────────

    def _construir_barra(self):
        b = self._barra

        # Ícone + título (lado esquerdo)
        esq = tk.Frame(b, bg=self._cor_barra)
        esq.pack(side="left", padx=(10, 0), pady=6)

        tk.Label(esq, text="◆", bg=self._cor_barra, fg=ACCENT,
                 font=(FONT_FAMILY, 11, "bold")).pack(side="left")
        tk.Label(esq, text=f"  {self._titulo_texto}", bg=self._cor_barra,
                 fg=TEXT_SECONDARY, font=(FONT_FAMILY, 10)).pack(side="left")

        # Botões de controlo (lado direito)
        dir_ = tk.Frame(b, bg=self._cor_barra)
        dir_.pack(side="right")

        # Minimizar  ─
        self._btn_min = _BotaoTitulo(dir_, "─", BG_HOVER, TEXT_SECONDARY,
                                      self._minimizar)
        self._btn_min.pack(side="left")

        # Maximizar  □
        self._btn_max = _BotaoTitulo(dir_, "□", BG_HOVER, TEXT_SECONDARY,
                                      self._toggle_zoom)
        self._btn_max.pack(side="left")

        # Fechar  ✕  — CORRIGIDO: hover_bg="#C0392B" como posicional, cor_bg=DANGER
        self._btn_fch = _BotaoTitulo(dir_, "✕", "#C0392B", "#ffffff",
                                      self._fechar, cor_bg=DANGER)
        self._btn_fch.pack(side="left")

        # Linha separadora sutil na base da barra
        tk.Frame(self, bg=BG_CARD2, height=1).pack(fill="x", side="top")

    # ── Controlo da janela ────────────────────────────────────────────

    def _minimizar(self):
        """Minimiza para a barra de tarefas usando iconify com truque."""
        self.overrideredirect(False)   # necessário para iconify funcionar
        self.iconify()
        # Restaura overrideredirect quando a janela voltar ao foco
        self.bind("<Map>", self._ao_restaurar)

    def _ao_restaurar(self, event=None):
        self.overrideredirect(True)
        self.unbind("<Map>")

    def _toggle_zoom(self, event=None):
        if self._maximizado:
            self.zoom_restaurar()
        else:
            self.zoom_maximizar()

    def zoom_maximizar(self):
        if self._maximizado:
            return
        # Guarda posição/tamanho atual
        self.update_idletasks()
        self._rect_normal = (
            self.winfo_x(), self.winfo_y(),
            self.winfo_width(), self.winfo_height()
        )
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        # Em Windows, -8 compensa a borda invisível do DWM
        self.geometry(f"{sw}x{sh}+0+0")
        self._maximizado = True
        self._btn_max.config(text="❐")

    def zoom_restaurar(self):
        if not self._maximizado or not self._rect_normal:
            return
        x, y, w, h = self._rect_normal
        self.geometry(f"{w}x{h}+{x}+{y}")
        self._maximizado = False
        self._btn_max.config(text="□")

    def arrancar_maximizado(self):
        """Chama após mainloop inicializado — abre já maximizado."""
        self.after(50, self.zoom_maximizar)

    def _fechar(self):
        """Override nas subclasses para confirmar antes de fechar."""
        self.destroy()

    # ── Arrastar a janela ─────────────────────────────────────────────

    def _drag_inicio(self, event):
        if self._maximizado:
            return
        self._drag_x = event.x_root - self.winfo_x()
        self._drag_y = event.y_root - self.winfo_y()

    def _drag_mover(self, event):
        if self._maximizado:
            return
        x = event.x_root - self._drag_x
        y = event.y_root - self._drag_y
        self.geometry(f"+{x}+{y}")

    # ── Centrar (para login) ──────────────────────────────────────────

    def centrar(self, largura, altura):
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x  = (sw - largura)  // 2
        y  = (sh - altura)   // 2
        self.geometry(f"{largura}x{altura}+{x}+{y}")


# ── Widget auxiliar: botão da barra de título ─────────────────────────

class _BotaoTitulo(tk.Button):
    def __init__(self, parent, simbolo, hover_bg, hover_fg, comando,
                 cor_bg=None, **kw):
        bg_normal = cor_bg or parent.cget("bg")
        super().__init__(
            parent,
            text=simbolo,
            command=comando,
            bg=bg_normal,
            fg=TEXT_MUTED,
            activebackground=hover_bg,
            activeforeground=hover_fg,
            relief="flat", bd=0,
            font=(FONT_FAMILY, 11),
            width=4, pady=6,
            cursor="hand2",
            **kw
        )
        self._bg_normal = bg_normal
        self._hover_bg  = hover_bg
        self._hover_fg  = hover_fg
        self.bind("<Enter>", lambda e: self.config(bg=self._hover_bg, fg=self._hover_fg))
        self.bind("<Leave>", lambda e: self.config(bg=self._bg_normal, fg=TEXT_MUTED))