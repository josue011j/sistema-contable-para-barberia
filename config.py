"""Lectura y escritura de la configuración de conexión a PostgreSQL.

- En modo normal (``python app.py``) se usa ``config.json`` en la misma
  carpeta que este archivo (salvo que se indique otra ruta con la variable de
  entorno ``BARBERIA_CONFIG``).
- En la versión instalada (ejecutable de PyInstaller) se usa
  ``%APPDATA%\\BarberiaJoel\\config.json``, porque la carpeta del programa
  puede ser de solo lectura.
- Las variables de entorno tienen prioridad sobre el archivo.

Los datos de conexión se guardan aparte para no escribir contraseñas dentro
del código fuente.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

NOMBRE_APP = "BarberiaJoel"
CONGELADO = bool(getattr(sys, "frozen", False))

VALORES_PREDETERMINADOS = {
    "host": "localhost",
    "port": 5432,
    "dbname": "barberia_joel",
    "user": "postgres",
    "password": "",
}

_VARIABLES_ENTORNO = {
    "BARBERIA_DB_HOST": "host",
    "BARBERIA_DB_PORT": "port",
    "BARBERIA_DB_NAME": "dbname",
    "BARBERIA_DB_USER": "user",
    "BARBERIA_DB_PASSWORD": "password",
}


class ErrorConfiguracion(Exception):
    """La configuración no existe, está mal escrita o tiene valores inválidos."""


def directorio_datos() -> Path:
    """Carpeta por usuario donde la versión instalada guarda su configuración."""
    if os.name == "nt":
        base = os.environ.get("APPDATA") or str(Path.home() / "AppData" / "Roaming")
        return Path(base) / NOMBRE_APP
    base = os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    return Path(base) / NOMBRE_APP


def ruta_configuracion() -> Path:
    """Devuelve la ruta del archivo config.json que corresponde usar."""
    personalizada = os.environ.get("BARBERIA_CONFIG")
    if personalizada:
        return Path(personalizada)
    if CONGELADO:
        return directorio_datos() / "config.json"
    return Path(__file__).resolve().parent / "config.json"


BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = ruta_configuracion()


def cargar_configuracion() -> dict:
    """Devuelve un diccionario con los datos de conexión a PostgreSQL."""
    config = dict(VALORES_PREDETERMINADOS)
    ruta = ruta_configuracion()

    if ruta.exists():
        try:
            # utf-8-sig acepta también archivos guardados con BOM (por ejemplo,
            # desde el Bloc de notas de Windows).
            with ruta.open("r", encoding="utf-8-sig") as archivo:
                datos = json.load(archivo)
        except json.JSONDecodeError as exc:
            raise ErrorConfiguracion(
                f"El archivo {ruta.name} no tiene un formato JSON válido: {exc}"
            ) from exc
        except OSError as exc:
            raise ErrorConfiguracion(
                f"No se pudo leer el archivo {ruta.name}: {exc}"
            ) from exc
        if not isinstance(datos, dict):
            raise ErrorConfiguracion(
                f"El archivo {ruta.name} debe contener un objeto con los datos de conexión."
            )
        for clave in VALORES_PREDETERMINADOS:
            if clave in datos:
                config[clave] = datos[clave]

    # Las variables de entorno tienen prioridad sobre config.json.
    for variable, clave in _VARIABLES_ENTORNO.items():
        valor = os.environ.get(variable)
        if valor not in (None, ""):
            config[clave] = valor

    try:
        config["port"] = int(config["port"])
    except (TypeError, ValueError) as exc:
        raise ErrorConfiguracion("El puerto de PostgreSQL debe ser un número entero.") from exc

    if not 1 <= config["port"] <= 65535:
        raise ErrorConfiguracion("El puerto de PostgreSQL debe estar entre 1 y 65535.")

    for clave in ("host", "dbname", "user"):
        if not str(config[clave]).strip():
            raise ErrorConfiguracion(f"El campo '{clave}' no puede estar vacío en config.json.")

    config["password"] = str(config["password"])
    return config


def guardar_configuracion(config: dict, ruta: Path | None = None) -> Path:
    """Valida y guarda los datos de conexión en config.json.

    Devuelve la ruta del archivo escrito. Lanza ErrorConfiguracion si los
    datos no son válidos y OSError si no se puede escribir el archivo.
    """
    destino = Path(ruta) if ruta is not None else ruta_configuracion()

    for clave in ("host", "dbname", "user"):
        if not str(config.get(clave, "")).strip():
            raise ErrorConfiguracion(f"El campo '{clave}' no puede estar vacío.")
    try:
        puerto = int(config.get("port", 0))
    except (TypeError, ValueError) as exc:
        raise ErrorConfiguracion("El puerto de PostgreSQL debe ser un número entero.") from exc
    if not 1 <= puerto <= 65535:
        raise ErrorConfiguracion("El puerto de PostgreSQL debe estar entre 1 y 65535.")

    datos = {
        "host": str(config["host"]).strip(),
        "port": puerto,
        "dbname": str(config["dbname"]).strip(),
        "user": str(config["user"]).strip(),
        "password": str(config.get("password", "")),
    }
    destino.parent.mkdir(parents=True, exist_ok=True)
    with destino.open("w", encoding="utf-8") as archivo:
        json.dump(datos, archivo, ensure_ascii=False, indent=2)
        archivo.write("\n")
    return destino
