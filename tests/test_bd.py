"""Pruebas de integración de la capa de base de datos.

Usan una base de datos de pruebas (por defecto ``barberia_joel_pruebas``) que
se crea automáticamente si el usuario de PostgreSQL tiene permiso. Nunca
trabajan sobre la base de datos real de la barbería.

Para ejecutarlas:
    python -m unittest discover -s tests -v
"""
from __future__ import annotations

import os
import sys
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import psycopg2  # noqa: E402
from psycopg2 import sql  # noqa: E402

from config import cargar_configuracion  # noqa: E402
from db import BaseDatos, ErrorBaseDatos  # noqa: E402


class PruebasBaseDatos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        config = cargar_configuracion()
        config["dbname"] = os.environ.get("BARBERIA_TEST_DB_NAME", "barberia_joel_pruebas")
        cls.config = config

        try:
            mantenimiento = psycopg2.connect(
                host=config["host"], port=config["port"], user=config["user"],
                password=config["password"], dbname="postgres", connect_timeout=5,
            )
        except psycopg2.OperationalError as exc:
            raise unittest.SkipTest(f"PostgreSQL no está disponible: {exc}") from exc
        mantenimiento.autocommit = True
        try:
            with mantenimiento.cursor() as cur:
                cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (config["dbname"],))
                if cur.fetchone() is None:
                    cur.execute(
                        sql.SQL("CREATE DATABASE {} ENCODING 'UTF8'").format(
                            sql.Identifier(config["dbname"])
                        )
                    )
        except psycopg2.Error as exc:
            raise unittest.SkipTest(f"No se pudo crear la base de pruebas: {exc}") from exc
        finally:
            mantenimiento.close()

        cls.bd = BaseDatos(config)
        cls.bd.asegurar_esquema()

    @classmethod
    def tearDownClass(cls):
        if getattr(cls, "bd", None) is not None:
            cls.bd.cerrar()

    def setUp(self):
        conn = psycopg2.connect(
            host=self.config["host"], port=self.config["port"], user=self.config["user"],
            password=self.config["password"], dbname=self.config["dbname"],
        )
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute(
                "TRUNCATE TABLE ingresos, gastos RESTART IDENTITY"
            )
        conn.close()

    # ------------------------------------------------------------------
    def test_registrar_y_listar(self):
        id_ing = self.bd.registrar(
            "ingreso", date(2026, 12, 10), "Corte de cabello", Decimal("8.50")
        )
        id_gas = self.bd.registrar(
            "gasto", date(2026, 12, 11), "Compra de insumos", Decimal("25.00")
        )
        movimientos = self.bd.listar()
        self.assertEqual(len(movimientos), 2)
        self.assertEqual(movimientos[0]["id"], id_gas)
        self.assertEqual(movimientos[0]["tipo"], "gasto")
        self.assertEqual(movimientos[1]["id"], id_ing)

        self.assertEqual(len(self.bd.listar(tipo="ingreso")), 1)
        self.assertEqual(len(self.bd.listar(tipo="gasto")), 1)

    def test_filtros_por_fecha_y_concepto(self):
        self.bd.registrar("ingreso", date(2026, 11, 30), "Corte de cabello", Decimal("8"))
        self.bd.registrar("ingreso", date(2026, 12, 1), "Arreglo de barba", Decimal("5"))
        self.bd.registrar("gasto", date(2026, 12, 2), "Compra de insumos", Decimal("20"))

        diciembre = self.bd.listar(
            desde=date(2026, 12, 1), hasta=date(2026, 12, 31)
        )
        self.assertEqual(len(diciembre), 2)
        self.assertTrue(all(m["fecha"] >= date(2026, 12, 1) for m in diciembre))

        por_texto = self.bd.listar(texto="barba")
        self.assertEqual(len(por_texto), 1)
        self.assertEqual(por_texto[0]["concepto"], "Arreglo de barba")

        # Un signo % se busca de forma literal, no como comodín.
        self.bd.registrar("ingreso", date(2026, 12, 3), "Servicio 100% natural", Decimal("9"))
        self.assertEqual(len(self.bd.listar(texto="100%")), 1)

    def test_resumen_mensual_y_resultado(self):
        self.bd.registrar("ingreso", date(2026, 12, 1), "Corte", Decimal("10.00"))
        self.bd.registrar("ingreso", date(2026, 12, 15), "Barba", Decimal("5.50"))
        self.bd.registrar("gasto", date(2026, 12, 5), "Insumos", Decimal("4.25"))
        self.bd.registrar("ingreso", date(2026, 11, 30), "Corte", Decimal("99.00"))

        resumen = self.bd.resumen_mensual(2026, 12)
        self.assertEqual(resumen["ingresos"], Decimal("15.50"))
        self.assertEqual(resumen["gastos"], Decimal("4.25"))
        self.assertEqual(resumen["resultado"], Decimal("11.25"))
        self.assertEqual(resumen["num_ingresos"], 2)
        self.assertEqual(resumen["num_gastos"], 1)

        noviembre = self.bd.resumen_mensual(2026, 11)
        self.assertEqual(noviembre["ingresos"], Decimal("99.00"))
        self.assertEqual(noviembre["resultado"], Decimal("99.00"))
        self.assertEqual(noviembre["num_gastos"], 0)

        vacio = self.bd.resumen_mensual(2025, 1)
        self.assertEqual(vacio["resultado"], Decimal("0.00"))

    def test_resultado_negativo(self):
        self.bd.registrar("ingreso", date(2026, 12, 1), "Corte", Decimal("5"))
        self.bd.registrar("gasto", date(2026, 12, 2), "Alquiler", Decimal("300"))
        resumen = self.bd.resumen_mensual(2026, 12)
        self.assertEqual(resumen["resultado"], Decimal("-295.00"))

    def test_resumen_diario_y_resumen_dia(self):
        self.bd.registrar("ingreso", date(2026, 12, 1), "Corte", Decimal("10.00"))
        self.bd.registrar("ingreso", date(2026, 12, 1), "Barba", Decimal("5.00"))
        self.bd.registrar("gasto", date(2026, 12, 1), "Insumos", Decimal("4.50"))
        self.bd.registrar("gasto", date(2026, 12, 2), "Alquiler", Decimal("30.00"))
        self.bd.registrar("ingreso", date(2026, 12, 3), "Corte", Decimal("8.00"))
        self.bd.registrar("ingreso", date(2026, 11, 30), "Corte", Decimal("99.00"))

        dias = self.bd.resumen_diario(2026, 12)
        self.assertEqual([d["fecha"] for d in dias], [
            date(2026, 12, 1), date(2026, 12, 2), date(2026, 12, 3)
        ])
        self.assertEqual(dias[0]["ingresos"], Decimal("15.00"))
        self.assertEqual(dias[0]["gastos"], Decimal("4.50"))
        self.assertEqual(dias[0]["resultado"], Decimal("10.50"))
        self.assertEqual(dias[0]["num_ingresos"], 2)
        self.assertEqual(dias[0]["num_gastos"], 1)
        self.assertEqual(dias[1]["resultado"], Decimal("-30.00"))
        self.assertEqual(dias[1]["num_ingresos"], 0)
        self.assertEqual(dias[2]["resultado"], Decimal("8.00"))

        dia_ganancia = self.bd.resumen_dia(date(2026, 12, 1))
        self.assertEqual(dia_ganancia["resultado"], Decimal("10.50"))
        dia_perdida = self.bd.resumen_dia(date(2026, 12, 2))
        self.assertEqual(dia_perdida["resultado"], Decimal("-30.00"))
        dia_vacio = self.bd.resumen_dia(date(2026, 12, 20))
        self.assertEqual(dia_vacio["resultado"], Decimal("0.00"))
        self.assertEqual(dia_vacio["num_ingresos"], 0)
        self.assertEqual(dia_vacio["num_gastos"], 0)
        self.assertEqual(self.bd.resumen_diario(2025, 1), [])

    def test_eliminar(self):
        id_ing = self.bd.registrar(
            "ingreso", date(2026, 12, 10), "Corte de cabello", Decimal("8.50")
        )
        self.bd.eliminar("ingreso", id_ing)
        self.assertEqual(self.bd.listar(), [])
        with self.assertRaises(Exception):
            self.bd.eliminar("ingreso", id_ing)

    def test_errores_validacion_en_base_de_datos(self):
        with self.assertRaises(ErrorBaseDatos):
            self.bd.registrar("ingreso", date(2026, 12, 1), "Corte", Decimal("-1"))
        with self.assertRaises(ValueError):
            self.bd.registrar("otro", date(2026, 12, 1), "Corte", Decimal("1"))


if __name__ == "__main__":
    unittest.main()
