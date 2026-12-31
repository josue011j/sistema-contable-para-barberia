-- Estructura de la base de datos del sistema de registro contable
-- simplificado para Barbería Joel.
--
-- Este archivo se puede ejecutar desde pgAdmin o desde psql:
--   psql -h localhost -U postgres -d barberia_joel -f schema.sql
-- Normalmente la aplicación crea estas tablas automáticamente al iniciar
-- (ver db.py) o al ejecutar:  python setup_db.py

-- Tabla de ingresos: dinero recibido por los servicios de la barbería.
CREATE TABLE IF NOT EXISTS ingresos (
    id         SERIAL PRIMARY KEY,
    fecha      DATE           NOT NULL,
    concepto   VARCHAR(150)   NOT NULL CHECK (length(trim(concepto)) > 0),
    valor      NUMERIC(10, 2) NOT NULL CHECK (valor > 0),
    creado_en  TIMESTAMP      NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_ingresos_fecha ON ingresos (fecha);

-- Tabla de gastos: dinero utilizado en el funcionamiento del negocio.
CREATE TABLE IF NOT EXISTS gastos (
    id         SERIAL PRIMARY KEY,
    fecha      DATE           NOT NULL,
    concepto   VARCHAR(150)   NOT NULL CHECK (length(trim(concepto)) > 0),
    valor      NUMERIC(10, 2) NOT NULL CHECK (valor > 0),
    creado_en  TIMESTAMP      NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_gastos_fecha ON gastos (fecha);
