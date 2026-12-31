"""Colores, fuentes y estilos visuales de la aplicación."""
from __future__ import annotations

from tkinter import ttk

FUENTE = "Segoe UI"

COLORES = {
    "fondo": "#f1f5f9",
    "sidebar": "#0f172a",
    "sidebar_hover": "#1e293b",
    "sidebar_activo": "#1e293b",
    "dorado": "#fbbf24",
    "texto": "#0f172a",
    "texto_medio": "#334155",
    "texto_suave": "#64748b",
    "blanco": "#ffffff",
    "borde": "#e2e8f0",
    "azul": "#2563eb",
    "azul_oscuro": "#1d4ed8",
    "verde": "#16a34a",
    "verde_oscuro": "#15803d",
    "rojo": "#dc2626",
    "rojo_oscuro": "#b91c1c",
    "ambar": "#d97706",
    "gris_boton": "#e2e8f0",
    "gris_boton_hover": "#cbd5e1",
}


def _estilo_boton(estilo: ttk.Style, nombre: str, fondo: str, hover: str,
                  texto: str = "#ffffff", deshabilitado: str = "#cbd5e1",
                  fuente=(FUENTE, 10, "bold"), padding=(16, 10)) -> None:
    estilo.configure(
        nombre,
        background=fondo,
        foreground=texto,
        font=fuente,
        padding=padding,
        borderwidth=0,
        focuscolor=fondo,
        relief="flat",
    )
    estilo.map(
        nombre,
        background=[
            ("disabled", deshabilitado),
            ("pressed", hover),
            ("active", hover),
        ],
        foreground=[("disabled", "#f8fafc")],
    )


def aplicar_estilos(raiz) -> ttk.Style:
    """Configura el tema ttk 'clam' con la apariencia del sistema."""
    colores = COLORES
    estilo = ttk.Style(raiz)
    estilo.theme_use("clam")
    raiz.configure(bg=colores["fondo"])

    raiz.option_add("*Font", (FUENTE, 10))
    raiz.option_add("*TCombobox*Listbox.font", (FUENTE, 10))
    raiz.option_add("*TCombobox*Listbox.background", colores["blanco"])
    raiz.option_add("*TCombobox*Listbox.foreground", colores["texto"])
    raiz.option_add("*TCombobox*Listbox.selectBackground", "#dbeafe")
    raiz.option_add("*TCombobox*Listbox.selectForeground", colores["texto"])

    estilo.configure("TFrame", background=colores["fondo"])
    estilo.configure("Fondo.TFrame", background=colores["fondo"])
    estilo.configure("Card.TFrame", background=colores["blanco"])

    # Etiquetas sobre el fondo general
    estilo.configure(
        "Titulo.TLabel",
        background=colores["fondo"],
        foreground=colores["texto"],
        font=(FUENTE, 22, "bold"),
    )
    estilo.configure(
        "Subtitulo.TLabel",
        background=colores["fondo"],
        foreground=colores["texto_suave"],
        font=(FUENTE, 10),
    )
    estilo.configure(
        "Seccion.TLabel",
        background=colores["fondo"],
        foreground=colores["texto"],
        font=(FUENTE, 12, "bold"),
    )

    # Etiquetas sobre tarjetas blancas
    for nombre, color in (
        ("CardTitulo.TLabel", colores["texto_suave"]),
        ("CardValor.TLabel", colores["texto"]),
        ("CardNota.TLabel", colores["texto_suave"]),
        ("Campo.TLabel", colores["texto_medio"]),
        ("Ayuda.TLabel", colores["texto_suave"]),
        ("ErrorCampo.TLabel", colores["rojo"]),
        ("Blanco.TLabel", colores["texto"]),
        ("BlancoSuave.TLabel", colores["texto_suave"]),
        ("BlancoTitulo.TLabel", colores["texto"]),
    ):
        estilo.configure(nombre, background=colores["blanco"], foreground=color)

    estilo.configure(
        "CardTitulo.TLabel", font=(FUENTE, 10)
    )
    estilo.configure(
        "CardValor.TLabel", font=(FUENTE, 24, "bold")
    )
    estilo.configure(
        "CardNota.TLabel", font=(FUENTE, 9)
    )
    estilo.configure(
        "Campo.TLabel", font=(FUENTE, 10, "bold")
    )
    estilo.configure(
        "Ayuda.TLabel", font=(FUENTE, 9)
    )
    estilo.configure(
        "ErrorCampo.TLabel", font=(FUENTE, 9)
    )
    estilo.configure(
        "BlancoTitulo.TLabel", font=(FUENTE, 12, "bold")
    )
    estilo.configure(
        "BlancoSuave.TLabel", font=(FUENTE, 9)
    )

    # Campos de texto
    estilo.configure(
        "TEntry",
        fieldbackground=colores["blanco"],
        foreground=colores["texto"],
        insertcolor=colores["texto"],
        bordercolor="#cbd5e1",
        lightcolor="#cbd5e1",
        darkcolor="#cbd5e1",
        padding=(10, 8),
        relief="flat",
    )
    estilo.map(
        "TEntry",
        bordercolor=[("focus", colores["azul"])],
        lightcolor=[("focus", colores["azul"])],
        darkcolor=[("focus", colores["azul"])],
    )

    estilo.configure(
        "TCombobox",
        fieldbackground=colores["blanco"],
        background=colores["blanco"],
        foreground=colores["texto"],
        arrowcolor="#475569",
        bordercolor="#cbd5e1",
        lightcolor="#cbd5e1",
        darkcolor="#cbd5e1",
        padding=(8, 7),
        relief="flat",
    )
    estilo.map(
        "TCombobox",
        fieldbackground=[("readonly", colores["blanco"])],
        foreground=[("readonly", colores["texto"])],
        bordercolor=[("focus", colores["azul"])],
        lightcolor=[("focus", colores["azul"])],
        darkcolor=[("focus", colores["azul"])],
        selectbackground=[("readonly", "#dbeafe")],
        selectforeground=[("readonly", colores["texto"])],
    )

    # Tablas (Treeview)
    estilo.configure(
        "Treeview",
        background=colores["blanco"],
        fieldbackground=colores["blanco"],
        foreground=colores["texto"],
        rowheight=32,
        font=(FUENTE, 10),
        borderwidth=0,
        relief="flat",
    )
    estilo.map(
        "Treeview",
        background=[("selected", "#dbeafe")],
        foreground=[("selected", colores["texto"])],
    )
    estilo.configure(
        "Treeview.Heading",
        background="#e2e8f0",
        foreground=colores["texto_medio"],
        font=(FUENTE, 10, "bold"),
        padding=(8, 8),
        borderwidth=0,
        relief="flat",
    )
    estilo.map("Treeview.Heading", background=[("active", "#cbd5e1")])

    # Botones
    _estilo_boton(estilo, "Primario.TButton", colores["azul"], colores["azul_oscuro"])
    _estilo_boton(estilo, "Exito.TButton", colores["verde"], colores["verde_oscuro"])
    _estilo_boton(estilo, "Peligro.TButton", colores["rojo"], colores["rojo_oscuro"])
    _estilo_boton(
        estilo,
        "Secundario.TButton",
        colores["gris_boton"],
        colores["gris_boton_hover"],
        texto=colores["texto"],
        deshabilitado="#f1f5f9",
    )
    _estilo_boton(
        estilo,
        "PeligroSuave.TButton",
        "#fee2e2",
        "#fecaca",
        texto=colores["rojo_oscuro"],
        deshabilitado="#f8fafc",
        fuente=(FUENTE, 9, "bold"),
        padding=(12, 6),
    )
    _estilo_boton(
        estilo,
        "Mini.TButton",
        colores["gris_boton"],
        colores["gris_boton_hover"],
        texto=colores["texto"],
        deshabilitado="#f1f5f9",
        fuente=(FUENTE, 9, "bold"),
        padding=(8, 4),
    )
    estilo.map(
        "Secundario.TButton",
        foreground=[("disabled", "#94a3b8")],
    )
    estilo.map(
        "Mini.TButton",
        foreground=[("disabled", "#94a3b8")],
    )

    return estilo
