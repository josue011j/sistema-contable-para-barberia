"""Asistente para configurar la conexión a PostgreSQL.

Se usa en dos casos:
- En una computadora nueva, para guardar los datos de conexión (host, puerto,
  base de datos, usuario y contraseña) y crear automáticamente la base de
  datos y las tablas del sistema.
- Si cambió la contraseña de PostgreSQL, para actualizar la configuración.

En la versión instalada se abre desde el acceso directo
"Configurar conexión a PostgreSQL". También se puede ejecutar con:
    python configurador.py
"""
from __future__ import annotations

import subprocess
import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

import psycopg2

from config import (
    CONGELADO,
    ErrorConfiguracion,
    cargar_configuracion,
    guardar_configuracion,
)
from setup_db import preparar_base_datos
from tema import COLORES, FUENTE, aplicar_estilos

CONTRASENAS_DE_EJEMPLO = ("", "CAMBIAR_POR_TU_CONTRASENA", "TU_CONTRASENA_DE_POSTGRESQL")


def _ruta_recurso(nombre: str) -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base / nombre


class VentanaConfiguracion(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Configurar conexión · Barbería Joel")
        self.configure(bg=COLORES["fondo"])
        aplicar_estilos(self)
        self._aplicar_icono()
        self.listo = False

        try:
            self._datos_iniciales = cargar_configuracion()
            if self._datos_iniciales["password"].strip() in CONTRASENAS_DE_EJEMPLO:
                self._datos_iniciales["password"] = ""
        except ErrorConfiguracion:
            self._datos_iniciales = {
                "host": "localhost",
                "port": 5432,
                "dbname": "barberia_joel",
                "user": "postgres",
                "password": "",
            }

        self._construir_interfaz()
        self._centrar()
        self.protocol("WM_DELETE_WINDOW", self.destroy)

    # ------------------------------------------------------------------
    def _aplicar_icono(self) -> None:
        try:
            icono = _ruta_recurso(Path("recursos") / "barberia.ico")
            if icono.exists():
                self.iconbitmap(str(icono))
        except tk.TclError:
            pass

    def _centrar(self) -> None:
        self.update_idletasks()
        ancho, alto = 660, 690
        pantalla_ancho = self.winfo_screenwidth()
        pantalla_alto = self.winfo_screenheight()
        x = max((pantalla_ancho - ancho) // 2, 0)
        y = max((pantalla_alto - alto) // 2, 0)
        self.geometry(f"{ancho}x{alto}+{x}+{y}")
        self.minsize(620, 640)

    def _construir_interfaz(self) -> None:
        # Encabezado
        cabecera = tk.Frame(self, bg=COLORES["sidebar"])
        cabecera.pack(fill="x")
        interior_cab = tk.Frame(cabecera, bg=COLORES["sidebar"])
        interior_cab.pack(fill="x", padx=26, pady=(18, 16))
        tk.Label(
            interior_cab, text="BARBERÍA", bg=COLORES["sidebar"], fg="#94a3b8",
            font=(FUENTE, 9, "bold"),
        ).pack(anchor="w")
        tk.Label(
            interior_cab, text="JOEL", bg=COLORES["sidebar"], fg=COLORES["dorado"],
            font=(FUENTE, 24, "bold"),
        ).pack(anchor="w")
        tk.Label(
            interior_cab, text="Configuración de la conexión a PostgreSQL",
            bg=COLORES["sidebar"], fg="#e2e8f0", font=(FUENTE, 10),
        ).pack(anchor="w", pady=(2, 0))

        cont = tk.Frame(self, bg=COLORES["fondo"])
        cont.pack(fill="both", expand=True, padx=22, pady=16)

        tk.Label(
            cont,
            text=(
                "Escriba los datos de conexión de PostgreSQL. Si la base de datos "
                "todavía no existe, el asistente la crea junto con las tablas "
                "«ingresos» y «gastos»."
            ),
            bg=COLORES["fondo"], fg=COLORES["texto_medio"], font=(FUENTE, 10),
            justify="left", anchor="w", wraplength=590,
        ).pack(fill="x", pady=(0, 10))

        # Tarjeta del formulario
        card = tk.Frame(
            cont, bg=COLORES["blanco"], highlightbackground=COLORES["borde"],
            highlightthickness=1,
        )
        card.pack(fill="x")
        form = tk.Frame(card, bg=COLORES["blanco"])
        form.pack(fill="x", padx=22, pady=14)
        form.grid_columnconfigure(0, weight=1, uniform="campos")
        form.grid_columnconfigure(1, weight=1, uniform="campos")

        self.var_host = tk.StringVar(value=str(self._datos_iniciales["host"]))
        self.var_puerto = tk.StringVar(value=str(self._datos_iniciales["port"]))
        self.var_bd = tk.StringVar(value=str(self._datos_iniciales["dbname"]))
        self.var_usuario = tk.StringVar(value=str(self._datos_iniciales["user"]))
        self.var_password = tk.StringVar(value=str(self._datos_iniciales["password"]))
        self.var_mostrar = tk.BooleanVar(value=False)

        def etiqueta(texto: str, fila: int, columna: int, colspan: int = 1,
                     padx=(0, 0), pady=(0, 3)):
            tk.Label(
                form, text=texto, bg=COLORES["blanco"], fg=COLORES["texto_medio"],
                font=(FUENTE, 10, "bold"), anchor="w",
            ).grid(
                row=fila, column=columna, columnspan=colspan, sticky="w",
                padx=padx, pady=pady,
            )

        def campo(variable, fila, columna, colspan=1, mostrar=None, padx=(0, 0)):
            entry = ttk.Entry(
                form, textvariable=variable, font=(FUENTE, 10), show=mostrar or "",
            )
            entry.grid(
                row=fila, column=columna, columnspan=colspan, sticky="ew",
                padx=padx, pady=(0, 10), ipady=2,
            )
            return entry

        etiqueta("Servidor:", 0, 0, padx=(0, 10))
        etiqueta("Puerto:", 0, 1, padx=(10, 0))
        self.entry_host = campo(self.var_host, 1, 0, padx=(0, 10))
        self.entry_puerto = campo(self.var_puerto, 1, 1, padx=(10, 0))

        etiqueta("Base de datos:", 2, 0, padx=(0, 10), pady=(2, 3))
        etiqueta("Usuario de PostgreSQL:", 2, 1, padx=(10, 0), pady=(2, 3))
        self.entry_bd = campo(self.var_bd, 3, 0, padx=(0, 10))
        self.entry_usuario = campo(self.var_usuario, 3, 1, padx=(10, 0))

        etiqueta("Contraseña:", 4, 0, colspan=2, pady=(2, 3))
        self.entry_password = campo(self.var_password, 5, 0, colspan=2, mostrar="•")

        self.chk_mostrar = tk.Checkbutton(
            form, text="Mostrar contraseña", variable=self.var_mostrar,
            command=self._alternar_password, bg=COLORES["blanco"],
            fg=COLORES["texto_suave"], activebackground=COLORES["blanco"],
            activeforeground=COLORES["texto_medio"], selectcolor=COLORES["blanco"],
            font=(FUENTE, 9), cursor="hand2", bd=0, highlightthickness=0,
            takefocus=False,
        )
        self.chk_mostrar.grid(row=6, column=0, columnspan=2, sticky="w", pady=(0, 4))

        tk.Label(
            form,
            text=(
                "El servidor y el puerto se muestran al abrir pgAdmin o al instalar "
                "PostgreSQL (normalmente localhost y 5432). El usuario habitual es postgres."
            ),
            bg=COLORES["blanco"], fg=COLORES["texto_suave"], font=(FUENTE, 9),
            justify="left", anchor="w", wraplength=560,
        ).grid(row=7, column=0, columnspan=2, sticky="w")

        # Botones
        botones = tk.Frame(cont, bg=COLORES["fondo"])
        botones.pack(fill="x", pady=(12, 0))
        self.btn_probar = ttk.Button(
            botones, text="Probar conexión", style="Secundario.TButton",
            command=self.probar_conexion,
        )
        self.btn_probar.pack(side="left")
        self.btn_guardar = ttk.Button(
            botones, text="Guardar y preparar base de datos", style="Exito.TButton",
            command=self.guardar_y_preparar,
        )
        self.btn_guardar.pack(side="left", padx=(10, 0))

        # Pie con botón para abrir la aplicación (se reserva primero el fondo)
        pie = tk.Frame(cont, bg=COLORES["fondo"])
        pie.pack(side="bottom", fill="x")
        self.btn_abrir = ttk.Button(
            pie, text="Abrir Barbería Joel", style="Primario.TButton",
            command=self.abrir_aplicacion, state="disabled",
        )
        self.btn_abrir.pack(side="right")
        ttk.Button(
            pie, text="Cerrar", style="Secundario.TButton", command=self.destroy,
        ).pack(side="right", padx=(0, 10))
        tk.Label(
            pie, text="Sistema v1.0 · Barbería Joel, Guayaquil",
            bg=COLORES["fondo"], fg=COLORES["texto_suave"], font=(FUENTE, 8),
        ).pack(side="left")

        # Estado de las operaciones
        self.lbl_estado = tk.Label(
            cont, text="Complete los datos y presione «Guardar y preparar base de datos».",
            bg=COLORES["fondo"], fg=COLORES["texto_suave"], font=(FUENTE, 9),
            justify="left", anchor="w", wraplength=590,
        )
        self.lbl_estado.pack(fill="x", pady=(10, 8))

        for entry in (self.entry_host, self.entry_puerto, self.entry_bd,
                      self.entry_usuario, self.entry_password):
            entry.bind("<Return>", lambda _e: self.guardar_y_preparar())

        self.entry_host.focus_set()

    # ------------------------------------------------------------------
    def _alternar_password(self) -> None:
        self.entry_password.configure(show="" if self.var_mostrar.get() else "•")

    def _ocupado(self, ocupado: bool) -> None:
        estado = "disabled" if ocupado else "normal"
        self.btn_probar.configure(state=estado)
        self.btn_guardar.configure(state=estado)
        if ocupado:
            self.btn_abrir.configure(state="disabled")
        elif self.listo:
            self.btn_abrir.configure(state="normal")
        self.update_idletasks()

    def _mostrar_estado(self, texto: str, tipo: str = "info") -> None:
        colores = {
            "info": COLORES["texto_suave"],
            "ok": COLORES["verde_oscuro"],
            "error": COLORES["rojo_oscuro"],
        }
        self.lbl_estado.configure(text=texto, fg=colores.get(tipo, COLORES["texto_suave"]))

    def _leer_campos(self) -> dict | None:
        host = self.var_host.get().strip()
        puerto_texto = self.var_puerto.get().strip()
        bd = self.var_bd.get().strip()
        usuario = self.var_usuario.get().strip()
        password = self.var_password.get()

        if not host:
            messagebox.showwarning("Falta el servidor", "Escriba el servidor de PostgreSQL (por ejemplo: localhost).", parent=self)
            self.entry_host.focus_set()
            return None
        try:
            puerto = int(puerto_texto)
        except ValueError:
            messagebox.showwarning("Puerto no válido", "El puerto debe ser un número entero (por ejemplo: 5432).", parent=self)
            self.entry_puerto.focus_set()
            return None
        if not 1 <= puerto <= 65535:
            messagebox.showwarning("Puerto no válido", "El puerto debe estar entre 1 y 65535.", parent=self)
            self.entry_puerto.focus_set()
            return None
        if not bd:
            messagebox.showwarning("Falta la base de datos", "Escriba el nombre de la base de datos (por ejemplo: barberia_joel).", parent=self)
            self.entry_bd.focus_set()
            return None
        if len(bd) > 63:
            messagebox.showwarning("Nombre demasiado largo", "El nombre de la base de datos no puede superar los 63 caracteres.", parent=self)
            self.entry_bd.focus_set()
            return None
        if not usuario:
            messagebox.showwarning("Falta el usuario", "Escriba el usuario de PostgreSQL (por ejemplo: postgres).", parent=self)
            self.entry_usuario.focus_set()
            return None
        return {
            "host": host,
            "port": puerto,
            "dbname": bd,
            "user": usuario,
            "password": password,
        }

    # ------------------------------------------------------------------
    def probar_conexion(self) -> None:
        config = self._leer_campos()
        if config is None:
            return
        self._ocupado(True)
        self._mostrar_estado("Probando conexión con PostgreSQL...")
        try:
            conn = psycopg2.connect(
                host=config["host"], port=config["port"], user=config["user"],
                password=config["password"], dbname="postgres", connect_timeout=5,
            )
            try:
                with conn.cursor() as cur:
                    cur.execute("SELECT version()")
                    version = cur.fetchone()[0]
            finally:
                conn.close()
            version_corta = str(version).split(" on ")[0].strip()
            self._mostrar_estado(f"Conexión correcta con PostgreSQL ({version_corta}).", "ok")
            messagebox.showinfo(
                "Conexión correcta",
                "La conexión con PostgreSQL funcionó correctamente.\n\n"
                f"{version_corta}\n\nAhora puede presionar «Guardar y preparar base de datos».",
                parent=self,
            )
        except psycopg2.OperationalError as exc:
            detalle = " ".join(str(exc).split())
            self._mostrar_estado(
                "No se pudo conectar. Revise que el servicio de PostgreSQL esté iniciado "
                "y que el servidor, puerto, usuario y contraseña sean correctos.",
                "error",
            )
            messagebox.showerror(
                "No se pudo conectar con PostgreSQL",
                "Verifique lo siguiente:\n"
                "• Que el servicio de PostgreSQL esté iniciado en Windows.\n"
                "• Que el servidor y el puerto sean correctos.\n"
                "• Que el usuario y la contraseña sean correctos.\n\n"
                f"Detalle técnico: {detalle}",
                parent=self,
            )
        except Exception as exc:  # noqa: BLE001 - se muestra un mensaje amigable
            self._mostrar_estado(f"Error inesperado al probar la conexión: {exc}", "error")
            messagebox.showerror("Error", f"Ocurrió un error al probar la conexión:\n{exc}", parent=self)
        finally:
            self._ocupado(False)

    def guardar_y_preparar(self) -> None:
        config = self._leer_campos()
        if config is None:
            return
        self._ocupado(True)
        self._mostrar_estado("Guardando la configuración...")
        try:
            ruta = guardar_configuracion(config)
        except (ErrorConfiguracion, OSError) as exc:
            self._ocupado(False)
            self._mostrar_estado(f"No se pudo guardar la configuración: {exc}", "error")
            messagebox.showerror(
                "No se pudo guardar la configuración",
                f"No se pudo escribir el archivo de configuración:\n{exc}",
                parent=self,
            )
            return

        self._mostrar_estado(f"Configuración guardada en {ruta}. Preparando la base de datos...")
        try:
            preparar_base_datos(config)
        except SystemExit as exc:
            self._ocupado(False)
            mensaje = str(exc.code) if exc.code not in (None, "", 0) else str(exc)
            self._mostrar_estado(
                "No se pudo preparar la base de datos. Revise los datos e inténtelo de nuevo.",
                "error",
            )
            messagebox.showerror(
                "No se pudo preparar la base de datos",
                f"{mensaje}\n\nLa configuración se guardó en:\n{ruta}\n\n"
                "Corrija los datos y vuelva a intentarlo.",
                parent=self,
            )
            return
        except Exception as exc:  # noqa: BLE001
            self._ocupado(False)
            self._mostrar_estado(f"No se pudo preparar la base de datos: {exc}", "error")
            messagebox.showerror(
                "No se pudo preparar la base de datos",
                f"Ocurrió un problema al crear las tablas:\n{exc}\n\n"
                f"La configuración se guardó en:\n{ruta}",
                parent=self,
            )
            return

        self.listo = True
        self._ocupado(False)
        self._mostrar_estado(
            "Listo: conexión guardada y tablas «ingresos» y «gastos» preparadas. "
            "Ya puede abrir la aplicación.",
            "ok",
        )
        messagebox.showinfo(
            "Todo listo",
            "La conexión con PostgreSQL quedó guardada y la base de datos está preparada.\n\n"
            "Presione «Abrir Barbería Joel» para empezar a usar el sistema.",
            parent=self,
        )

    def abrir_aplicacion(self) -> None:
        try:
            if CONGELADO:
                ejecutable = Path(sys.executable).with_name("BarberiaJoel.exe")
                if not ejecutable.exists():
                    messagebox.showerror(
                        "No se encontró la aplicación",
                        f"No se encontró {ejecutable.name} en la carpeta del programa.",
                        parent=self,
                    )
                    return
                subprocess.Popen([str(ejecutable)], cwd=str(ejecutable.parent))
            else:
                proyecto = Path(__file__).resolve().parent
                subprocess.Popen([sys.executable, str(proyecto / "app.py")], cwd=str(proyecto))
        except OSError as exc:
            messagebox.showerror(
                "No se pudo abrir la aplicación",
                f"No se pudo iniciar el sistema:\n{exc}",
                parent=self,
            )
            return
        self.destroy()


def main() -> None:
    ventana = VentanaConfiguracion()
    ventana.mainloop()


if __name__ == "__main__":
    main()
