"""Páginas (vistas) de la aplicación de registro contable de Barbería Joel."""
from __future__ import annotations

import tkinter as tk
from datetime import date
from decimal import Decimal
from tkinter import messagebox, ttk

from componentes import crear_tabla, crear_tarjeta_accion, crear_tarjeta_metrica
from db import ErrorBaseDatos
from tema import COLORES, FUENTE
from utilidades import (
    MESES,
    fecha_larga,
    formatear_dinero,
    formatear_fecha,
    parsear_fecha,
    parsear_monto,
    validar_concepto,
)

CONCEPTOS_INGRESO = [
    "Corte de cabello",
    "Corte de cabello y barba",
    "Arreglo de barba",
    "Afeitado",
    "Tinte",
    "Otro servicio",
]

CONCEPTOS_GASTO = [
    "Compra de insumos",
    "Productos para el cabello",
    "Alquiler del local",
    "Servicios básicos",
    "Mantenimiento de equipos",
    "Publicidad",
    "Otro gasto",
]


class Pagina(tk.Frame):
    """Clase base de las páginas que se muestran en el área principal."""

    def __init__(self, padre, app):
        super().__init__(padre, bg=COLORES["fondo"])
        self.app = app
        self.bd = app.bd

    def crear_encabezado(self, padre, titulo: str, subtitulo: str, texto_derecha: str | None = None):
        fila = tk.Frame(padre, bg=COLORES["fondo"])
        izquierda = tk.Frame(fila, bg=COLORES["fondo"])
        izquierda.pack(side="left", fill="x", expand=True)
        ttk.Label(izquierda, text=titulo, style="Titulo.TLabel").pack(anchor="w")
        ttk.Label(izquierda, text=subtitulo, style="Subtitulo.TLabel").pack(anchor="w", pady=(3, 0))
        lbl_derecha = None
        if texto_derecha:
            lbl_derecha = ttk.Label(fila, text=texto_derecha, style="Subtitulo.TLabel")
            lbl_derecha.pack(side="right", anchor="e")
        return fila, lbl_derecha

    def al_mostrar(self) -> None:
        """Se ejecuta cada vez que el usuario entra a esta página."""


# ===========================================================================
# PANEL PRINCIPAL
# ===========================================================================
class PaginaInicio(Pagina):
    def __init__(self, padre, app):
        super().__init__(padre, app)
        cont = tk.Frame(self, bg=COLORES["fondo"])
        cont.pack(fill="both", expand=True, padx=28, pady=22)

        encabezado, self.lbl_fecha = self.crear_encabezado(
            cont,
            "Panel principal",
            "Resumen general del negocio · Barbería Joel, Guayaquil",
            fecha_larga(date.today()),
        )
        encabezado.pack(fill="x")

        # Tarjetas con los totales del mes en curso
        metricas = tk.Frame(cont, bg=COLORES["fondo"])
        metricas.pack(fill="x", pady=(16, 0))
        for columna in range(3):
            metricas.grid_columnconfigure(columna, weight=1, uniform="metrica")

        self.card_ingresos = crear_tarjeta_metrica(metricas, "Ingresos del mes", COLORES["verde"])
        self.card_gastos = crear_tarjeta_metrica(metricas, "Gastos del mes", COLORES["rojo"])
        self.card_resultado = crear_tarjeta_metrica(metricas, "Resultado del mes", COLORES["azul"])
        self.card_ingresos["marco"].grid(row=0, column=0, sticky="ew", padx=(0, 6))
        self.card_gastos["marco"].grid(row=0, column=1, sticky="ew", padx=6)
        self.card_resultado["marco"].grid(row=0, column=2, sticky="ew", padx=(6, 0))

        # Acciones rápidas
        ttk.Label(cont, text="Acciones rápidas", style="Seccion.TLabel").pack(anchor="w", pady=(16, 8))
        acciones = tk.Frame(cont, bg=COLORES["fondo"])
        acciones.pack(fill="x")
        for columna in range(4):
            acciones.grid_columnconfigure(columna, weight=1, uniform="accion")

        accesos = [
            ("Registrar ingreso", "Anote el dinero recibido por un servicio.", COLORES["verde"],
             lambda: app.mostrar_pagina("ingreso")),
            ("Registrar gasto", "Registre una salida de dinero del negocio.", COLORES["rojo"],
             lambda: app.mostrar_pagina("gasto")),
            ("Consultar movimientos", "Filtre y revise los registros guardados.", COLORES["azul"],
             lambda: app.mostrar_pagina("consulta")),
            ("Resumen mensual", "Vea ingresos, gastos y resultado del mes.", COLORES["ambar"],
             lambda: app.mostrar_pagina("resumen")),
        ]
        for indice, (titulo, descripcion, color, comando) in enumerate(accesos):
            tarjeta = crear_tarjeta_accion(acciones, titulo, descripcion, color, comando)
            margen = (0, 6) if indice == 0 else ((6, 0) if indice == 3 else 6)
            tarjeta.grid(row=0, column=indice, sticky="ew", padx=margen)

        # Últimos movimientos
        card_recientes = tk.Frame(
            cont,
            bg=COLORES["blanco"],
            highlightbackground=COLORES["borde"],
            highlightthickness=1,
        )
        card_recientes.pack(fill="x", pady=(14, 0))
        interior = tk.Frame(card_recientes, bg=COLORES["blanco"])
        interior.pack(fill="x", padx=18, pady=14)

        fila_titulo = tk.Frame(interior, bg=COLORES["blanco"])
        fila_titulo.pack(fill="x", pady=(0, 8))
        tk.Label(
            fila_titulo, text="Últimos movimientos registrados", bg=COLORES["blanco"],
            fg=COLORES["texto"], font=(FUENTE, 11, "bold")
        ).pack(side="left")
        self.lbl_recientes_info = tk.Label(
            fila_titulo, text="", bg=COLORES["blanco"], fg=COLORES["texto_suave"],
            font=(FUENTE, 9)
        )
        self.lbl_recientes_info.pack(side="right")

        marco_tabla, self.tabla = crear_tabla(
            interior,
            [
                ("fecha", "Fecha", 110, "center", False),
                ("tipo", "Tipo", 100, "center", False),
                ("concepto", "Concepto", 360, "w", True),
                ("valor", "Valor", 130, "e", False),
            ],
            alto=6,
        )
        marco_tabla.pack(fill="x")
        self.tabla.tag_configure("ingreso", background="#f0fdf4")
        self.tabla.tag_configure("gasto", background="#fef2f2")

    def al_mostrar(self) -> None:
        self.actualizar()

    def _poner_sin_datos(self) -> None:
        for card in (self.card_ingresos, self.card_gastos, self.card_resultado):
            card["franja"].configure(bg="#94a3b8")
            card["valor"].configure(text="—", fg=COLORES["texto_suave"])
            card["nota"].configure(text="Sin conexión con la base de datos")
        self.card_resultado["franja"].configure(bg="#94a3b8")
        self.tabla.delete(*self.tabla.get_children())
        self.tabla.insert("", "end", values=("", "", "Sin conexión con la base de datos", ""), tags=("vacio",))
        self.lbl_recientes_info.configure(text="—")

    def actualizar(self) -> None:
        self.lbl_fecha.configure(text=fecha_larga(date.today()))
        hoy = date.today()
        try:
            resumen = self.bd.resumen_mensual(hoy.year, hoy.month)
            movimientos = self.bd.listar()
        except ErrorBaseDatos as exc:
            if exc.es_conexion:
                self.app.marcar_desconectado()
            self._poner_sin_datos()
            return
        except ValueError:
            self._poner_sin_datos()
            return

        self.app.marcar_conectado()
        periodo = f"{MESES[hoy.month - 1]} de {hoy.year}"

        self.card_ingresos["franja"].configure(bg=COLORES["verde"])
        self.card_ingresos["valor"].configure(text=formatear_dinero(resumen["ingresos"]), fg=COLORES["texto"])
        self.card_ingresos["nota"].configure(text=f"{periodo} · {resumen['num_ingresos']} registro(s)")

        self.card_gastos["franja"].configure(bg=COLORES["rojo"])
        self.card_gastos["valor"].configure(text=formatear_dinero(resumen["gastos"]), fg=COLORES["texto"])
        self.card_gastos["nota"].configure(text=f"{periodo} · {resumen['num_gastos']} registro(s)")

        resultado = resumen["resultado"]
        if resultado > 0:
            color, nota = COLORES["verde"], "Utilidad del mes (ingresos − gastos)"
        elif resultado < 0:
            color, nota = COLORES["rojo"], "Pérdida del mes (ingresos − gastos)"
        else:
            color, nota = "#64748b", "Sin utilidad ni pérdida"
        self.card_resultado["franja"].configure(bg=color)
        self.card_resultado["valor"].configure(
            text=formatear_dinero(resultado),
            fg=color if resultado != 0 else COLORES["texto"],
        )
        self.card_resultado["nota"].configure(text=nota)

        self.tabla.delete(*self.tabla.get_children())
        if not movimientos:
            self.tabla.insert(
                "", "end", values=("", "", "Aún no hay movimientos registrados", ""), tags=("vacio",)
            )
            self.lbl_recientes_info.configure(text="Sin registros")
        else:
            for mov in movimientos[:6]:
                self.tabla.insert(
                    "", "end",
                    values=(
                        formatear_fecha(mov["fecha"]),
                        "Ingreso" if mov["tipo"] == "ingreso" else "Gasto",
                        mov["concepto"],
                        formatear_dinero(mov["valor"]),
                    ),
                    tags=(mov["tipo"],),
                )
            self.lbl_recientes_info.configure(text=f"{len(movimientos)} movimiento(s) en total")


# ===========================================================================
# REGISTRO DE INGRESOS / GASTOS
# ===========================================================================
class PaginaRegistro(Pagina):
    """Formulario para registrar un ingreso o un gasto, según los parámetros."""

    def __init__(
        self,
        padre,
        app,
        tipo: str,
        titulo: str,
        subtitulo: str,
        conceptos: list[str],
        color: str,
        estilo_boton: str,
        texto_boton: str,
        texto_exito: str,
        titulo_reciente: str,
    ):
        super().__init__(padre, app)
        self.tipo = tipo
        self.estilo_boton = estilo_boton
        self.texto_boton = texto_boton
        self.texto_exito = texto_exito
        self.titulo_reciente = titulo_reciente

        cont = tk.Frame(self, bg=COLORES["fondo"])
        cont.pack(fill="both", expand=True, padx=28, pady=22)
        encabezado, _ = self.crear_encabezado(cont, titulo, subtitulo)
        encabezado.pack(fill="x")

        cuerpo = tk.Frame(cont, bg=COLORES["fondo"])
        cuerpo.pack(fill="both", expand=True, pady=(16, 0))

        # ---------------- Formulario ----------------
        card_form = tk.Frame(
            cuerpo,
            bg=COLORES["blanco"],
            width=380,
            highlightbackground=COLORES["borde"],
            highlightthickness=1,
        )
        card_form.pack(side="left", fill="y", padx=(0, 14))
        card_form.pack_propagate(False)

        tk.Frame(card_form, bg=color, height=4).pack(fill="x")
        form = tk.Frame(card_form, bg=COLORES["blanco"])
        form.pack(fill="both", expand=True, padx=24, pady=18)

        tk.Label(
            form,
            text="Datos del ingreso" if tipo == "ingreso" else "Datos del gasto",
            bg=COLORES["blanco"],
            fg=COLORES["texto"],
            font=(FUENTE, 13, "bold"),
            anchor="w",
        ).pack(fill="x", pady=(0, 12))

        # Fecha
        tk.Label(
            form, text="Fecha", bg=COLORES["blanco"], fg=COLORES["texto_medio"],
            font=(FUENTE, 10, "bold"), anchor="w"
        ).pack(fill="x")
        fila_fecha = tk.Frame(form, bg=COLORES["blanco"])
        fila_fecha.pack(fill="x", pady=(4, 2))
        self.var_fecha = tk.StringVar(value=date.today().strftime("%d/%m/%Y"))
        self.entry_fecha = ttk.Entry(fila_fecha, textvariable=self.var_fecha, font=(FUENTE, 11))
        self.entry_fecha.pack(side="left", fill="x", expand=True)
        ttk.Button(fila_fecha, text="Hoy", style="Mini.TButton", command=self._poner_hoy).pack(
            side="left", padx=(6, 0)
        )
        tk.Label(
            form, text="Formato: dd/mm/aaaa", bg=COLORES["blanco"], fg=COLORES["texto_suave"],
            font=(FUENTE, 9), anchor="w"
        ).pack(fill="x", pady=(0, 10))

        # Concepto
        tk.Label(
            form, text="Concepto", bg=COLORES["blanco"], fg=COLORES["texto_medio"],
            font=(FUENTE, 10, "bold"), anchor="w"
        ).pack(fill="x")
        self.var_concepto = tk.StringVar()
        self.entry_concepto = ttk.Combobox(
            form, textvariable=self.var_concepto, values=conceptos, font=(FUENTE, 11)
        )
        self.entry_concepto.pack(fill="x", pady=(4, 2))
        tk.Label(
            form, text="Elija una opción de la lista o escriba el concepto.", bg=COLORES["blanco"],
            fg=COLORES["texto_suave"], font=(FUENTE, 9), anchor="w"
        ).pack(fill="x", pady=(0, 10))

        # Valor
        tk.Label(
            form, text="Valor (en dólares)", bg=COLORES["blanco"], fg=COLORES["texto_medio"],
            font=(FUENTE, 10, "bold"), anchor="w"
        ).pack(fill="x")
        self.var_valor = tk.StringVar()
        self.entry_valor = ttk.Entry(form, textvariable=self.var_valor, font=(FUENTE, 11))
        self.entry_valor.pack(fill="x", pady=(4, 2))
        tk.Label(
            form, text="Solo números mayores que 0 (máximo 2 decimales).",
            bg=COLORES["blanco"], fg=COLORES["texto_suave"], font=(FUENTE, 9), anchor="w",
            justify="left", wraplength=320
        ).pack(fill="x", pady=(0, 8))

        # Mensajes de validación dentro del formulario
        self.lbl_error = tk.Label(
            form, text=" ", bg=COLORES["blanco"], fg=COLORES["rojo"], font=(FUENTE, 9),
            anchor="w", justify="left", wraplength=335
        )
        self.lbl_error.pack(fill="x", pady=(0, 8))

        # Botones
        fila_botones = tk.Frame(form, bg=COLORES["blanco"])
        fila_botones.pack(fill="x")
        ttk.Button(
            fila_botones, text=texto_boton, style=estilo_boton, command=self.guardar
        ).pack(side="left", fill="x", expand=True)
        ttk.Button(
            fila_botones, text="Limpiar", style="Secundario.TButton", command=self.limpiar
        ).pack(side="left", padx=(8, 0))

        tk.Label(
            form, text="Los campos fecha, concepto y valor son obligatorios.", bg=COLORES["blanco"],
            fg=COLORES["texto_suave"], font=(FUENTE, 9), anchor="w"
        ).pack(side="bottom", fill="x", pady=(12, 0))

        for campo in (self.entry_fecha, self.entry_concepto, self.entry_valor):
            campo.bind("<Return>", lambda _evento: self.guardar())

        # ---------------- Tabla de registros recientes ----------------
        card_recientes = tk.Frame(
            cuerpo,
            bg=COLORES["blanco"],
            highlightbackground=COLORES["borde"],
            highlightthickness=1,
        )
        card_recientes.pack(side="left", fill="both", expand=True)
        interior = tk.Frame(card_recientes, bg=COLORES["blanco"])
        interior.pack(fill="both", expand=True, padx=18, pady=16)

        fila_titulo = tk.Frame(interior, bg=COLORES["blanco"])
        fila_titulo.pack(fill="x", pady=(0, 8))
        tk.Label(
            fila_titulo, text=titulo_reciente, bg=COLORES["blanco"], fg=COLORES["texto"],
            font=(FUENTE, 11, "bold")
        ).pack(side="left")
        self.lbl_conteo = tk.Label(
            fila_titulo, text="", bg=COLORES["blanco"], fg=COLORES["texto_suave"], font=(FUENTE, 9)
        )
        self.lbl_conteo.pack(side="right")

        marco_tabla, self.tabla = crear_tabla(
            interior,
            [
                ("fecha", "Fecha", 84, "center", False),
                ("concepto", "Concepto", 225, "w", True),
                ("valor", "Valor", 94, "e", False),
            ],
            alto=12,
        )
        marco_tabla.pack(fill="both", expand=True)

    # ------------------------------------------------------------------
    def al_mostrar(self) -> None:
        self.lbl_error.configure(text=" ")
        self.actualizar_recientes()

    def _poner_hoy(self) -> None:
        self.var_fecha.set(date.today().strftime("%d/%m/%Y"))
        self.lbl_error.configure(text=" ")

    def limpiar(self) -> None:
        self._poner_hoy()
        self.var_concepto.set("")
        self.var_valor.set("")
        self.lbl_error.configure(text=" ")
        self.entry_concepto.focus_set()

    def _error_campo(self, mensaje: str, widget) -> None:
        self.lbl_error.configure(text=mensaje)
        widget.focus_set()

    def guardar(self) -> None:
        self.lbl_error.configure(text=" ")

        try:
            fecha = parsear_fecha(self.var_fecha.get())
        except ValueError as exc:
            self._error_campo(str(exc), self.entry_fecha)
            return

        try:
            concepto = validar_concepto(self.var_concepto.get())
        except ValueError as exc:
            self._error_campo(str(exc), self.entry_concepto)
            return

        try:
            valor = parsear_monto(self.var_valor.get())
        except ValueError as exc:
            self._error_campo(str(exc), self.entry_valor)
            return

        try:
            self.bd.registrar(self.tipo, fecha, concepto, valor)
        except ErrorBaseDatos as exc:
            self.app.mostrar_error(exc, f"No se pudo guardar el {self.tipo}.")
            return

        self.app.marcar_conectado()
        messagebox.showinfo(
            self.texto_exito,
            f"El {self.tipo} de {formatear_dinero(valor)} por «{concepto}» "
            "se guardó correctamente.",
            parent=self,
        )
        self.var_concepto.set("")
        self.var_valor.set("")
        self.lbl_error.configure(text=" ")
        self.actualizar_recientes()
        self.entry_concepto.focus_set()

    def actualizar_recientes(self) -> None:
        try:
            movimientos = self.bd.listar(tipo=self.tipo)[:8]
        except ErrorBaseDatos as exc:
            if exc.es_conexion:
                self.app.marcar_desconectado()
            self.tabla.delete(*self.tabla.get_children())
            self.tabla.insert(
                "", "end", values=("", "Sin conexión con la base de datos", ""), tags=("vacio",)
            )
            self.lbl_conteo.configure(text="—")
            return

        self.app.marcar_conectado()
        self.tabla.delete(*self.tabla.get_children())
        if not movimientos:
            texto = (
                "Aún no hay ingresos registrados"
                if self.tipo == "ingreso"
                else "Aún no hay gastos registrados"
            )
            self.tabla.insert("", "end", values=("", texto, ""), tags=("vacio",))
            self.lbl_conteo.configure(text="Sin registros")
        else:
            for mov in movimientos:
                self.tabla.insert(
                    "", "end",
                    values=(
                        formatear_fecha(mov["fecha"]),
                        mov["concepto"],
                        formatear_dinero(mov["valor"]),
                    ),
                )
            self.lbl_conteo.configure(text=f"{len(movimientos)} registro(s)")


# ===========================================================================
# CONSULTA DE MOVIMIENTOS
# ===========================================================================
class PaginaConsulta(Pagina):
    def __init__(self, padre, app):
        super().__init__(padre, app)
        self._filas: list[dict] = []

        cont = tk.Frame(self, bg=COLORES["fondo"])
        cont.pack(fill="both", expand=True, padx=28, pady=22)
        encabezado, _ = self.crear_encabezado(
            cont,
            "Consultar movimientos",
            "Busque y revise los ingresos y gastos registrados en el negocio.",
        )
        encabezado.pack(fill="x")

        # ---------------- Filtros ----------------
        card_filtros = tk.Frame(
            cont, bg=COLORES["blanco"], highlightbackground=COLORES["borde"], highlightthickness=1
        )
        card_filtros.pack(fill="x", pady=(16, 0))
        interior = tk.Frame(card_filtros, bg=COLORES["blanco"])
        interior.pack(fill="x", padx=18, pady=14)

        tk.Label(
            interior, text="Filtros de búsqueda", bg=COLORES["blanco"], fg=COLORES["texto"],
            font=(FUENTE, 11, "bold")
        ).pack(anchor="w")
        fila = tk.Frame(interior, bg=COLORES["blanco"])
        fila.pack(fill="x", pady=(10, 0))

        def etiqueta(contenedor, texto):
            tk.Label(
                contenedor, text=texto, bg=COLORES["blanco"], fg=COLORES["texto_medio"],
                font=(FUENTE, 9, "bold"), anchor="w"
            ).pack(anchor="w")

        f_tipo = tk.Frame(fila, bg=COLORES["blanco"])
        f_tipo.pack(side="left", padx=(0, 10))
        etiqueta(f_tipo, "Tipo")
        self.var_tipo = tk.StringVar(value="Todos")
        self.combo_tipo = ttk.Combobox(
            f_tipo, textvariable=self.var_tipo, values=("Todos", "Ingresos", "Gastos"),
            state="readonly", width=10, font=(FUENTE, 10)
        )
        self.combo_tipo.pack(pady=(4, 0))

        f_desde = tk.Frame(fila, bg=COLORES["blanco"])
        f_desde.pack(side="left", padx=(0, 10))
        etiqueta(f_desde, "Desde (dd/mm/aaaa)")
        self.var_desde = tk.StringVar()
        self.entry_desde = ttk.Entry(f_desde, textvariable=self.var_desde, width=11, font=(FUENTE, 10))
        self.entry_desde.pack(pady=(4, 0))

        f_hasta = tk.Frame(fila, bg=COLORES["blanco"])
        f_hasta.pack(side="left", padx=(0, 10))
        etiqueta(f_hasta, "Hasta (dd/mm/aaaa)")
        self.var_hasta = tk.StringVar()
        self.entry_hasta = ttk.Entry(f_hasta, textvariable=self.var_hasta, width=11, font=(FUENTE, 10))
        self.entry_hasta.pack(pady=(4, 0))

        f_concepto = tk.Frame(fila, bg=COLORES["blanco"])
        f_concepto.pack(side="left", padx=(0, 10))
        etiqueta(f_concepto, "Concepto")
        self.var_concepto = tk.StringVar()
        self.entry_concepto = ttk.Entry(
            f_concepto, textvariable=self.var_concepto, width=22, font=(FUENTE, 10)
        )
        self.entry_concepto.pack(pady=(4, 0))

        f_botones = tk.Frame(fila, bg=COLORES["blanco"])
        f_botones.pack(side="left", padx=(2, 0), pady=(17, 0))
        ttk.Button(
            f_botones, text="Buscar", style="Primario.TButton",
            command=lambda: self.ejecutar_busqueda(avisar=True)
        ).pack(side="left")
        ttk.Button(
            f_botones, text="Limpiar", style="Secundario.TButton", command=self.limpiar_filtros
        ).pack(side="left", padx=(6, 0))

        for campo in (self.entry_desde, self.entry_hasta, self.entry_concepto):
            campo.bind("<Return>", lambda _evento: self.ejecutar_busqueda(avisar=True))

        # ---------------- Resultados ----------------
        card_resultados = tk.Frame(
            cont, bg=COLORES["blanco"], highlightbackground=COLORES["borde"], highlightthickness=1
        )
        card_resultados.pack(fill="both", expand=True, pady=(14, 0))
        interior_res = tk.Frame(card_resultados, bg=COLORES["blanco"])
        interior_res.pack(fill="both", expand=True, padx=18, pady=14)

        fila_titulo = tk.Frame(interior_res, bg=COLORES["blanco"])
        fila_titulo.pack(fill="x", pady=(0, 8))
        tk.Label(
            fila_titulo, text="Movimientos encontrados", bg=COLORES["blanco"],
            fg=COLORES["texto"], font=(FUENTE, 11, "bold")
        ).pack(side="left")
        self.lbl_conteo = tk.Label(
            fila_titulo, text="", bg=COLORES["blanco"], fg=COLORES["texto_suave"],
            font=(FUENTE, 9)
        )
        self.lbl_conteo.pack(side="left", padx=(10, 0), pady=(3, 0))
        ttk.Button(
            fila_titulo, text="Eliminar seleccionado", style="PeligroSuave.TButton",
            command=self.eliminar_seleccionados
        ).pack(side="right")

        marco_tabla, self.tabla = crear_tabla(
            interior_res,
            [
                ("fecha", "Fecha", 105, "center", False),
                ("tipo", "Tipo", 100, "center", False),
                ("concepto", "Concepto", 360, "w", True),
                ("valor", "Valor", 130, "e", False),
            ],
            alto=9,
            seleccion="extended",
        )
        marco_tabla.pack(fill="both", expand=True)
        self.tabla.tag_configure("ingreso", background="#f0fdf4")
        self.tabla.tag_configure("gasto", background="#fef2f2")

        fila_totales = tk.Frame(interior_res, bg=COLORES["blanco"])
        fila_totales.pack(fill="x", pady=(10, 0))
        self.lbl_total_ingresos = tk.Label(
            fila_totales, text="Ingresos: $0.00", bg=COLORES["blanco"],
            fg=COLORES["verde_oscuro"], font=(FUENTE, 10, "bold")
        )
        self.lbl_total_ingresos.pack(side="left", padx=(0, 18))
        self.lbl_total_gastos = tk.Label(
            fila_totales, text="Gastos: $0.00", bg=COLORES["blanco"],
            fg=COLORES["rojo_oscuro"], font=(FUENTE, 10, "bold")
        )
        self.lbl_total_gastos.pack(side="left", padx=(0, 18))
        self.lbl_total_resultado = tk.Label(
            fila_totales, text="Resultado: $0.00", bg=COLORES["blanco"],
            fg=COLORES["texto"], font=(FUENTE, 10, "bold")
        )
        self.lbl_total_resultado.pack(side="left")

    # ------------------------------------------------------------------
    def al_mostrar(self) -> None:
        self.ejecutar_busqueda(avisar=False)

    def _leer_filtros(self, avisar: bool):
        desde = None
        hasta = None
        if self.var_desde.get().strip():
            try:
                desde = parsear_fecha(self.var_desde.get())
            except ValueError as exc:
                if avisar:
                    messagebox.showwarning("Fecha «Desde» no válida", str(exc), parent=self)
                    self.entry_desde.focus_set()
                return None
        if self.var_hasta.get().strip():
            try:
                hasta = parsear_fecha(self.var_hasta.get())
            except ValueError as exc:
                if avisar:
                    messagebox.showwarning("Fecha «Hasta» no válida", str(exc), parent=self)
                    self.entry_hasta.focus_set()
                return None
        if desde is not None and hasta is not None and desde > hasta:
            if avisar:
                messagebox.showwarning(
                    "Rango de fechas",
                    "La fecha «Desde» no puede ser posterior a la fecha «Hasta».",
                    parent=self,
                )
            return None

        tipo = {"Todos": None, "Ingresos": "ingreso", "Gastos": "gasto"}[self.var_tipo.get()]
        texto = self.var_concepto.get().strip()
        return tipo, desde, hasta, texto

    def _poner_vacio(self, mensaje: str, conteo: str) -> None:
        self.tabla.delete(*self.tabla.get_children())
        self.tabla.insert("", "end", iid="vacio", values=("", "", mensaje, ""), tags=("vacio",))
        self.lbl_conteo.configure(text=conteo)

    def _actualizar_totales(self) -> None:
        ingresos = sum(
            (m["valor"] for m in self._filas if m["tipo"] == "ingreso"), Decimal("0")
        )
        gastos = sum(
            (m["valor"] for m in self._filas if m["tipo"] == "gasto"), Decimal("0")
        )
        resultado = ingresos - gastos
        self.lbl_total_ingresos.configure(text=f"Ingresos: {formatear_dinero(ingresos)}")
        self.lbl_total_gastos.configure(text=f"Gastos: {formatear_dinero(gastos)}")
        if resultado > 0:
            color = COLORES["verde_oscuro"]
        elif resultado < 0:
            color = COLORES["rojo_oscuro"]
        else:
            color = COLORES["texto"]
        self.lbl_total_resultado.configure(
            text=f"Resultado: {formatear_dinero(resultado)}", fg=color
        )

    def ejecutar_busqueda(self, avisar: bool = True) -> None:
        filtros = self._leer_filtros(avisar)
        if filtros is None:
            return
        tipo, desde, hasta, texto = filtros

        try:
            filas = self.bd.listar(tipo=tipo, desde=desde, hasta=hasta, texto=texto)
        except ErrorBaseDatos as exc:
            if exc.es_conexion:
                self.app.marcar_desconectado()
            self._filas = []
            self._poner_vacio("Sin conexión con la base de datos. Verifique que PostgreSQL esté iniciado.", "—")
            self._actualizar_totales()
            if avisar:
                self.app.mostrar_error(exc, "No se pudieron consultar los movimientos.")
            return

        self.app.marcar_conectado()
        self._filas = filas
        self.tabla.delete(*self.tabla.get_children())

        if not filas:
            self._poner_vacio("No se encontraron movimientos con esos filtros.", "0 movimiento(s)")
        else:
            for mov in filas:
                iid = f"{mov['tipo']}-{mov['id']}"
                self.tabla.insert(
                    "", "end", iid=iid,
                    values=(
                        formatear_fecha(mov["fecha"]),
                        "Ingreso" if mov["tipo"] == "ingreso" else "Gasto",
                        mov["concepto"],
                        formatear_dinero(mov["valor"]),
                    ),
                    tags=(mov["tipo"],),
                )
            self.lbl_conteo.configure(text=f"{len(filas)} movimiento(s)")

        self._actualizar_totales()

    def limpiar_filtros(self) -> None:
        self.var_tipo.set("Todos")
        self.var_desde.set("")
        self.var_hasta.set("")
        self.var_concepto.set("")
        self.ejecutar_busqueda(avisar=False)

    def eliminar_seleccionados(self) -> None:
        seleccion = [iid for iid in self.tabla.selection() if iid != "vacio"]
        if not seleccion:
            messagebox.showinfo(
                "Eliminar movimiento",
                "Seleccione en la tabla el movimiento que desea eliminar.",
                parent=self,
            )
            return

        cantidad = len(seleccion)
        if not messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Está seguro de eliminar {cantidad} movimiento(s) seleccionado(s)?\n\n"
            "Esta acción no se puede deshacer.",
            icon="warning",
            parent=self,
        ):
            return

        eliminados = 0
        error = None
        for iid in seleccion:
            try:
                tipo, id_texto = iid.split("-", 1)
                self.bd.eliminar(tipo, int(id_texto))
                eliminados += 1
            except (ErrorBaseDatos, ValueError) as exc:
                error = exc
                break

        self.ejecutar_busqueda(avisar=False)
        if error is not None:
            self.app.mostrar_error(
                error,
                f"Se eliminaron {eliminados} movimiento(s), pero ocurrió un problema con el resto.",
            )
        elif eliminados:
            self.app.marcar_conectado()
            messagebox.showinfo(
                "Movimientos eliminados",
                f"Se eliminó {eliminados} movimiento(s) correctamente.",
                parent=self,
            )


# ===========================================================================
# RESUMEN MENSUAL
# ===========================================================================
class PaginaResumen(Pagina):
    def __init__(self, padre, app):
        super().__init__(padre, app)
        self._resumen: dict | None = None
        self._mensaje_grafico = "Seleccione un periodo y presione Actualizar."

        cont = tk.Frame(self, bg=COLORES["fondo"])
        cont.pack(fill="both", expand=True, padx=28, pady=22)
        encabezado, _ = self.crear_encabezado(
            cont,
            "Resumen mensual",
            "Resultado del periodo = Ingresos totales − Gastos totales.",
        )
        encabezado.pack(fill="x")

        # ---------------- Selección del periodo ----------------
        card_selector = tk.Frame(
            cont, bg=COLORES["blanco"], highlightbackground=COLORES["borde"], highlightthickness=1
        )
        card_selector.pack(fill="x", pady=(16, 0))
        interior_sel = tk.Frame(card_selector, bg=COLORES["blanco"])
        interior_sel.pack(fill="x", padx=18, pady=12)
        fila_sel = tk.Frame(interior_sel, bg=COLORES["blanco"])
        fila_sel.pack(fill="x")

        hoy = date.today()
        tk.Label(
            fila_sel, text="Mes:", bg=COLORES["blanco"], fg=COLORES["texto_medio"],
            font=(FUENTE, 10, "bold")
        ).pack(side="left")
        self.var_mes = tk.StringVar(value=MESES[hoy.month - 1])
        self.combo_mes = ttk.Combobox(
            fila_sel, textvariable=self.var_mes, values=MESES, state="readonly",
            width=12, font=(FUENTE, 10)
        )
        self.combo_mes.pack(side="left", padx=(6, 14))

        tk.Label(
            fila_sel, text="Año:", bg=COLORES["blanco"], fg=COLORES["texto_medio"],
            font=(FUENTE, 10, "bold")
        ).pack(side="left")
        self.anios = [str(a) for a in range(hoy.year - 4, hoy.year + 2)]
        self.var_anio = tk.StringVar(value=str(hoy.year))
        self.combo_anio = ttk.Combobox(
            fila_sel, textvariable=self.var_anio, values=self.anios, state="readonly",
            width=7, font=(FUENTE, 10)
        )
        self.combo_anio.pack(side="left", padx=(6, 14))

        ttk.Button(
            fila_sel, text="Actualizar", style="Primario.TButton",
            command=lambda: self.calcular(avisar=True)
        ).pack(side="left")

        self.lbl_periodo = tk.Label(
            fila_sel, text="", bg=COLORES["blanco"], fg=COLORES["texto_suave"],
            font=(FUENTE, 10)
        )
        self.lbl_periodo.pack(side="right")

        self.combo_mes.bind("<<ComboboxSelected>>", lambda _e: self.calcular(avisar=False))
        self.combo_anio.bind("<<ComboboxSelected>>", lambda _e: self.calcular(avisar=False))

        # ---------------- Tarjetas de totales ----------------
        metricas = tk.Frame(cont, bg=COLORES["fondo"])
        metricas.pack(fill="x", pady=(14, 0))
        for columna in range(3):
            metricas.grid_columnconfigure(columna, weight=1, uniform="metrica_resumen")

        self.card_ingresos = crear_tarjeta_metrica(metricas, "Ingresos totales", COLORES["verde"])
        self.card_gastos = crear_tarjeta_metrica(metricas, "Gastos totales", COLORES["rojo"])
        self.card_resultado = crear_tarjeta_metrica(metricas, "Resultado del periodo", COLORES["azul"])
        self.card_ingresos["marco"].grid(row=0, column=0, sticky="ew", padx=(0, 6))
        self.card_gastos["marco"].grid(row=0, column=1, sticky="ew", padx=6)
        self.card_resultado["marco"].grid(row=0, column=2, sticky="ew", padx=(6, 0))

        # ---------------- Gráfico de comparación ----------------
        card_grafico = tk.Frame(
            cont, bg=COLORES["blanco"], highlightbackground=COLORES["borde"], highlightthickness=1
        )
        card_grafico.pack(fill="both", expand=True, pady=(14, 0))
        interior_graf = tk.Frame(card_grafico, bg=COLORES["blanco"])
        interior_graf.pack(fill="both", expand=True, padx=18, pady=12)

        tk.Label(
            interior_graf, text="Comparación de ingresos y gastos", bg=COLORES["blanco"],
            fg=COLORES["texto"], font=(FUENTE, 11, "bold")
        ).pack(anchor="w")

        self.canvas = tk.Canvas(
            interior_graf, bg=COLORES["blanco"], highlightthickness=0, height=170
        )
        self.canvas.pack(fill="both", expand=True, pady=(4, 0))
        self.canvas.bind("<Configure>", self._al_redimensionar)

        self.lbl_formula = tk.Label(
            interior_graf, text="", bg=COLORES["blanco"], fg=COLORES["texto_medio"],
            font=(FUENTE, 10), anchor="w"
        )
        self.lbl_formula.pack(fill="x", pady=(4, 0))

    # ------------------------------------------------------------------
    def al_mostrar(self) -> None:
        self.calcular(avisar=False)

    def _poner_sin_datos(self) -> None:
        for card in (self.card_ingresos, self.card_gastos, self.card_resultado):
            card["franja"].configure(bg="#94a3b8")
            card["valor"].configure(text="—", fg=COLORES["texto_suave"])
            card["nota"].configure(text="Sin conexión con la base de datos")
        self.lbl_formula.configure(text="")
        self._resumen = None
        self._mensaje_grafico = "No se pudo obtener la información de la base de datos."
        self._dibujar_grafico()

    def calcular(self, avisar: bool = True) -> None:
        try:
            mes = MESES.index(self.var_mes.get()) + 1
            anio = int(self.var_anio.get())
        except (ValueError, TypeError):
            if avisar:
                messagebox.showwarning("Periodo no válido", "Seleccione un mes y un año válidos.", parent=self)
            return

        self.lbl_periodo.configure(text=f"Periodo: {MESES[mes - 1]} de {anio}")

        try:
            resumen = self.bd.resumen_mensual(anio, mes)
        except ErrorBaseDatos as exc:
            if exc.es_conexion:
                self.app.marcar_desconectado()
            self._poner_sin_datos()
            if avisar:
                self.app.mostrar_error(exc, "No se pudo calcular el resumen mensual.")
            return

        self.app.marcar_conectado()
        self._resumen = resumen
        ingresos = resumen["ingresos"]
        gastos = resumen["gastos"]
        resultado = resumen["resultado"]

        self.card_ingresos["franja"].configure(bg=COLORES["verde"])
        self.card_ingresos["valor"].configure(text=formatear_dinero(ingresos), fg=COLORES["texto"])
        self.card_ingresos["nota"].configure(
            text=f"{resumen['num_ingresos']} ingreso(s) registrado(s) en el mes"
        )

        self.card_gastos["franja"].configure(bg=COLORES["rojo"])
        self.card_gastos["valor"].configure(text=formatear_dinero(gastos), fg=COLORES["texto"])
        self.card_gastos["nota"].configure(
            text=f"{resumen['num_gastos']} gasto(s) registrado(s) en el mes"
        )

        if resultado > 0:
            color, nota = COLORES["verde"], "Utilidad del periodo"
        elif resultado < 0:
            color, nota = COLORES["rojo"], "Pérdida del periodo"
        else:
            color, nota = "#64748b", "Sin utilidad ni pérdida en el periodo"
        self.card_resultado["franja"].configure(bg=color)
        self.card_resultado["valor"].configure(
            text=formatear_dinero(resultado),
            fg=color if resultado != 0 else COLORES["texto"],
        )
        self.card_resultado["nota"].configure(text=nota)

        self.lbl_formula.configure(
            text=(
                f"Resultado = Ingresos ({formatear_dinero(ingresos)}) − "
                f"Gastos ({formatear_dinero(gastos)}) = {formatear_dinero(resultado)}"
            )
        )

        if ingresos == 0 and gastos == 0:
            self._mensaje_grafico = "No hay movimientos registrados en este periodo."
        self._dibujar_grafico()

    def _al_redimensionar(self, _evento) -> None:
        if self.canvas.winfo_exists():
            self._dibujar_grafico()

    def _dibujar_grafico(self) -> None:
        canvas = self.canvas
        canvas.delete("all")
        ancho = max(canvas.winfo_width(), 560)
        alto = max(canvas.winfo_height(), 150)

        resumen = self._resumen
        if resumen is None or (resumen["ingresos"] == 0 and resumen["gastos"] == 0):
            canvas.create_text(
                ancho / 2, alto / 2, text=self._mensaje_grafico,
                fill=COLORES["texto_suave"], font=(FUENTE, 10),
            )
            return

        ingresos = float(resumen["ingresos"])
        gastos = float(resumen["gastos"])
        maximo = max(ingresos, gastos, 1.0)

        x0 = 104
        ancho_barra_max = max(ancho - x0 - 140, 80)
        altura_barra = 30
        centro = alto / 2
        y_ingresos = centro - altura_barra - 10
        y_gastos = centro + 10

        def barra(y, etiqueta, valor, color):
            canvas.create_text(
                x0 - 12, y + altura_barra / 2, text=etiqueta, anchor="e",
                fill=COLORES["texto_medio"], font=(FUENTE, 10, "bold"),
            )
            canvas.create_rectangle(
                x0, y, x0 + ancho_barra_max, y + altura_barra,
                fill="#f1f5f9", outline="",
            )
            longitud = ancho_barra_max * (valor / maximo)
            if longitud > 0:
                canvas.create_rectangle(
                    x0, y, x0 + longitud, y + altura_barra,
                    fill=color, outline="",
                )
            canvas.create_text(
                x0 + max(longitud, 0) + 8, y + altura_barra / 2,
                text=formatear_dinero(valor), anchor="w",
                fill=COLORES["texto"], font=(FUENTE, 10, "bold"),
            )

        barra(y_ingresos, "Ingresos", ingresos, COLORES["verde"])
        barra(y_gastos, "Gastos", gastos, COLORES["rojo"])


# ===========================================================================
# RESUMEN DIARIO (ganancias y pérdidas por día)
# ===========================================================================
class PaginaDiario(Pagina):
    def __init__(self, padre, app):
        super().__init__(padre, app)
        self._dia: dict | None = None

        cont = tk.Frame(self, bg=COLORES["fondo"])
        cont.pack(fill="both", expand=True, padx=28, pady=22)
        encabezado, _ = self.crear_encabezado(
            cont,
            "Resumen diario",
            "Ganancia o pérdida de cada día del negocio (ingresos − gastos).",
        )
        encabezado.pack(fill="x")

        # ---------------- Consulta de un día ----------------
        card_dia = tk.Frame(
            cont, bg=COLORES["blanco"], highlightbackground=COLORES["borde"], highlightthickness=1
        )
        card_dia.pack(fill="x", pady=(16, 0))
        interior_dia = tk.Frame(card_dia, bg=COLORES["blanco"])
        interior_dia.pack(fill="x", padx=18, pady=12)
        fila_dia = tk.Frame(interior_dia, bg=COLORES["blanco"])
        fila_dia.pack(fill="x")

        tk.Label(
            fila_dia, text="Fecha:", bg=COLORES["blanco"], fg=COLORES["texto_medio"],
            font=(FUENTE, 10, "bold")
        ).pack(side="left")
        self.var_fecha = tk.StringVar(value=date.today().strftime("%d/%m/%Y"))
        self.entry_fecha = ttk.Entry(fila_dia, textvariable=self.var_fecha, width=12, font=(FUENTE, 10))
        self.entry_fecha.pack(side="left", padx=(6, 6))
        ttk.Button(fila_dia, text="Hoy", style="Mini.TButton", command=self._poner_hoy).pack(
            side="left", padx=(0, 8)
        )
        ttk.Button(
            fila_dia, text="Consultar día", style="Primario.TButton",
            command=lambda: self.consultar_dia(avisar=True)
        ).pack(side="left")

        self.lbl_dia = tk.Label(
            fila_dia, text="", bg=COLORES["blanco"], fg=COLORES["texto_suave"], font=(FUENTE, 10)
        )
        self.lbl_dia.pack(side="right")
        self.entry_fecha.bind("<Return>", lambda _evento: self.consultar_dia(avisar=True))

        # ---------------- Tarjetas del día ----------------
        metricas = tk.Frame(cont, bg=COLORES["fondo"])
        metricas.pack(fill="x", pady=(14, 0))
        for columna in range(3):
            metricas.grid_columnconfigure(columna, weight=1, uniform="metrica_diaria")

        self.card_ingresos = crear_tarjeta_metrica(metricas, "Ingresos del día", COLORES["verde"])
        self.card_gastos = crear_tarjeta_metrica(metricas, "Gastos del día", COLORES["rojo"])
        self.card_resultado = crear_tarjeta_metrica(metricas, "Resultado del día", COLORES["azul"])
        self.card_ingresos["marco"].grid(row=0, column=0, sticky="ew", padx=(0, 6))
        self.card_gastos["marco"].grid(row=0, column=1, sticky="ew", padx=6)
        self.card_resultado["marco"].grid(row=0, column=2, sticky="ew", padx=(6, 0))

        # ---------------- Detalle diario del mes ----------------
        card_tabla = tk.Frame(
            cont, bg=COLORES["blanco"], highlightbackground=COLORES["borde"], highlightthickness=1
        )
        card_tabla.pack(fill="both", expand=True, pady=(14, 0))
        interior_tabla = tk.Frame(card_tabla, bg=COLORES["blanco"])
        interior_tabla.pack(fill="both", expand=True, padx=18, pady=13)

        fila_titulo = tk.Frame(interior_tabla, bg=COLORES["blanco"])
        fila_titulo.pack(fill="x", pady=(0, 8))

        hoy = date.today()
        self.lbl_mes_tabla = tk.Label(
            fila_titulo, text="", bg=COLORES["blanco"], fg=COLORES["texto"],
            font=(FUENTE, 11, "bold")
        )
        self.lbl_mes_tabla.pack(side="left")

        controles = tk.Frame(fila_titulo, bg=COLORES["blanco"])
        controles.pack(side="right")
        tk.Label(
            controles, text="Mes:", bg=COLORES["blanco"], fg=COLORES["texto_medio"],
            font=(FUENTE, 9, "bold")
        ).pack(side="left")
        self.var_mes = tk.StringVar(value=MESES[hoy.month - 1])
        self.combo_mes = ttk.Combobox(
            controles, textvariable=self.var_mes, values=MESES, state="readonly",
            width=10, font=(FUENTE, 9)
        )
        self.combo_mes.pack(side="left", padx=(5, 12))
        tk.Label(
            controles, text="Año:", bg=COLORES["blanco"], fg=COLORES["texto_medio"],
            font=(FUENTE, 9, "bold")
        ).pack(side="left")
        self.anios = [str(a) for a in range(hoy.year - 4, hoy.year + 2)]
        self.var_anio = tk.StringVar(value=str(hoy.year))
        self.combo_anio = ttk.Combobox(
            controles, textvariable=self.var_anio, values=self.anios, state="readonly",
            width=6, font=(FUENTE, 9)
        )
        self.combo_anio.pack(side="left", padx=(5, 0))

        self.combo_mes.bind("<<ComboboxSelected>>", lambda _e: self.actualizar_mes(avisar=False))
        self.combo_anio.bind("<<ComboboxSelected>>", lambda _e: self.actualizar_mes(avisar=False))

        marco_tabla, self.tabla = crear_tabla(
            interior_tabla,
            [
                ("fecha", "Día", 105, "center", False),
                ("ingresos", "Ingresos", 120, "e", True),
                ("gastos", "Gastos", 120, "e", True),
                ("resultado", "Resultado", 125, "e", True),
                ("estado", "Estado del día", 170, "center", True),
            ],
            alto=6,
        )
        marco_tabla.pack(fill="both", expand=True)
        self.tabla.tag_configure("ganancia", background="#f0fdf4")
        self.tabla.tag_configure("perdida", background="#fef2f2")
        self.tabla.tag_configure("equilibrio", background=COLORES["blanco"])

        self.lbl_totales_mes = tk.Label(
            interior_tabla, text="", bg=COLORES["blanco"], fg=COLORES["texto_medio"],
            font=(FUENTE, 9, "bold"), anchor="w"
        )
        self.lbl_totales_mes.pack(fill="x", pady=(8, 0))

    # ------------------------------------------------------------------
    def al_mostrar(self) -> None:
        self.actualizar_dia(avisar=False)
        self.actualizar_mes(avisar=False)

    def _poner_hoy(self) -> None:
        self.var_fecha.set(date.today().strftime("%d/%m/%Y"))
        self.consultar_dia(avisar=True)

    def consultar_dia(self, avisar: bool = True) -> None:
        """Consulta el día escrito y sincroniza la tabla con su mes y año."""
        try:
            dia = parsear_fecha(self.var_fecha.get())
        except ValueError as exc:
            if avisar:
                messagebox.showwarning("Fecha no válida", str(exc), parent=self)
                self.entry_fecha.focus_set()
            return
        self.var_mes.set(MESES[dia.month - 1])
        self.var_anio.set(str(dia.year))
        self.actualizar_dia(avisar=avisar, fecha=dia)
        self.actualizar_mes(avisar=False)

    def _poner_dia_sin_datos(self, motivo: str) -> None:
        self._dia = None
        for card in (self.card_ingresos, self.card_gastos):
            card["franja"].configure(bg="#94a3b8")
            card["valor"].configure(text="—", fg=COLORES["texto_suave"])
            card["nota"].configure(text=motivo)
        self.card_resultado["franja"].configure(bg="#94a3b8")
        self.card_resultado["valor"].configure(text="—", fg=COLORES["texto_suave"])
        self.card_resultado["nota"].configure(text=motivo)

    def actualizar_dia(self, avisar: bool = False, fecha: date | None = None) -> None:
        if fecha is None:
            try:
                fecha = parsear_fecha(self.var_fecha.get())
            except ValueError as exc:
                self.lbl_dia.configure(text="")
                self._poner_dia_sin_datos("Escriba una fecha válida (dd/mm/aaaa)")
                if avisar:
                    messagebox.showwarning("Fecha no válida", str(exc), parent=self)
                    self.entry_fecha.focus_set()
                return

        self.lbl_dia.configure(text=f"Día consultado: {fecha_larga(fecha)}")
        try:
            resumen = self.bd.resumen_dia(fecha)
        except ErrorBaseDatos as exc:
            if exc.es_conexion:
                self.app.marcar_desconectado()
            self._poner_dia_sin_datos("Sin conexión con la base de datos")
            if avisar:
                self.app.mostrar_error(exc, "No se pudo calcular el resumen del día.")
            return

        self.app.marcar_conectado()
        self._dia = resumen

        self.card_ingresos["franja"].configure(bg=COLORES["verde"])
        self.card_ingresos["valor"].configure(
            text=formatear_dinero(resumen["ingresos"]), fg=COLORES["texto"]
        )
        self.card_ingresos["nota"].configure(
            text=f"{resumen['num_ingresos']} ingreso(s) registrado(s)"
        )

        self.card_gastos["franja"].configure(bg=COLORES["rojo"])
        self.card_gastos["valor"].configure(
            text=formatear_dinero(resumen["gastos"]), fg=COLORES["texto"]
        )
        self.card_gastos["nota"].configure(
            text=f"{resumen['num_gastos']} gasto(s) registrado(s)"
        )

        resultado = resumen["resultado"]
        if resultado > 0:
            color, nota = COLORES["verde"], "Ganancia del día"
        elif resultado < 0:
            color, nota = COLORES["rojo"], "Pérdida del día"
        else:
            color, nota = "#64748b", "Sin ganancia ni pérdida"
        self.card_resultado["franja"].configure(bg=color)
        self.card_resultado["valor"].configure(
            text=formatear_dinero(resultado),
            fg=color if resultado != 0 else COLORES["texto"],
        )
        self.card_resultado["nota"].configure(text=nota)

    def actualizar_mes(self, avisar: bool = False) -> None:
        try:
            mes = MESES.index(self.var_mes.get()) + 1
            anio = int(self.var_anio.get())
        except (ValueError, TypeError):
            if avisar:
                messagebox.showwarning("Periodo no válido", "Seleccione un mes y un año válidos.", parent=self)
            return

        self.lbl_mes_tabla.configure(text=f"Detalle diario de {MESES[mes - 1]} de {anio}")

        try:
            filas = self.bd.resumen_diario(anio, mes)
        except ErrorBaseDatos as exc:
            if exc.es_conexion:
                self.app.marcar_desconectado()
            self.tabla.delete(*self.tabla.get_children())
            self.tabla.insert(
                "", "end", iid="vacio",
                values=("", "", "", "", "Sin conexión con la base de datos"),
                tags=("vacio",),
            )
            self.lbl_totales_mes.configure(text="Totales del mes: —")
            if avisar:
                self.app.mostrar_error(exc, "No se pudo calcular el detalle diario del mes.")
            return

        self.app.marcar_conectado()
        self.tabla.delete(*self.tabla.get_children())
        if not filas:
            self.tabla.insert(
                "", "end", iid="vacio",
                values=("", "", "", "", "No hay movimientos registrados en este mes."),
                tags=("vacio",),
            )
            self.lbl_totales_mes.configure(text="Totales del mes: sin movimientos registrados.")
            return

        total_ingresos = Decimal("0")
        total_gastos = Decimal("0")
        for fila in filas:
            resultado = fila["resultado"]
            total_ingresos += fila["ingresos"]
            total_gastos += fila["gastos"]
            if resultado > 0:
                estado, etiqueta = "Ganancia", "ganancia"
            elif resultado < 0:
                estado, etiqueta = "Pérdida", "perdida"
            else:
                estado, etiqueta = "Sin ganancia ni pérdida", "equilibrio"
            self.tabla.insert(
                "", "end",
                values=(
                    formatear_fecha(fila["fecha"]),
                    formatear_dinero(fila["ingresos"]),
                    formatear_dinero(fila["gastos"]),
                    formatear_dinero(resultado),
                    estado,
                ),
                tags=(etiqueta,),
            )

        resultado_mes = total_ingresos - total_gastos
        self.lbl_totales_mes.configure(
            text=(
                f"Totales del mes: Ingresos {formatear_dinero(total_ingresos)} · "
                f"Gastos {formatear_dinero(total_gastos)} · "
                f"Resultado {formatear_dinero(resultado_mes)}"
            )
        )
