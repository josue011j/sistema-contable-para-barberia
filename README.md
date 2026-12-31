# Sistema de registro contable simplificado — Barbería Joel

Aplicación de escritorio para **Barbería Joel (Guayaquil)** que permite registrar
ingresos y gastos del negocio, consultar los movimientos guardados, revisar el
**resumen diario** (cuánto ganó o cuánto perdió cada día) y el resumen mensual
(ingresos totales − gastos totales = resultado del periodo).

Tecnologías utilizadas (las mismas de la memoria técnica):

- **Python 3** — lógica del programa.
- **Tkinter** — interfaz gráfica de escritorio.
- **PostgreSQL** — base de datos.
- **Psycopg2** — conexión entre Python y PostgreSQL.

> El proyecto fue creado para el trabajo práctico de tercer año de bachillerato
> de la Unidad Educativa Fiscal Vicente Rocafuerte. Sirve como evidencia real
> para los anexos de la memoria técnica.

---

## 1. Estructura del proyecto

```
sistema_barberia_joel/
├── app.py              Punto de entrada: ventana principal y navegación.
├── vistas.py           Pantallas: panel, registro de ingresos/gastos,
│                       consulta, resumen diario y resumen mensual.
├── componentes.py      Tarjetas, accesos rápidos y tablas reutilizables.
├── tema.py             Colores, fuentes y estilos visuales.
├── db.py               Conexión y operaciones con PostgreSQL (Psycopg2).
├── utilidades.py       Validación de fechas, montos, conceptos y formatos.
├── config.py           Lectura/escritura de la configuración de conexión.
├── configurador.py     Asistente gráfico "Configurar conexión a PostgreSQL".
├── config.example.json Ejemplo de configuración (copiar como config.json;
│                       config.json no se sube al repositorio).
├── schema.sql          Script SQL de las tablas (para pgAdmin o psql).
├── setup_db.py         Crea la base de datos y las tablas automáticamente.
├── requirements.txt    Dependencias de Python (psycopg2-binary).
├── iniciar.bat         Abre la aplicación desde el código fuente.
├── preparar_base.bat   Ejecuta setup_db.py desde el código fuente.
├── recursos/           Icono de la aplicación (barberia.ico / barberia.png).
├── instalador/         Archivos para generar el instalador de Windows:
│   ├── instalador.iss          Script de Inno Setup.
│   ├── antes_de_instalar.txt   Aviso que muestra el instalador antes de copiar.
│   ├── version_info.txt        Datos de versión de los ejecutables.
│   ├── construir_instalador.ps1 Script que arma todo automáticamente.
│   ├── salida/         (se crea al compilar) Instalador_BarberiaJoel_1.0.0.exe.
│   ├── dist/           (se crea al compilar) Ejecutables generados por PyInstaller.
│   └── build/          (temporal) Archivos de compilación.
└── tests/              Pruebas automáticas de validaciones y base de datos.
```

> Los archivos generados al compilar (`instalador/dist/`, `instalador/build/` e
> `instalador/salida/`), la carpeta `__pycache__/` y el archivo `config.json`
> con datos reales no se guardan en el repositorio.

### ¿Qué es el instalador?

El instalador **`Instalador_BarberiaJoel_1.0.0.exe`** es un instalador para
**Windows de 64 bits** creado con Inno Setup. Se publica en la sección
**Releases** del repositorio de GitHub (o se genera localmente con el script de
la sección 11, donde queda en `instalador/salida/`). Incluye la aplicación, el
asistente de configuración y las herramientas necesarias para que en **otra
computadora no haga falta instalar Python ni Psycopg2**. Solo se debe instalar
antes **PostgreSQL** (el servidor de base de datos), como se explica en la
sección 3.1.

El instalador crea accesos directos en el escritorio y en el menú Inicio:

- **Barbería Joel** — abre el sistema.
- **Configurar conexión a PostgreSQL** — asistente para guardar los datos de
  conexión y crear la base de datos y las tablas.
- **Preparar base de datos (avanzado)** — ejecuta la preparación con la
  configuración ya guardada.
- **Leer manual de usuario (README)** — abre este documento.
- **Desinstalar Barbería Joel** — quita el programa (no borra la base de datos
  ni la configuración guardada).

### Funciones que incluye

1. **Panel principal:** totales del mes en curso, accesos rápidos y últimos
   movimientos registrados.
2. **Registrar ingreso:** guarda fecha, concepto y valor de un servicio cobrado.
3. **Registrar gasto:** guarda fecha, concepto y valor de una salida de dinero.
4. **Consultar movimientos:** filtra por tipo (todos/ingresos/gastos), rango de
   fechas y texto del concepto; muestra los totales del resultado y permite
   eliminar un registro seleccionado (con confirmación).
5. **Resumen diario:** permite consultar un día específico y ver si hubo
   **ganancia** o **pérdida** (ingresos del día − gastos del día), con los
   totales y el número de registros. Debajo muestra una tabla con todos los días
   del mes que tienen movimientos, indicando en cada uno "Ganancia", "Pérdida" o
   "Sin ganancia ni pérdida", además de los totales del mes.
6. **Resumen mensual:** selecciona mes y año, muestra ingresos totales, gastos
   totales, resultado (utilidad o pérdida), el número de registros y una
   comparación gráfica de barras.

Las validaciones impiden guardar fechas inválidas, conceptos vacíos, valores
negativos, cero o con más de dos decimales. Los mensajes de error se muestran
en español dentro del formulario.

---

## 2. Requisitos

### Para instalar en otra computadora con el instalador

- Windows 10 u 11 de **64 bits**.
- **PostgreSQL** instalado y con el servicio iniciado (probado con PostgreSQL
  18; funciona con versiones 12 en adelante). Durante la instalación de
  PostgreSQL se define la contraseña del usuario `postgres` y el puerto
  (normalmente `5432`): anótelos porque se usarán en el asistente de
  configuración.
- **No hace falta instalar Python** en la computadora del cliente: el
  instalador ya incluye Python, Tkinter y Psycopg2 dentro de sus ejecutables.

### Para ejecutar desde el código fuente (desarrollo)

- Windows 10/11 (también funciona en Linux/macOS con Tkinter instalado).
- **Python 3.10 o superior** (probado con Python 3.12). Al instalar Python en
  Windows, marcar la casilla **"Add python.exe to PATH"** y dejar activada la
  opción de Tcl/Tk (viene marcada por defecto).
- **PostgreSQL** instalado y con el **servicio iniciado** (probado con
  PostgreSQL 18; funciona con versiones 12 en adelante). Durante la instalación
  de PostgreSQL se define la contraseña del usuario `postgres`: anótela porque
  se usará en `config.json`.
- Para volver a generar el instalador: `pyinstaller` (`python -m pip install pyinstaller`)
  e **Inno Setup 6** (`ISCC.exe`).

---

## 3. Instalación paso a paso

### 3.1 Instalar en otra computadora usando el instalador (recomendado)

1. **Instale PostgreSQL** en la computadora destinada a la barbería (si aún no
   está instalado) y asegúrese de que el **servicio esté iniciado**. Anote la
   contraseña del usuario `postgres` y el puerto (normalmente `5432`).
2. Copie el archivo **`Instalador_BarberiaJoel_1.0.0.exe`** (descárguelo de la
   sección **Releases** del repositorio o genérelo con el script de la sección
   11, donde queda en `instalador/salida/`) a la otra computadora por USB, red
   o nube.
3. Haga doble clic en el instalador y siga las pantallas del asistente
   (Siguiente → Siguiente → Instalar). No necesita permisos de administrador:
   se instala para el usuario actual en
   `%LOCALAPPDATA%\Programs\BarberiaJoel`. Si Windows muestra un aviso de
   SmartScreen porque el instalador no tiene firma digital, pulse **"Más
   información" → "Ejecutar de todas formas"** (solo si obtuvo el archivo de
   una fuente confiable).
4. Al finalizar, deje marcada la opción **"Abrir el asistente para configurar
   la conexión a PostgreSQL"** y pulse **Finalizar**. Se abrirá la ventana
   **Configurar conexión**:
   - Escriba el servidor (`localhost`), el puerto (`5432`), la base de datos
     (`barberia_joel`), el usuario (`postgres`) y la contraseña de PostgreSQL.
   - Pulse **Probar conexión** para comprobar los datos.
   - Pulse **Guardar y preparar base de datos**. El asistente guarda la
     configuración, crea la base de datos `barberia_joel` (si no existe) y las
     tablas `ingresos` y `gastos`.
   - Pulse **Abrir Barbería Joel** o use el acceso directo **Barbería Joel**
     del escritorio o del menú Inicio.
5. Si más adelante cambia la contraseña de PostgreSQL, abra el acceso directo
   **Configurar conexión a PostgreSQL** del menú Inicio y actualice los datos.

**Dónde guarda el instalador las cosas:**

| Elemento | Ubicación |
|----------|-----------|
| Programa | `%LOCALAPPDATA%\Programs\BarberiaJoel\` |
| Configuración | `%APPDATA%\BarberiaJoel\config.json` |
| Base de datos | En el servidor PostgreSQL configurado (normalmente `localhost:5432`) |
| Accesos directos | Escritorio y menú Inicio → **Barbería Joel** |

> **Seguridad:** el archivo `%APPDATA%\BarberiaJoel\config.json` contiene la
> contraseña de PostgreSQL en texto plano, igual que en el modo de código
> fuente. No comparta ese archivo ni publique capturas donde se vea.
>
> **Desinstalación:** use *Configuración de Windows → Aplicaciones* o el acceso
> directo **Desinstalar Barbería Joel**. La desinstalación elimina el programa y
> los accesos directos, pero **no borra** la base de datos ni el archivo de
> configuración.

### 3.2 Instalar desde el código fuente

Los siguientes comandos se ejecutan en la carpeta del proyecto
(`sistema_barberia_joel`), desde la terminal de Windows (PowerShell o CMD).

#### Paso 1. Instalar la dependencia de Python

```powershell
python -m pip install -r requirements.txt
```

Esto instala `psycopg2-binary`, el adaptador que comunica Python con PostgreSQL.
Si se usa el proyecto sin internet en la computadora del cliente, ejecute este
paso primero en la computadora de desarrollo o descargue el paquete con
`python -m pip download -r requirements.txt -d paquetes` y luego instálelo con
`python -m pip install --no-index --find-links=paquetes -r requirements.txt`.

#### Paso 2. Configurar la conexión (`config.json`)

> En la **versión instalada** no hace falta editar archivos: use el acceso
> directo **Configurar conexión a PostgreSQL** (sección 3.1). Este paso es para
> ejecutar el proyecto desde el código fuente.

Copie el archivo de ejemplo `config.example.json` como `config.json`:

```powershell
Copy-Item config.example.json config.json
```

Luego abra `config.json` con el Bloc de notas y complete sus datos:

```json
{
  "host": "localhost",
  "port": 5432,
  "dbname": "barberia_joel",
  "user": "postgres",
  "password": "AQUI_VA_SU_CONTRASENA_DE_POSTGRESQL"
}
```

- `password`: la contraseña que escribió al instalar PostgreSQL (reemplace
  `CAMBIAR_POR_TU_CONTRASENA`).
- `port`: normalmente `5432`. Si su servidor usa otro puerto, cámbielo.
- Los demás valores se pueden dejar tal cual.

> **Seguridad:** no comparta `config.json` ni publique capturas donde se vea la
> contraseña. El código no tiene contraseñas escritas dentro.

También es posible usar variables de entorno (`BARBERIA_DB_HOST`,
`BARBERIA_DB_PORT`, `BARBERIA_DB_NAME`, `BARBERIA_DB_USER`,
`BARBERIA_DB_PASSWORD`), que tienen prioridad sobre `config.json`.

#### Paso 3. Crear la base de datos y las tablas

Con el servicio de PostgreSQL iniciado, ejecute:

```powershell
python setup_db.py
```

El script crea la base de datos `barberia_joel` (si aún no existe) y las tablas
`ingresos` y `gastos`. Se puede ejecutar más de una vez sin dañar la información.
Si el usuario de PostgreSQL no tuviera permiso para crear bases de datos, cree
manualmente una base llamada `barberia_joel` desde pgAdmin y vuelva a ejecutar
el comando; también puede ejecutar `schema.sql` sobre esa base.

#### Paso 4. Iniciar la aplicación

```powershell
python app.py
```

También puede hacer doble clic en **`iniciar.bat`**. La ventana muestra en la
parte inferior izquierda el estado de la conexión:
`● PostgreSQL conectado` (verde) o `● Sin conexión a PostgreSQL` (rojo).

#### Alternativa para crear la base (pgAdmin / psql)

Si prefiere hacerlo desde pgAdmin:

1. Clic derecho en *Databases* → *Create* → *Database…* → nombre:
   `barberia_joel` → *Save*.
2. Clic derecho sobre `barberia_joel` → *Query Tool* → abrir el archivo
   `schema.sql` → ejecutar (F5).

Con `psql` (agregue la contraseña cuando la pida):

```powershell
psql -h localhost -U postgres -d barberia_joel -f schema.sql
```

---

## 4. Uso del sistema

1. **Panel principal:** al abrir la aplicación verá los ingresos, gastos y
   resultado del mes actual, además de accesos rápidos a cada módulo.
2. **Registrar ingreso:** escriba la fecha (`dd/mm/aaaa`, el botón *Hoy* la
   coloca automáticamente), elija o escriba el concepto y digite el valor.
   Presione *Guardar ingreso* (o la tecla Enter). El registro aparece en la
   tabla de ingresos recientes.
3. **Registrar gasto:** funciona igual, pero en la tabla `gastos`.
4. **Consultar movimientos:** use los filtros y presione *Buscar*. La tabla
   muestra fecha, tipo, concepto y valor; debajo se calculan los totales.
   Para eliminar un registro selecciónelo en la tabla y presione
   *Eliminar seleccionado* (se pide confirmación).
5. **Resumen diario:** escriba la fecha que desea revisar (o presione *Hoy* y
   *Consultar día*). Las tarjetas muestran los ingresos, los gastos y el
   resultado del día: si es positivo aparece en verde como **Ganancia del día**
   y si es negativo aparece en rojo como **Pérdida del día** con el monto
   perdido. La tabla inferior muestra el detalle de cada día del mes; puede
   cambiar el mes y el año en los selectores de la derecha.
6. **Resumen mensual:** elija el mes y el año; el cálculo se actualiza al
   seleccionar o al presionar *Actualizar*. Verde indica utilidad; rojo indica
   pérdida.

---

## 5. Base de datos

Tablas creadas por `setup_db.py` / `schema.sql`:

| Tabla      | Columnas principales                                        |
|------------|-------------------------------------------------------------|
| `ingresos` | `id`, `fecha`, `concepto`, `valor`, `creado_en`             |
| `gastos`   | `id`, `fecha`, `concepto`, `valor`, `creado_en`             |

- `id`: número único de cada movimiento (se genera solo).
- `fecha`: fecha del movimiento (`DATE`).
- `concepto`: descripción del servicio o del gasto (hasta 150 caracteres).
- `valor`: monto en dólares (`NUMERIC(10,2)`), mayor que cero.
- `creado_en`: fecha y hora en que se guardó el registro.

Consultas útiles para el **Anexo 5** (ejecutar en pgAdmin → Query Tool):

```sql
-- Ver la estructura de las tablas
SELECT table_name, column_name, data_type
FROM information_schema.columns
WHERE table_name IN ('ingresos', 'gastos')
ORDER BY table_name, ordinal_position;

-- Ver todos los ingresos y gastos
SELECT * FROM ingresos ORDER BY fecha DESC;
SELECT * FROM gastos ORDER BY fecha DESC;

-- Comprobar el total de un mes (ejemplo: diciembre de 2026)
SELECT 'Ingresos' AS tipo, COALESCE(SUM(valor), 0) AS total
FROM ingresos WHERE fecha >= '2026-12-01' AND fecha < '2027-01-01'
UNION ALL
SELECT 'Gastos', COALESCE(SUM(valor), 0)
FROM gastos WHERE fecha >= '2026-12-01' AND fecha < '2027-01-01';
```

No muestre en las capturas la contraseña de `config.json` ni cadenas de
conexión con credenciales.

---

## 6. Pruebas del sistema

### Pruebas automáticas (opcionales, como evidencia adicional)

```powershell
python -X utf8 -m unittest discover -s tests -v
```

- `tests/test_utilidades.py`: valida fechas, montos, conceptos y formato de
  moneda (no necesita base de datos).
- `tests/test_bd.py`: crea y usa una base de datos **de pruebas** llamada
  `barberia_joel_pruebas` (nunca toca la base real `barberia_joel`), inserta,
  consulta, resume y elimina registros.

### Tabla de pruebas manuales para la memoria técnica

Use datos de demostración (no información privada real) y marque cada caso
solamente después de ejecutarlo:

| N.° | Caso de prueba | Pasos | Resultado esperado |
|-----|----------------|-------|--------------------|
| 1 | Guardar un ingreso | Registrar ingreso, fecha actual, concepto "Corte de cabello", valor `8.50` | Mensaje de confirmación y el registro aparece en *Ingresos recientes* y en *Consultar movimientos*. |
| 2 | Guardar un gasto | Registrar gasto, fecha actual, concepto "Compra de insumos", valor `12.75` | Mensaje de confirmación y aparece en *Gastos recientes*. |
| 3 | Validar datos incorrectos | Dejar el concepto vacío o escribir valor `0`, `abc` o fecha `31/02/2026` | La aplicación no guarda y muestra un mensaje de error claro en el formulario. |
| 4 | Consultar movimientos | Abrir *Consultar movimientos*, filtrar por tipo, fechas o concepto | La tabla muestra solo los registros que cumplen el filtro y los totales son correctos. |
| 5 | Revisar resumen diario (ganancia y pérdida) | Abrir *Resumen diario*, consultar un día con ingresos mayores que los gastos y otro día con gastos mayores que los ingresos; revisar la tabla del mes | En el primer día aparece en verde "Ganancia del día" con el monto; en el segundo aparece en rojo "Pérdida del día" con el monto perdido. La tabla muestra cada día como Ganancia o Pérdida y los totales coinciden. |
| 6 | Revisar resumen mensual | Abrir *Resumen mensual*, elegir el mes y año de los datos de prueba | Ingresos totales − Gastos totales = Resultado mostrado; coincide con la suma manual. |
| 7 | Conexión con la base de datos | Ver el indicador inferior izquierdo e intentar guardar un movimiento | Indica "PostgreSQL conectado" y el registro queda guardado en la base. |
| 8 | Eliminar un registro | Seleccionar un registro de prueba en la consulta y pulsar *Eliminar seleccionado* | Pide confirmación, elimina el registro y actualiza los totales. |

---

## 7. Copias de seguridad

Con `pg_dump` (incluido con PostgreSQL) y la contraseña del usuario:

```powershell
pg_dump -h localhost -U postgres -d barberia_joel -F c -f respaldo_barberia_joel.backup
```

Para restaurar en una base nueva (por ejemplo, tras una pérdida):

```powershell
createdb -h localhost -U postgres barberia_joel
pg_restore -h localhost -U postgres -d barberia_joel respaldo_barberia_joel.backup
```

Guarde el respaldo en una ubicación distinta de la computadora principal
(USB, disco externo o nube) y proteja el archivo. No se afirma que la aplicación
haga respaldos automáticos: es un procedimiento que debe realizar el responsable.

---

## 8. Solución de problemas

| Mensaje / síntoma | Causa probable | Solución |
|-------------------|----------------|----------|
| "No se pudo conectar con PostgreSQL" y el error menciona *Connection refused* | El servicio de PostgreSQL está detenido o el puerto no es el correcto. | Abra *Servicios* de Windows (`services.msc`), busque `postgresql-x64-18` (o similar) e inícielo. Luego abra **Configurar conexión** y verifique el puerto. |
| Error de autenticación (*password authentication failed*) | La contraseña no es correcta. | Abra **Configurar conexión a PostgreSQL**, escriba la contraseña correcta, pruebe la conexión y guarde. En modo código fuente, corríjala en `config.json`. |
| "database does not exist" | No se preparó la base de datos. | En la versión instalada, abra **Configurar conexión** y pulse *Guardar y preparar base de datos*. En modo código fuente, ejecute `python setup_db.py`. |
| La versión instalada no encuentra `config.json` | Es la primera vez que se abre o se cambió de usuario de Windows. | Abra **Configurar conexión a PostgreSQL** en el menú Inicio; la configuración se guarda en `%APPDATA%\BarberiaJoel\config.json`. |
| Aparece un aviso de SmartScreen al ejecutar el instalador | El instalador no tiene firma digital (es un proyecto escolar). | Pulse *Más información → Ejecutar de todas formas* solo si copió el archivo de una fuente confiable. |
| `ModuleNotFoundError: No module named 'psycopg2'` | Faltan las dependencias al usar el código fuente. | Ejecute `python -m pip install -r requirements.txt`. En la versión instalada no ocurre porque Psycopg2 va incluido. |
| `python` no se reconoce como comando | Python no está en el PATH. | Reinstale Python marcando "Add python.exe to PATH" o use el lanzador `py app.py`. |
| El indicador dice "Sin conexión a PostgreSQL" | La conexión falló al abrir la aplicación. | Revise el mensaje mostrado, inicie PostgreSQL y vuelva a abrir la aplicación. |
| Un valor con coma no se acepta | Formato no reconocido. | Use hasta dos decimales: `12.50` o `12,50`. |

---

## 9. Evidencias sugeridas para los anexos

- **Anexo 1 (código fuente):** captura de un editor (VS Code, IDLE o Bloc de
  notas) mostrando, por ejemplo, `app.py` o `db.py`. Evite mostrar `config.json`
  con la contraseña.
- **Anexo 2 (pantalla principal):** captura del panel principal con datos de
  demostración.
- **Anexo 3 (registro de ingresos):** formulario de ingreso con datos de prueba
  y la tabla de ingresos recientes.
- **Anexo 4 (registro de gastos):** formulario de gasto con datos de prueba.
- **Evidencia adicional (opcional):** captura de *Resumen diario* mostrando un
  día con ganancia y otro día con pérdida (si agregó esta función a la memoria
  técnica).
- **Anexo 5 (base de datos PostgreSQL):** pgAdmin mostrando las tablas
  `ingresos` y `gastos`, o una captura de las consultas de la sección 5.
  Oculte contraseñas.
- **Anexo 6 (instalación en la computadora del cliente):** fotografía de la
  aplicación abierta en el equipo destinado a Barbería Joel; también puede
  incluir una captura del **instalador** (`Instalador_BarberiaJoel_1.0.0.exe`)
  y del acceso directo creado en el escritorio.
- **Anexo 7 (pruebas y entrega):** capturas de los casos de prueba de la
  sección 6 y, si corresponde, fotografía de la entrega.

Cada figura debe llevar su número y título en APA 7 (por ejemplo,
*Figura 2. Pantalla principal del sistema de registro contable simplificado.*)
y una nota si es necesaria. Use datos ficticios o de demostración: no publique
información real del negocio sin autorización.

---

## 10. Nota sobre el alcance

El sistema es una herramienta de apoyo para organizar ingresos y gastos. El
resultado del periodo es una resta simple (ingresos − gastos) y no sustituye
una contabilidad formal, una declaración tributaria ni una auditoría. La
información depende de que el usuario registre todos los movimientos de forma
completa y revise los datos.

---

## 11. Cómo se genera el instalador (para el estudiante)

El archivo `instalador/salida/Instalador_BarberiaJoel_1.0.0.exe` no se guarda
dentro del repositorio por su tamaño (≈ 39 MB): se publica en la sección
**Releases** de GitHub. Si se modifica el código y se quiere volver a crear el
instalador:

1. Instale **PyInstaller** (solo en la computadora de desarrollo):

   ```powershell
   python -m pip install pyinstaller
   ```

2. Instale **Inno Setup 6** (https://jrsoftware.org/isdl.php) en la misma
   computadora. El instalador de Inno Setup también sirve para compilar el
   archivo `instalador/instalador.iss`.

3. Desde la carpeta del proyecto ejecute:

   ```powershell
   powershell -ExecutionPolicy Bypass -File .\instalador\construir_instalador.ps1
   ```

   El script:
   - Genera con PyInstaller los ejecutables `BarberiaJoel.exe`,
     `ConfigurarBarberia.exe` y `PrepararBase.exe` en `instalador/dist/`.
   - Compila `instalador/instalador.iss` con Inno Setup y deja el instalador
     final en `instalador/salida/Instalador_BarberiaJoel_1.0.0.exe`.

4. Para cambiar la versión, edite `#define MiVersion` en
   `instalador/instalador.iss` y `FileVersion` en
   `instalador/version_info.txt`.

**Nota sobre el alcance del instalador:** incluye el programa, Python, Tkinter
y Psycopg2, pero **no incluye PostgreSQL**. PostgreSQL es un servidor de base de
datos independiente que debe instalarse una vez en la computadora donde se usará
el sistema; el asistente **Configurar conexión** guía la conexión y crea la base
de datos y las tablas.
