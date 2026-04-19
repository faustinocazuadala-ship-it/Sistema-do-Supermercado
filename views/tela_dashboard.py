"""
Dashboard — Visão geral do dia com gráficos e KPIs
"""
import tkinter as tk
from tkinter import ttk
from views.tema import *
from views.widgets import *
from controllers.vendas_controller import resumo_hoje, resumo_semana, produtos_estoque_baixo
import math


class TelaDashboard(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG_BASE)
        self._construir()
        self.atualizar()

    def _construir(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        # Header
        hdr = tk.Frame(self, bg=BG_PANEL, pady=PAD)
        hdr.grid(row=0, column=0, sticky="ew")
        hdr.columnconfigure(1, weight=1)
        tk.Label(hdr, text="  📊  DASHBOARD — RESUMO DO DIA",
                 bg=BG_PANEL, fg=TEXT_PRIMARY, font=FONT_SUBTITLE).grid(row=0, column=0, sticky="w")
        self._lbl_hora = tk.Label(hdr, text="", bg=BG_PANEL, fg=TEXT_SECONDARY, font=FONT_SMALL)
        self._lbl_hora.grid(row=0, column=1, sticky="e", padx=PAD)
        BotaoSecundario(hdr, "⟳ Atualizar", self.atualizar).grid(row=0, column=2, padx=PAD_SM)
        self._atualizar_relogio()

        # Container principal
        main = tk.Frame(self, bg=BG_BASE)
        main.grid(row=1, column=0, sticky="nsew", padx=PAD_SM, pady=PAD_SM)
        main.columnconfigure(0, weight=3)
        main.columnconfigure(1, weight=2)
        main.rowconfigure(1, weight=1)

        # KPIs
        kpi_row = tk.Frame(main, bg=BG_BASE)
        kpi_row.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, PAD_SM))
        for i in range(4):
            kpi_row.columnconfigure(i, weight=1)

        self._kpi_vendas    = KPICard(kpi_row, "VENDAS HOJE", "0", "transações", cor_valor=ACCENT, icone="🧾")
        self._kpi_faturado  = KPICard(kpi_row, "FATURADO", "0,00 Kz", "total acumulado", cor_valor=SUCCESS, icone="💰")
        self._kpi_ticket    = KPICard(kpi_row, "TICKET MÉDIO", "0,00 Kz", "por venda", cor_valor=INFO, icone="📈")
        self._kpi_alertas   = KPICard(kpi_row, "ALERTAS ESTOQUE", "0", "produtos abaixo mínimo", cor_valor=DANGER, icone="⚠")

        for i, kpi in enumerate([self._kpi_vendas, self._kpi_faturado, self._kpi_ticket, self._kpi_alertas]):
            kpi.grid(row=0, column=i, sticky="nsew", padx=(0, PAD_SM if i < 3 else 0))

        # Gráfico de barras — vendas por hora
        grafico_frame = tk.Frame(main, bg=BG_CARD, padx=PAD, pady=PAD)
        grafico_frame.grid(row=1, column=0, sticky="nsew", padx=(0, PAD_SM))
        grafico_frame.columnconfigure(0, weight=1)
        grafico_frame.rowconfigure(1, weight=1)
        grafico_frame.config(highlightbackground=BORDER, highlightthickness=1)

        tk.Label(grafico_frame, text="Faturamento por Hora", bg=BG_CARD,
                 fg=TEXT_SECONDARY, font=FONT_SMALL).grid(row=0, column=0, sticky="w", pady=(0, PAD_SM))
        self._canvas_grafico = tk.Canvas(grafico_frame, bg=BG_CARD,
                                          highlightthickness=0, height=220)
        self._canvas_grafico.grid(row=1, column=0, sticky="nsew")

        # Painel lateral direito
        lado = tk.Frame(main, bg=BG_BASE)
        lado.grid(row=1, column=1, sticky="nsew")
        lado.columnconfigure(0, weight=1)
        lado.rowconfigure(0, weight=1)
        lado.rowconfigure(1, weight=1)

        # Formas de pagamento
        pag_frame = tk.Frame(lado, bg=BG_CARD, padx=PAD, pady=PAD)
        pag_frame.grid(row=0, column=0, sticky="nsew", pady=(0, PAD_SM))
        pag_frame.config(highlightbackground=BORDER, highlightthickness=1)
        tk.Label(pag_frame, text="Formas de Pagamento", bg=BG_CARD,
                 fg=TEXT_SECONDARY, font=FONT_SMALL).pack(anchor="w", pady=(0, PAD_SM))
        self._frame_formas = tk.Frame(pag_frame, bg=BG_CARD)
        self._frame_formas.pack(fill="both", expand=True)

        # Top produtos
        top_frame = tk.Frame(lado, bg=BG_CARD, padx=PAD, pady=PAD)
        top_frame.grid(row=1, column=0, sticky="nsew")
        top_frame.config(highlightbackground=BORDER, highlightthickness=1)
        top_frame.columnconfigure(0, weight=1)
        top_frame.rowconfigure(1, weight=1)
        tk.Label(top_frame, text="Top 5 Produtos", bg=BG_CARD,
                 fg=TEXT_SECONDARY, font=FONT_SMALL).grid(row=0, column=0, sticky="w", pady=(0, PAD_SM))
        self._frame_top = tk.Frame(top_frame, bg=BG_CARD)
        self._frame_top.grid(row=1, column=0, sticky="nsew")
        self._frame_top.columnconfigure(0, weight=1)

    def atualizar(self):
        resumo = resumo_hoje()
        semana = resumo_semana()
        alertas = produtos_estoque_baixo()

        # KPIs
        self._kpi_vendas.atualizar(str(resumo['qtd_vendas']))
        self._kpi_faturado.atualizar(fmt_kz(resumo['total_faturado']))
        self._kpi_ticket.atualizar(fmt_kz(resumo['ticket_medio']))
        self._kpi_alertas.atualizar(str(len(alertas)))

        # Gráfico
        self.after(100, lambda: self._desenhar_grafico(resumo['vendas_hora']))

        # Formas pagamento
        for w in self._frame_formas.winfo_children():
            w.destroy()
        total_geral = resumo['total_faturado'] or 1
        cores = [ACCENT, INFO, SUCCESS, WARNING, DANGER]
        for i, fp in enumerate(resumo['formas_pagamento']):
            pct = (fp['total'] / total_geral) * 100
            row = tk.Frame(self._frame_formas, bg=BG_CARD)
            row.pack(fill="x", pady=2)
            row.columnconfigure(1, weight=1)
            cor = cores[i % len(cores)]
            tk.Label(row, text=f"  ◆  {fp['forma_pagamento']}", bg=BG_CARD,
                     fg=cor, font=FONT_SMALL, width=22, anchor="w").grid(row=0, column=0, sticky="w")
            tk.Label(row, text=fmt_kz(fp['total']), bg=BG_CARD,
                     fg=TEXT_PRIMARY, font=FONT_SMALL).grid(row=0, column=1, sticky="e")
            bar = BarraProgresso(self._frame_formas, largura=240, altura=4,
                                  valor=fp['total'], maximo=total_geral, cor=cor,
                                  bg=BG_CARD)
            bar.pack(fill="x", pady=(0, 4))

        # Top produtos
        for w in self._frame_top.winfo_children():
            w.destroy()
        max_qtd = max((p['qtd'] for p in resumo['top_produtos']), default=1)
        for i, prod in enumerate(resumo['top_produtos']):
            f = tk.Frame(self._frame_top, bg=BG_CARD)
            f.grid(row=i, column=0, sticky="ew", pady=2)
            f.columnconfigure(1, weight=1)
            tk.Label(f, text=f"  {i+1}.", bg=BG_CARD,
                     fg=TEXT_MUTED, font=FONT_SMALL, width=4).grid(row=0, column=0)
            tk.Label(f, text=prod['nome'][:28], bg=BG_CARD,
                     fg=TEXT_PRIMARY, font=FONT_SMALL, anchor="w").grid(row=0, column=1, sticky="w")
            tk.Label(f, text=f"×{fmt_qtd(prod['qtd'])}", bg=BG_CARD,
                     fg=ACCENT, font=FONT_SMALL).grid(row=0, column=2, padx=(0, PAD_SM))
            bar = BarraProgresso(self._frame_top, largura=240, altura=3,
                                  valor=prod['qtd'], maximo=max_qtd, cor=ACCENT,
                                  bg=BG_CARD)
            bar.grid(row=i*2+1, column=0, columnspan=3, sticky="ew", padx=4, pady=(0, 2))

    def _desenhar_grafico(self, dados_hora):
        c = self._canvas_grafico
        c.update_idletasks()
        W = c.winfo_width() or 500
        H = c.winfo_height() or 220
        c.delete("all")

        if not dados_hora:
            c.create_text(W//2, H//2, text="Sem vendas hoje ainda",
                           fill=TEXT_MUTED, font=FONT_BODY)
            return

        horas_str = [str(h).zfill(2) for h in range(7, 22)]
        valores = {d['hora']: d['total'] for d in dados_hora}
        dados = [(h, valores.get(h, 0)) for h in horas_str]

        max_val = max(v for _, v in dados) or 1
        pad_l, pad_r, pad_t, pad_b = 55, 15, 20, 35
        n = len(dados)
        slot_w = (W - pad_l - pad_r) / n
        bar_w = max(6, slot_w * 0.55)

        # Linhas de grade
        for i in range(5):
            y = pad_t + (H - pad_t - pad_b) * i / 4
            val = max_val * (1 - i/4)
            c.create_line(pad_l, y, W - pad_r, y, fill=BORDER, width=1, dash=(3, 5))
            c.create_text(pad_l - 6, y, text=f"{val/1000:.0f}k" if val >= 1000 else f"{val:.0f}",
                           fill=TEXT_MUTED, font=FONT_TINY, anchor="e")

        # Barras
        for i, (hora, val) in enumerate(dados):
            x_center = pad_l + i * slot_w + slot_w / 2
            bar_h = (val / max_val) * (H - pad_t - pad_b)
            x0 = x_center - bar_w / 2
            x1 = x_center + bar_w / 2
            y0 = H - pad_b - bar_h
            y1 = H - pad_b

            cor = ACCENT if val == max(v for _, v in dados) else BG_CARD2
            c.create_rectangle(x0, y0, x1, y1, fill=cor, outline="", width=0)

            if val > 0:
                c.create_text(x_center, y0 - 4, text=f"{val/1000:.1f}k" if val >= 1000 else str(int(val)),
                               fill=ACCENT if val == max(v for _, v in dados) else TEXT_MUTED,
                               font=FONT_TINY, anchor="s")

            # Hora
            c.create_text(x_center, H - pad_b + 10, text=hora,
                           fill=TEXT_MUTED, font=FONT_TINY, anchor="n")

    def _atualizar_relogio(self):
        from datetime import datetime
        agora = datetime.now().strftime("%A, %d/%m/%Y  %H:%M:%S")
        self._lbl_hora.config(text=agora)
        self.after(1000, self._atualizar_relogio)
