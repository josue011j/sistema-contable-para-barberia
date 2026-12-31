"""Prepara la base de datos del sistema.

Uso:
    python setup_db.py

El script lee config.json, crea la base de datos (si no existe) y crea las
tablas de ingresos y gastos. Se puede ejecutar varias veces sin problema.
"""
from __future__ import annotations

import sys

import psycopg2
from psycopg2 import errors, sql

from config import ErrorConfiguracion, cargar_configuracion
from db import BaseDatos, ErrorBaseDatos


def _conectar_mantenimiento(config: dict):
    """Se conecta a la base 'postgres' para poder crear la base del sistema."""
    parametros = {
        "host": config["host"],
        "port": config["port"],
        "user": config["user"],
        "password": config["password"],
        "dbname": "postgres",
        "connect_timeout": 5,
    }
    conn = psycopg2.connect(**parametros)
    conn.autocommit = True
    return conn


def preparar_base_datos(config: dict) -> None:
    nombre_bd = config["dbname"]
    print(f"Conectando a PostgreSQL en {config['host']}:{config['port']} ...")
    try:
        conn = _conectar_mantenimiento(config)
    except psycopg2.OperationalError as exc:
        detalle = " ".join(str(exc).split())
        raise SystemExit(
            "ERROR: no se pudo conectar con PostgreSQL.\n"
            f"Detalle: {detalle}\n\n"
            "Compruebe que el servicio de PostgreSQL esté iniciado y que los "
            "datos de config.json (usuario y contraseña) sean correctos."
        ) from exc

    try:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (nombre_bd,))
            existe = cur.fetchone() is not None
            if existe:
                print(f"La base de datos '{nombre_bd}' ya existe.")
            else:
                try:
                    cur.execute(
                        sql.SQL("CREATE DATABASE {} ENCODING 'UTF8'").format(
                            sql.Identifier(nombre_bd)
                        )
                    )
                    print(f"Base de datos '{nombre_bd}' creada correctamente.")
                except errors.DuplicateDatabase:
                    print(f"La base de datos '{nombre_bd}' ya existe.")
                except psycopg2.Error as exc:
                    raise SystemExit(
                        "ERROR: no se pudo crear la base de datos "
                        f"'{nombre_bd}'.\nDetalle: {' '.join(str(exc).split())}\n\n"
                        "Puede crearla manualmente desde pgAdmin con el nombre "
                        f"'{nombre_bd}' y luego volver a ejecutar este script."
                    ) from exc
    finally:
        conn.close()

    bd = BaseDatos(config)
    try:
        bd.asegurar_esquema()
    except ErrorBaseDatos as exc:
        raise SystemExit(f"ERROR al crear las tablas: {exc}") from exc
    finally:
        bd.cerrar()

    print(f"Tablas 'ingresos' y 'gastos' listas en la base de datos '{nombre_bd}'.")
    print("Ya puede iniciar la aplicación: BarberiaJoel.exe (instalada) o python app.py.")


def main() -> int:
    pausar = "--pausa" in sys.argv[1:]
    try:
        config = cargar_configuracion()
    except ErrorConfiguracion as exc:
        print(f"ERROR de configuración: {exc}")
        if pausar:
            input("\nPresione Enter para cerrar...")
        return 1

    if config["password"] in ("", "CAMBIAR_POR_TU_CONTRASENA", "TU_CONTRASENA_DE_POSTGRESQL"):
        print(
            "AVISO: en config.json todavía está la contraseña de ejemplo.\n"
            "Edite config.json (o use 'Configurar conexión') y escriba la contraseña "
            "real del usuario de PostgreSQL.\n"
        )
    try:
        preparar_base_datos(config)
    except SystemExit as exc:
        if exc.code not in (None, 0):
            print(exc.code)
            if pausar:
                input("\nPresione Enter para cerrar...")
            return 1
        raise
    if pausar:
        input("\nPresione Enter para cerrar...")
    return 0


if __name__ == "__main__":
    sys.exit(main())
