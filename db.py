"""Acceso a la base de datos PostgreSQL mediante Psycopg2.

Todas las operaciones con la base de datos pasan por la clase ``BaseDatos``.
Las consultas usan parámetros (%s) para evitar inyección SQL y los nombres de
las tablas se validan contra una lista fija.
"""
from __future__ import annotations

from datetime import date
from decimal import Decimal

import psycopg2
from psycopg2 import sql

# Tipos de movimiento que maneja el sistema y su tabla correspondiente.
TIPOS = ("ingreso", "gasto")
TABLAS = {"ingreso": "ingresos", "gasto": "gastos"}

_ESQUEMA = [
    """
    CREATE TABLE IF NOT EXISTS ingresos (
        id         SERIAL PRIMARY KEY,
        fecha      DATE           NOT NULL,
        concepto   VARCHAR(150)   NOT NULL CHECK (length(trim(concepto)) > 0),
        valor      NUMERIC(10, 2) NOT NULL CHECK (valor > 0),
        creado_en  TIMESTAMP      NOT NULL DEFAULT CURRENT_TIMESTAMP
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_ingresos_fecha ON ingresos (fecha)",
    """
    CREATE TABLE IF NOT EXISTS gastos (
        id         SERIAL PRIMARY KEY,
        fecha      DATE           NOT NULL,
        concepto   VARCHAR(150)   NOT NULL CHECK (length(trim(concepto)) > 0),
        valor      NUMERIC(10, 2) NOT NULL CHECK (valor > 0),
        creado_en  TIMESTAMP      NOT NULL DEFAULT CURRENT_TIMESTAMP
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_gastos_fecha ON gastos (fecha)",
]


class ErrorBaseDatos(Exception):
    """Error controlado de la base de datos para mostrar mensajes claros."""

    def __init__(self, mensaje: str, es_conexion: bool = False):
        super().__init__(mensaje)
        self.es_conexion = es_conexion


class BaseDatos:
    def __init__(self, config: dict):
        self.config = dict(config)
        self._conn = None

    # ------------------------------------------------------------------
    # Conexión
    # ------------------------------------------------------------------
    def _conectar(self):
        if self._conn is not None and getattr(self._conn, "closed", 1) == 0:
            return self._conn
        parametros = {
            clave: self.config[clave]
            for clave in ("host", "port", "dbname", "user", "password")
        }
        self._conn = psycopg2.connect(connect_timeout=5, **parametros)
        # Cada operación se confirma de inmediato: son movimientos simples e
        # independientes (insertar, consultar, eliminar).
        self._conn.autocommit = True
        return self._conn

    def _descartar_conexion(self) -> None:
        try:
            if self._conn is not None:
                self._conn.close()
        except Exception:
            pass
        self._conn = None

    def cerrar(self) -> None:
        self._descartar_conexion()

    def _mensaje_conexion(self, exc: Exception) -> str:
        detalle = " ".join(str(exc).split())
        return (
            "No se pudo conectar con PostgreSQL.\n\n"
            f"Servidor: {self.config['host']}:{self.config['port']}\n"
            f"Base de datos: {self.config['dbname']}\n"
            f"Usuario: {self.config['user']}\n"
            f"Detalle: {detalle or 'sin detalle'}\n\n"
            "Verifique que el servicio de PostgreSQL esté iniciado y que los "
            "datos de config.json sean correctos."
        )

    def _fallo(self, exc: Exception, mensaje: str) -> ErrorBaseDatos:
        if isinstance(exc, (psycopg2.OperationalError, psycopg2.InterfaceError)):
            self._descartar_conexion()
            return ErrorBaseDatos(self._mensaje_conexion(exc), es_conexion=True)
        detalle = " ".join(str(exc).split())
        return ErrorBaseDatos(f"{mensaje} Detalle: {detalle}")

    def probar_conexion(self) -> dict:
        """Comprueba la conexión y devuelve datos básicos del servidor."""
        try:
            conn = self._conectar()
            with conn.cursor() as cur:
                cur.execute("SELECT current_database(), version()")
                base_datos, version = cur.fetchone()
            return {"base_datos": base_datos, "version": version}
        except psycopg2.Error as exc:
            raise self._fallo(exc, "No se pudo comprobar la conexión.") from exc

    def asegurar_esquema(self) -> None:
        """Crea las tablas e índices si todavía no existen."""
        try:
            conn = self._conectar()
            with conn.cursor() as cur:
                for sentencia in _ESQUEMA:
                    cur.execute(sentencia)
        except psycopg2.Error as exc:
            raise self._fallo(
                exc, "No se pudo preparar la estructura de la base de datos."
            ) from exc

    # ------------------------------------------------------------------
    # Operaciones
    # ------------------------------------------------------------------
    @staticmethod
    def _tabla(tipo: str) -> str:
        if tipo not in TABLAS:
            raise ValueError("Tipo de movimiento no válido.")
        return TABLAS[tipo]

    def registrar(self, tipo: str, fecha: date, concepto: str, valor: Decimal) -> int:
        """Guarda un ingreso o un gasto y devuelve el id asignado."""
        tabla = self._tabla(tipo)
        try:
            conn = self._conectar()
            with conn.cursor() as cur:
                cur.execute(
                    sql.SQL(
                        "INSERT INTO {} (fecha, concepto, valor) "
                        "VALUES (%s, %s, %s) RETURNING id"
                    ).format(sql.Identifier(tabla)),
                    (fecha, concepto, valor),
                )
                return int(cur.fetchone()[0])
        except psycopg2.Error as exc:
            raise self._fallo(
                exc, "No se pudo guardar el movimiento en la base de datos."
            ) from exc

    def listar(
        self,
        tipo: str | None = None,
        desde: date | None = None,
        hasta: date | None = None,
        texto: str | None = None,
    ) -> list[dict]:
        """Devuelve los movimientos que cumplen los filtros, del más reciente al más antiguo."""
        if tipo is not None:
            self._tabla(tipo)
        tipos = [tipo] if tipo else list(TIPOS)

        resultados: list[dict] = []
        try:
            conn = self._conectar()
            with conn.cursor() as cur:
                for nombre_tipo in tipos:
                    condiciones = []
                    parametros = []
                    if desde is not None:
                        condiciones.append("fecha >= %s")
                        parametros.append(desde)
                    if hasta is not None:
                        condiciones.append("fecha <= %s")
                        parametros.append(hasta)
                    texto_limpio = (texto or "").strip()
                    if texto_limpio:
                        patron = (
                            "%"
                            + texto_limpio.replace("\\", "\\\\")
                            .replace("%", "\\%")
                            .replace("_", "\\_")
                            + "%"
                        )
                        condiciones.append("concepto ILIKE %s")
                        parametros.append(patron)

                    consulta = sql.SQL(
                        "SELECT id, fecha, concepto, valor FROM {}"
                    ).format(sql.Identifier(self._tabla(nombre_tipo)))
                    if condiciones:
                        consulta = consulta + sql.SQL(" WHERE ") + sql.SQL(
                            " AND ".join(condiciones)
                        )
                    consulta = consulta + sql.SQL(" ORDER BY fecha DESC, id DESC")
                    cur.execute(consulta, parametros)
                    for id_reg, fecha, concepto, valor in cur.fetchall():
                        resultados.append(
                            {
                                "id": int(id_reg),
                                "tipo": nombre_tipo,
                                "fecha": fecha,
                                "concepto": concepto,
                                "valor": valor,
                            }
                        )
        except psycopg2.Error as exc:
            raise self._fallo(
                exc, "No se pudieron consultar los movimientos."
            ) from exc

        resultados.sort(key=lambda r: (r["fecha"], r["id"]), reverse=True)
        return resultados

    def eliminar(self, tipo: str, id_registro: int) -> None:
        """Elimina un movimiento por su id."""
        tabla = self._tabla(tipo)
        try:
            conn = self._conectar()
            with conn.cursor() as cur:
                cur.execute(
                    sql.SQL("DELETE FROM {} WHERE id = %s RETURNING id").format(
                        sql.Identifier(tabla)
                    ),
                    (int(id_registro),),
                )
                if cur.fetchone() is None:
                    raise ErrorBaseDatos(
                        "El movimiento seleccionado ya no existe en la base de datos."
                    )
        except psycopg2.Error as exc:
            raise self._fallo(
                exc, "No se pudo eliminar el movimiento."
            ) from exc

    def resumen_mensual(self, anio: int, mes: int) -> dict:
        """Calcula ingresos, gastos y resultado (ingresos - gastos) de un mes."""
        if not 1 <= int(mes) <= 12:
            raise ValueError("El mes debe estar entre 1 y 12.")
        anio = int(anio)
        inicio = date(anio, int(mes), 1)
        if int(mes) == 12:
            fin = date(anio + 1, 1, 1)
        else:
            fin = date(anio, int(mes) + 1, 1)

        try:
            conn = self._conectar()
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT COALESCE(SUM(valor), 0), COUNT(*) "
                    "FROM ingresos WHERE fecha >= %s AND fecha < %s",
                    (inicio, fin),
                )
                ingresos, num_ingresos = cur.fetchone()
                cur.execute(
                    "SELECT COALESCE(SUM(valor), 0), COUNT(*) "
                    "FROM gastos WHERE fecha >= %s AND fecha < %s",
                    (inicio, fin),
                )
                gastos, num_gastos = cur.fetchone()
        except psycopg2.Error as exc:
            raise self._fallo(
                exc, "No se pudo calcular el resumen mensual."
            ) from exc

        ingresos = Decimal(ingresos)
        gastos = Decimal(gastos)
        return {
            "ingresos": ingresos,
            "gastos": gastos,
            "resultado": ingresos - gastos,
            "num_ingresos": int(num_ingresos),
            "num_gastos": int(num_gastos),
        }

    def resumen_dia(self, dia: date) -> dict:
        """Calcula ingresos, gastos y resultado (ganancia o pérdida) de un día."""
        try:
            conn = self._conectar()
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT COALESCE(SUM(valor), 0), COUNT(*) "
                    "FROM ingresos WHERE fecha = %s",
                    (dia,),
                )
                ingresos, num_ingresos = cur.fetchone()
                cur.execute(
                    "SELECT COALESCE(SUM(valor), 0), COUNT(*) "
                    "FROM gastos WHERE fecha = %s",
                    (dia,),
                )
                gastos, num_gastos = cur.fetchone()
        except psycopg2.Error as exc:
            raise self._fallo(exc, "No se pudo calcular el resumen del día.") from exc

        ingresos = Decimal(ingresos)
        gastos = Decimal(gastos)
        return {
            "fecha": dia,
            "ingresos": ingresos,
            "gastos": gastos,
            "resultado": ingresos - gastos,
            "num_ingresos": int(num_ingresos),
            "num_gastos": int(num_gastos),
        }

    def resumen_diario(self, anio: int, mes: int) -> list[dict]:
        """Devuelve el detalle por día de un mes (solo días con movimientos).

        Cada elemento contiene: fecha, ingresos, gastos, resultado (ingresos -
        gastos), num_ingresos y num_gastos. La lista se ordena del día más
        antiguo al más reciente.
        """
        if not 1 <= int(mes) <= 12:
            raise ValueError("El mes debe estar entre 1 y 12.")
        anio = int(anio)
        inicio = date(anio, int(mes), 1)
        fin = date(anio + 1, 1, 1) if int(mes) == 12 else date(anio, int(mes) + 1, 1)

        ingresos_por_dia: dict[date, list] = {}
        gastos_por_dia: dict[date, list] = {}
        try:
            conn = self._conectar()
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT fecha, SUM(valor), COUNT(*) FROM ingresos "
                    "WHERE fecha >= %s AND fecha < %s GROUP BY fecha",
                    (inicio, fin),
                )
                for fecha, total, cantidad in cur.fetchall():
                    ingresos_por_dia[fecha] = [Decimal(total), int(cantidad)]
                cur.execute(
                    "SELECT fecha, SUM(valor), COUNT(*) FROM gastos "
                    "WHERE fecha >= %s AND fecha < %s GROUP BY fecha",
                    (inicio, fin),
                )
                for fecha, total, cantidad in cur.fetchall():
                    gastos_por_dia[fecha] = [Decimal(total), int(cantidad)]
        except psycopg2.Error as exc:
            raise self._fallo(
                exc, "No se pudo calcular el detalle diario del mes."
            ) from exc

        resultado = []
        for fecha in sorted(set(ingresos_por_dia) | set(gastos_por_dia)):
            ing, num_ing = ingresos_por_dia.get(fecha, [Decimal("0"), 0])
            gas, num_gas = gastos_por_dia.get(fecha, [Decimal("0"), 0])
            resultado.append(
                {
                    "fecha": fecha,
                    "ingresos": ing,
                    "gastos": gas,
                    "resultado": ing - gas,
                    "num_ingresos": num_ing,
                    "num_gastos": num_gas,
                }
            )
        return resultado
