"""Pruebas unitarias de las validaciones (no requieren base de datos)."""
from __future__ import annotations

import sys
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from utilidades import (  # noqa: E402
    fecha_larga,
    formatear_dinero,
    formatear_fecha,
    parsear_fecha,
    parsear_monto,
    validar_concepto,
)


class PruebasFechas(unittest.TestCase):
    def test_formatos_aceptados(self):
        self.assertEqual(parsear_fecha("23/12/2026"), date(2026, 12, 23))
        self.assertEqual(parsear_fecha("5/1/2026"), date(2026, 1, 5))
        self.assertEqual(parsear_fecha("2026-12-23"), date(2026, 12, 23))

    def test_fechas_invalidas(self):
        for texto in ("", "   ", "31/02/2026", "23-13-2026", "mañana", "23/12/26"):
            with self.subTest(texto=texto):
                with self.assertRaises(ValueError):
                    parsear_fecha(texto)

    def test_formato_fecha(self):
        self.assertEqual(formatear_fecha(date(2026, 3, 5)), "05/03/2026")
        self.assertEqual(fecha_larga(date(2026, 12, 23)), "miércoles, 23 de diciembre de 2026")


class PruebasMontos(unittest.TestCase):
    def test_montos_validos(self):
        casos = {
            "12.50": Decimal("12.50"),
            "12,50": Decimal("12.50"),
            "8": Decimal("8.00"),
            "$ 1,234.56": Decimal("1234.56"),
            "1.234,56": Decimal("1234.56"),
            "0.01": Decimal("0.01"),
        }
        for texto, esperado in casos.items():
            with self.subTest(texto=texto):
                self.assertEqual(parsear_monto(texto), esperado)

    def test_montos_invalidos(self):
        for texto in ("", " ", "abc", "0", "0.00", "-5", "12.345", "12.5.6", "1e3", "99999999"):
            with self.subTest(texto=texto):
                with self.assertRaises(ValueError):
                    parsear_monto(texto)

    def test_formatear_dinero(self):
        self.assertEqual(formatear_dinero(Decimal("1234.5")), "$1,234.50")
        self.assertEqual(formatear_dinero(Decimal("0")), "$0.00")
        self.assertEqual(formatear_dinero(Decimal("-45.2")), "-$45.20")


class PruebasConcepto(unittest.TestCase):
    def test_concepto_valido(self):
        self.assertEqual(validar_concepto("  Corte   de cabello "), "Corte de cabello")

    def test_concepto_invalido(self):
        for texto in ("", "   ", "x" * 151):
            with self.subTest(texto=texto[:20]):
                with self.assertRaises(ValueError):
                    validar_concepto(texto)


if __name__ == "__main__":
    unittest.main()
