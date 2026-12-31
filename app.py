"""Sistema de registro contable simplificado para Barbería Joel.

Punto de entrada de la aplicación de escritorio:
    python app.py

La interfaz está hecha con Tkinter, la información se guarda en PostgreSQL y
la conexión se realiza con Psycopg2 (ver db.py).
"""
from __future__ import annotations

import ctypes
import subprocess
import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

from config import (
    CONFIG_PATH,
    CONGELADO,
    ErrorConfiguracion,
    cargar_configuracion,
)
from db import BaseDatos, ErrorBaseDatos
from tema import COLORES, FUENTE, aplicar_estilos
from vistas import (
    CONCEPTOS_GASTO,
    CONCEPTOS_INGRESO,
    PaginaConsulta,
    PaginaDiario,
    PaginaInicio,
    PaginaRegistro,
    PaginaResumen,
)


class Aplicacion(tk.Tk):
    def __init__(self, config: dict):
        super().__init__()
        self.config_db = config
        self.bd = BaseDatos(config)
        self.conectado = False
        self.pagina_actual: str | None = None
        self.paginas: dict[str, tk.Frame] = {}
        self.botones_nav: dict[str, tk.Button] = {}

        self.title("Barbería Joel · Sistema de registro contable")
        self.configure(bg=COLORES["fondo"])
        self._aplicar_icono()
        aplicar_estilos(self)

        self._construir_interfaz()
        self._crear_paginas()
        self._ajustar_ventana()
        self.protocol("WM_DELETE_WINDOW", self._al_cerrar)

        self.mostrar_pagina("inicio", actualizar=False)
        self.after(150, self._iniciar_conexion)

    # ------------------------------------------------------------------
    # Construcción de la ventana
    # ------------------------------------------------------------------
    def _aplicar_icono(self) -> None:
        try:
            base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
            icono = base / "recursos" / "barberia.ico"
            if icono.exists():
                self.iconbitmap(str(icono))
        except tk.TclError:
            pass

    def _construir_interfaz(self) -> None:
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # Barra lateral
        sidebar = tk.Frame(self, bg=COLORES["sidebar"], width=235)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)
        sidebar.pack_propagate(False)

        marca = tk.Frame(sidebar, bg=COLORES["sidebar"])
        marca.pack(fill="x", padx=22, pady=(24, 0))
        tk.Label(
            marca, text="BARBERÍA", bg=COLORES["sidebar"], fg="#94a3b8",
            font=(FUENTE, 10, "bold")
        ).pack(anchor="w")
        tk.Label(
            marca, text="JOEL", bg=COLORES["sidebar"], fg=COLORES["dorado"],
            font=(FUENTE, 28, "bold")
        ).pack(anchor="w")
        tk.Label(
            marca, text="Registro contable simplificado", bg=COLORES["sidebar"],
            fg="#cbd5e1", font=(FUENTE, 9)
        ).pack(anchor="w", pady=(2, 0))

        tk.Frame(sidebar, bg="#1e293b", height=1).pack(fill="x", padx=22, pady=(16, 14))
        tk.Label(
            sidebar, text="MENÚ PRINCIPAL", bg=COLORES["sidebar"], fg="#64748b",
            font=(FUENTE, 8, "bold")
        ).pack(anchor="w", padx=24, pady=(0, 6))

        navegacion = [
            ("inicio", "Panel principal"),
            ("ingreso", "Registrar ingreso"),
            ("gasto", "Registrar gasto"),
            ("consulta", "Consultar movimientos"),
            ("diario", "Resumen diario"),
            ("resumen", "Resumen mensual"),
        ]
        for clave, texto in navegacion:
            boton = tk.Button(
                sidebar,
                text=texto,
                command=lambda c=clave: self.mostrar_pagina(c),
                anchor="w",
                padx=24,
                pady=11,
                bg=COLORES["sidebar"],
                fg="#cbd5e1",
                activebackground=COLORES["sidebar_hover"],
                activeforeground=COLORES["dorado"],
                bd=0,
                relief="flat",
                highlightthickness=0,
                font=(FUENTE, 10),
                cursor="hand2",
                takefocus=False,
            )
            boton.pack(fill="x")
            boton.bind("<Enter>", lambda _e, c=clave: self._pasar_mouse_nav(c, True))
            boton.bind("<Leave>", lambda _e, c=clave: self._pasar_mouse_nav(c, False))
            self.botones_nav[clave] = boton

        # Pie de la barra lateral: estado de la conexión
        pie = tk.Frame(sidebar, bg=COLORES["sidebar"])
        pie.pack(side="bottom", fill="x", padx=20, pady=18)
        tk.Frame(pie, bg="#1e293b", height=1).pack(fill="x", pady=(0, 12))
        self.lbl_estado = tk.Label(
            pie,
            text="●  Comprobando conexión...",
            bg=COLORES["sidebar"],
            fg="#94a3b8",
            font=(FUENTE, 9),
            anchor="w",
            justify="left",
        )
        self.lbl_estado.pack(fill="x")
        tk.Label(
            pie,
            text=f"Base de datos: {self.config_db['dbname']}",
            bg=COLORES["sidebar"],
            fg="#64748b",
            font=(FUENTE, 8),
            anchor="w",
        ).pack(fill="x", pady=(4, 0))
        tk.Label(
            pie,
            text="Sistema v1.0 · Guayaquil, Ecuador",
            bg=COLORES["sidebar"],
            fg="#64748b",
            font=(FUENTE, 8),
            anchor="w",
        ).pack(fill="x", pady=(2, 0))

        # Área de contenido
        self.contenedor = tk.Frame(self, bg=COLORES["fondo"])
        self.contenedor.grid(row=0, column=1, sticky="nsew")
        self.contenedor.grid_rowconfigure(0, weight=1)
        self.contenedor.grid_columnconfigure(0, weight=1)

    def _crear_paginas(self) -> None:
        paginas = {
            "inicio": PaginaInicio(self.contenedor, self),
            "ingreso": PaginaRegistro(
                self.contenedor,
                self,
                tipo="ingreso",
                titulo="Registrar ingreso",
                subtitulo="Anote el dinero recibido por los servicios prestados en la barbería.",
                conceptos=CONCEPTOS_INGRESO,
                color=COLORES["verde"],
                estilo_boton="Exito.TButton",
                texto_boton="Guardar ingreso",
                texto_exito="Ingreso registrado",
                titulo_reciente="Ingresos recientes",
            ),
            "gasto": PaginaRegistro(
                self.contenedor,
                self,
                tipo="gasto",
                titulo="Registrar gasto",
                subtitulo="Registre el dinero utilizado en el funcionamiento del negocio.",
                conceptos=CONCEPTOS_GASTO,
                color=COLORES["rojo"],
                estilo_boton="Peligro.TButton",
                texto_boton="Guardar gasto",
                texto_exito="Gasto registrado",
                titulo_reciente="Gastos recientes",
            ),
            "consulta": PaginaConsulta(self.contenedor, self),
            "diario": PaginaDiario(self.contenedor, self),
            "resumen": PaginaResumen(self.contenedor, self),
        }
        for clave, pagina in paginas.items():
            pagina.grid(row=0, column=0, sticky="nsew")
            self.paginas[clave] = pagina

    def _ajustar_ventana(self) -> None:
        """Centra la ventana dentro del área útil de la pantalla."""
        self.update_idletasks()
        try:
            from ctypes import wintypes

            rect = wintypes.RECT()
            ctypes.windll.user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(rect), 0)
            izq, arriba = rect.left, rect.top
            disp_ancho = rect.right - rect.left
            disp_alto = rect.bottom - rect.top
        except Exception:
            izq = arriba = 0
            disp_ancho = self.winfo_screenwidth()
            disp_alto = self.winfo_screenheight()

        ancho = min(1180, max(1000, disp_ancho - 40))
        alto = min(705, max(640, disp_alto - 20))
        self.minsize(min(1024, ancho), min(630, alto))
        x = izq + max((disp_ancho - ancho) // 2, 0)
        y = arriba + max((disp_alto - alto) // 2, 0)
        self.geometry(f"{ancho}x{alto}+{x}+{y}")

    # ------------------------------------------------------------------
    # Navegación
    # ------------------------------------------------------------------
    def _pasar_mouse_nav(self, clave: str, dentro: bool) -> None:
        if clave == self.pagina_actual:
            return
        self.botones_nav[clave].configure(
            bg=COLORES["sidebar_hover"] if dentro else COLORES["sidebar"]
        )

    def mostrar_pagina(self, clave: str, actualizar: bool = True) -> None:
        if clave not in self.paginas:
            return
        self.pagina_actual = clave
        self.paginas[clave].tkraise()
        for nombre, boton in self.botones_nav.items():
            if nombre == clave:
                boton.configure(
                    bg=COLORES["sidebar_activo"],
                    fg=COLORES["dorado"],
                    activebackground=COLORES["sidebar_activo"],
                )
            else:
                boton.configure(
                    bg=COLORES["sidebar"],
                    fg="#cbd5e1",
                    activebackground=COLORES["sidebar_hover"],
                )
        if actualizar:
            self.paginas[clave].al_mostrar()

    # ------------------------------------------------------------------
    # Conexión con la base de datos
    # ------------------------------------------------------------------
    def marcar_conectado(self) -> None:
        self.conectado = True
        self.lbl_estado.configure(text="●  PostgreSQL conectado", fg="#4ade80")

    def marcar_desconectado(self) -> None:
        self.conectado = False
        self.lbl_estado.configure(text="●  Sin conexión a PostgreSQL", fg="#f87171")

    def _iniciar_conexion(self) -> None:
        try:
            self.bd.asegurar_esquema()
        except ErrorBaseDatos as exc:
            self.marcar_desconectado()
            self.paginas[self.pagina_actual].al_mostrar()
            messagebox.showerror(
                "No se pudo conectar con la base de datos",
                f"{exc}\n\nLa aplicación se abrió, pero los datos no podrán guardarse "
                "ni consultarse hasta que la conexión funcione.\n\n"
                "Si es la primera vez que la usa, abra «Configurar conexión» en el "
                "menú Inicio (en la versión instalada) y compruebe los datos de "
                "PostgreSQL.",
                parent=self,
            )
            return
        self.marcar_conectado()
        self.paginas[self.pagina_actual].al_mostrar()

    def mostrar_error(self, exc: Exception, contexto: str | None = None) -> None:
        if getattr(exc, "es_conexion", False):
            self.marcar_desconectado()
        mensaje = str(exc)
        if contexto:
            mensaje = f"{contexto}\n\n{mensaje}"
        messagebox.showerror("Error", mensaje, parent=self)

    def _al_cerrar(self) -> None:
        try:
            self.bd.cerrar()
        finally:
            self.destroy()


def _abrir_configurador() -> bool:
    """En la versión instalada abre el asistente de conexión si aún no hay configuración."""
    if not CONGELADO:
        return False
    exe = Path(sys.executable).with_name("ConfigurarBarberia.exe")
    if not exe.exists():
        return False
    try:
        subprocess.Popen([str(exe)], cwd=str(exe.parent))
    except OSError:
        return False
    return True


def main() -> None:
    # Primera ejecución de la versión instalada: se abre el asistente para
    # guardar la conexión y preparar la base de datos.
    if CONGELADO and not CONFIG_PATH.exists() and _abrir_configurador():
        return

    try:
        config = cargar_configuracion()
    except ErrorConfiguracion as exc:
        raiz = tk.Tk()
        raiz.withdraw()
        messagebox.showerror(
            "Error de configuración",
            f"{exc}\n\nAbra «Configurar conexión» o revise el archivo config.json "
            "de la aplicación.",
        )
        raiz.destroy()
        return

    app = Aplicacion(config)
    app.mainloop()


if __name__ == "__main__":
    main()
