"""Componentes visuales reutilizables (tarjetas métricas, tablas y accesos)."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from tema import COLORES, FUENTE


def crear_tarjeta_metrica(padre, titulo: str, color_franja: str = "#2563eb"):
    """Crea una tarjeta blanca con título, valor grande, nota y franja de color.

    Devuelve un diccionario con los widgets para poder actualizarlos.
    """
    marco = tk.Frame(
        padre,
        bg=COLORES["blanco"],
        highlightbackground=COLORES["borde"],
        highlightthickness=1,
    )
    franja = tk.Frame(marco, bg=color_franja, height=4)
    franja.pack(fill="x")

    interior = tk.Frame(marco, bg=COLORES["blanco"])
    interior.pack(fill="both", expand=True, padx=18, pady=13)

    lbl_titulo = tk.Label(
        interior,
        text=titulo,
        bg=COLORES["blanco"],
        fg=COLORES["texto_suave"],
        font=(FUENTE, 10),
        anchor="w",
    )
    lbl_titulo.pack(fill="x")

    lbl_valor = tk.Label(
        interior,
        text="$0.00",
        bg=COLORES["blanco"],
        fg=COLORES["texto"],
        font=(FUENTE, 24, "bold"),
        anchor="w",
    )
    lbl_valor.pack(fill="x", pady=(3, 1))

    lbl_nota = tk.Label(
        interior,
        text="",
        bg=COLORES["blanco"],
        fg=COLORES["texto_suave"],
        font=(FUENTE, 9),
        anchor="w",
    )
    lbl_nota.pack(fill="x")

    return {
        "marco": marco,
        "franja": franja,
        "titulo": lbl_titulo,
        "valor": lbl_valor,
        "nota": lbl_nota,
    }


def crear_tarjeta_accion(padre, titulo: str, descripcion: str, color: str, comando):
    """Crea una tarjeta que funciona como botón grande de acceso rápido."""
    marco = tk.Frame(
        padre,
        bg=COLORES["blanco"],
        highlightbackground=COLORES["borde"],
        highlightthickness=1,
        cursor="hand2",
    )
    franja = tk.Frame(marco, bg=color, height=4)
    franja.pack(fill="x")

    interior = tk.Frame(marco, bg=COLORES["blanco"])
    interior.pack(fill="both", expand=True, padx=16, pady=12)

    lbl_titulo = tk.Label(
        interior,
        text=titulo,
        bg=COLORES["blanco"],
        fg=COLORES["texto"],
        font=(FUENTE, 11, "bold"),
        anchor="w",
    )
    lbl_titulo.pack(fill="x")
    lbl_desc = tk.Label(
        interior,
        text=descripcion,
        bg=COLORES["blanco"],
        fg=COLORES["texto_suave"],
        font=(FUENTE, 9),
        anchor="w",
        justify="left",
        wraplength=160,
    )
    lbl_desc.pack(fill="x", pady=(4, 0))

    def al_configurar(evento):
        # Ajusta el ancho del texto para que nunca se corte al cambiar el
        # tamaño de la ventana.
        lbl_desc.configure(wraplength=max(evento.width - 4, 80))

    interior.bind("<Configure>", al_configurar)
    widgets = [marco, franja, interior, lbl_titulo, lbl_desc]

    def al_entrar(_evento=None):
        marco.configure(highlightbackground=color, highlightthickness=2)

    def al_salir(_evento=None):
        marco.configure(highlightbackground=COLORES["borde"], highlightthickness=1)

    def al_click(_evento=None):
        comando()

    for w in widgets:
        w.bind("<Button-1>", al_click)
        w.bind("<Enter>", al_entrar)
        w.bind("<Leave>", al_salir)

    return marco


def crear_tabla(padre, columnas, alto: int = 6, seleccion="browse"):
    """Crea un Treeview con encabezados y barra de desplazamiento vertical.

    columnas: lista de tuplas (id, titulo, ancho, alineacion, expandir).
    Devuelve (marco, treeview).
    """
    marco = tk.Frame(padre, bg=COLORES["blanco"])
    marco.grid_rowconfigure(0, weight=1)
    marco.grid_columnconfigure(0, weight=1)

    ids = [col[0] for col in columnas]
    tree = ttk.Treeview(
        marco,
        columns=ids,
        show="headings",
        height=alto,
        selectmode=seleccion,
        style="Treeview",
    )
    for col in columnas:
        id_col, titulo, ancho, alineacion, expandir = col
        tree.heading(id_col, text=titulo, anchor=alineacion)
        tree.column(
            id_col,
            width=ancho,
            minwidth=60,
            anchor=alineacion,
            stretch=expandir,
        )

    barra = ttk.Scrollbar(marco, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=barra.set)
    tree.grid(row=0, column=0, sticky="nsew")
    barra.grid(row=0, column=1, sticky="ns")

    tree.tag_configure("vacio", foreground=COLORES["texto_suave"])
    return marco, tree
