"""
Tema visual do sistema - Paleta profissional escura com acentos âmbar
"""

# ── Cores principais ──────────────────────────────────────────────────
BG_BASE       = "#0F1117"   # fundo principal
BG_PANEL      = "#161B27"   # painéis
BG_CARD       = "#1E2433"   # cards
BG_CARD2      = "#252D3D"   # cards alternados
BG_HOVER      = "#2A3347"   # hover
BG_SELECTED   = "#1A3A5C"   # selecionado
BG_INPUT      = "#1A2035"   # campos de entrada
BG_SIDEBAR    = "#0D1320"   # sidebar

ACCENT        = "#F5A623"   # âmbar — cor principal de destaque
ACCENT2       = "#E8972A"   # âmbar escuro
ACCENT_LIGHT  = "#FFC84A"   # âmbar claro
SUCCESS       = "#27AE60"   # verde
DANGER        = "#E74C3C"   # vermelho
INFO          = "#3498DB"   # azul info
WARNING       = "#F39C12"   # laranja

TEXT_PRIMARY  = "#F0F4FF"   # texto principal
TEXT_SECONDARY= "#8A94A8"   # texto secundário
TEXT_MUTED    = "#4E5A72"   # texto apagado
TEXT_ACCENT   = "#F5A623"   # texto de destaque

BORDER        = "#252D3D"   # borda padrão
BORDER_ACCENT = "#F5A623"   # borda de destaque

# ── Fontes ────────────────────────────────────────────────────────────
FONT_FAMILY   = "Segoe UI"

FONT_TITLE    = (FONT_FAMILY, 22, "bold")
FONT_SUBTITLE = (FONT_FAMILY, 14, "bold")
FONT_H3       = (FONT_FAMILY, 12, "bold")
FONT_BODY     = (FONT_FAMILY, 11)
FONT_SMALL    = (FONT_FAMILY, 10)
FONT_TINY     = (FONT_FAMILY, 9)
FONT_MONO     = ("Consolas", 11)
FONT_MONO_LG  = ("Consolas", 13, "bold")
FONT_KPI      = (FONT_FAMILY, 28, "bold")
FONT_KPI_SM   = (FONT_FAMILY, 18, "bold")

# ── Métricas ──────────────────────────────────────────────────────────
PAD           = 16
PAD_SM        = 8
PAD_LG        = 24
RADIUS        = 8     # usado como fallback
BTN_HEIGHT    = 40

# ── Formatação monetária ──────────────────────────────────────────────
def fmt_kz(valor):
    """Formata valor em Kwanza angolano."""
    if valor is None:
        return "0,00 Kz"
    return f"{valor:,.2f} Kz".replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_qtd(valor):
    if valor == int(valor):
        return str(int(valor))
    return f"{valor:.3f}"
