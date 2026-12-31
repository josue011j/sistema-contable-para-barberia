"""Validaciones y formatos usados por la aplicación.

Aquí se concentran las funciones que no dependen de la interfaz ni de la base
de datos: fechas, montos, conceptos y presentación de valores.
"""
from __future__ import annotations

import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

MESES = [
    "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
    "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre",
]

DIAS_SEMANA = [
    "lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo",
]

LIMITE_VALOR = Decimal("9999999.99")
_CENTAVOS = Decimal("0.01")
_PATRON_MONTO = re.compile(r"^\d+(\.\d{1,2})?$")


# ---------------------------------------------------------------------------
# Fechas
# ---------------------------------------------------------------------------
def parsear_fecha(texto: str) -> date:
    """Convierte un texto con formato dd/mm/aaaa a un objeto date."""
    if texto is None:
        raise ValueError("La fecha es obligatoria (formato dd/mm/aaaa).")
    limpio = str(texto).strip()
    if not limpio:
        raise ValueError("La fecha es obligatoria (formato dd/mm/aaaa).")
    for formato in ("%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(limpio, formato).date()
        except ValueError:
            continue
    raise ValueError(
        "La fecha no es válida. Use el formato dd/mm/aaaa (ejemplo: 23/12/2026)."
    )


def formatear_fecha(valor: date) -> str:
    """Devuelve la fecha como dd/mm/aaaa."""
    return valor.strftime("%d/%m/%Y")


def fecha_larga(valor: date) -> str:
    """Devuelve una fecha legible, por ejemplo: 'miércoles, 23 de diciembre de 2026'."""
    return (
        f"{DIAS_SEMANA[valor.weekday()]}, {valor.day} de "
        f"{MESES[valor.month - 1].lower()} de {valor.year}"
    )


# ---------------------------------------------------------------------------
# Montos
# ---------------------------------------------------------------------------
def parsear_monto(texto: str) -> Decimal:
    """Convierte el texto escrito por el usuario en un valor Decimal positivo.

    Acepta punto o coma como separador decimal (12.50 o 12,50) y valores
    escritos con separador de miles (1,234.56 o 1.234,56).
    """
    if texto is None:
        raise ValueError("El valor es obligatorio (ejemplo: 12.50).")
    limpio = str(texto).strip().replace("$", "").replace(" ", "")
    if not limpio:
        raise ValueError("El valor es obligatorio (ejemplo: 12.50).")
    if limpio.startswith("-"):
        raise ValueError("El valor debe ser mayor que cero.")

    if "," in limpio and "." in limpio:
        if limpio.rfind(",") > limpio.rfind("."):
            limpio = limpio.replace(".", "").replace(",", ".")
        else:
            limpio = limpio.replace(",", "")
    elif "," in limpio:
        entero, _, decimales = limpio.partition(",")
        if limpio.count(",") == 1 and 1 <= len(decimales) <= 2:
            limpio = f"{entero}.{decimales}"
        else:
            limpio = limpio.replace(",", "")

    if not _PATRON_MONTO.fullmatch(limpio):
        raise ValueError(
            "El valor no es válido. Escriba solo números mayores que cero, "
            "con hasta dos decimales (ejemplo: 12.50)."
        )

    try:
        valor = Decimal(limpio).quantize(_CENTAVOS)
    except InvalidOperation as exc:
        raise ValueError("El valor no es válido.") from exc

    if valor <= 0:
        raise ValueError("El valor debe ser mayor que cero.")
    if valor > LIMITE_VALOR:
        raise ValueError("El valor ingresado es demasiado alto (máximo $9,999,999.99).")
    return valor


def formatear_dinero(valor) -> str:
    """Presenta un valor como moneda: $1,234.56 o -$1,234.56."""
    try:
        numero = valor if isinstance(valor, Decimal) else Decimal(str(valor))
    except (InvalidOperation, ValueError, TypeError):
        numero = Decimal("0")
    signo = "-" if numero < 0 else ""
    return f"{signo}${abs(numero):,.2f}"


# ---------------------------------------------------------------------------
# Conceptos
# ---------------------------------------------------------------------------
def validar_concepto(texto: str) -> str:
    """Limpia y valida el concepto de un movimiento."""
    limpio = " ".join(str(texto or "").split())
    if not limpio:
        raise ValueError("El concepto es obligatorio (ejemplo: Corte de cabello).")
    if len(limpio) > 150:
        raise ValueError("El concepto no puede superar los 150 caracteres.")
    return limpio
