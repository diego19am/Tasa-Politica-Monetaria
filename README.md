# Trayectoria de la Tasa de Política Monetaria (TPM) de Chile

**Ciencia de Datos para Economía (ICO09425) · Escuela de Ingeniería Comercial, Universidad Diego Portales**

**Equipo:** Diego Alarcon · Francisco Vera · Martyn Sanhueza · Benjamin Tomckowiack
**Rol asumido:** área de estudios de un banco central
**Versión final del Hito 3:** tag [`hito-3`](../../tree/hito-3)

---

## Pregunta de investigación

> ¿Cuál es la trayectoria más probable de la TPM en los próximos 24 meses, en qué medida es consistente con una regla de Taylor estimada con datos chilenos frente a un modelo de series de tiempo, y cuáles son los principales riesgos al alza y a la baja?

## Resultado principal

Con datos hasta octubre de 2026, la proyección central lleva la TPM desde **4,50%** a **4,30% en octubre de 2027** y **4,07% en octubre de 2028**: estabilidad con un sesgo moderado a la baja. La incertidumbre es amplia (banda de 80% entre 1,5% y 6,6% a 24 meses). En la evaluación fuera de muestra (jul-2023 a oct-2026), el ARIMA, la regla de Taylor y su combinación tienen menor RMSE que el benchmark ingenuo en todos los horizontes. La diferencia, sin embargo, no es estadísticamente significativa hasta 12 meses. El detalle está en el [informe final](informe/Informe_Final_Hito3_TPM.pdf).

---

## Interpretación económica

### Cómo funciona la TPM (los mecanismos que pone a prueba el proyecto)

La TPM es el costo del dinero a un día que fija el Banco Central de Chile (BCCh) para que la inflación esté en 3% en un horizonte de dos años. Su efecto pasa por una cadena con 12 a 24 meses de rezago:

```
TPM ↑ → tasas de mercado ↑ (créditos, depósitos, bonos) → consumo e inversión ↓
    → demanda ↓ (brecha de actividad negativa) → inflación ↓ hacia la meta de 3%
```

A esa cadena se suman tres mecanismos de la propuesta (Hito 1):
- **Canal cambiario:** si la TPM queda muy bajo la tasa de la Fed, el peso se deprecia y encarece lo importado.
- **Expectativas ancladas:** si la gente cree en la meta, el BCCh no necesita reaccionar a cada shock.
- **Gradualismo:** la TPM se mueve de a 25 pb y en secuencias, por eso es muy persistente.

Los datos respaldan los dos canales principales: la inflación y las expectativas anticipan a la TPM con 3 a 6 meses de rezago, y los aumentos del desempleo anteceden recortes. La relación con la Fed y con el dólar no es robusta fuera de 2020-2023.

### Coyuntura: ¿por qué el BCCh no baja la TPM?

La TPM está en 4,50% desde diciembre de 2025. Hay razones para bajarla: la inflación de fondo ya está en la meta (subyacente 3,2%, expectativas a dos años en 3,0%) y hay holgura (desempleo 9,6%, Imacec −0,2%). También hay razones para esperar:
- la inflación total está en 4,1% por un shock de combustibles que hay que confirmar como transitorio;
- la TPM está solo 0,75 pp sobre la Fed;
- 4,5% ya está dentro del rango de tasa neutral del BCCh (3,75%–4,75%).

### Lo que dice la regla de Taylor

Con datos 2010-2026, el BCCh cumple el **principio de Taylor** (β_π = 1,43 > 1). Si la inflación sube 1 pp, la TPM sube 1,43 pp en el largo plazo; la tasa real sube 0,43 pp y eso enfría la demanda. Además reacciona a la actividad (β_y = 0,51) y se mueve gradualmente: cada mes cierra solo 5% de la distancia a la tasa de la regla (ρ = 0,95). Esta respuesta, sin embargo, depende del ciclo de alzas 2021-22.

### El hallazgo central: la tasa neutral

La tasa neutral es la TPM que ni estimula ni enfría la economía, y no se observa: se estima. La neutral implícita en nuestra regla es 3,1% (promedio 2010-2026); la del BCCh, 3,75%–4,75%.
- **Con la neutral histórica,** la regla pide bajar la TPM hacia ~4%.
- **Con la neutral del BCCh (4,25%),** la regla es coherente con mantenerla en ~4,5%.

La diferencia entre nuestros dos modelos es, en el fondo, una pregunta sobre cuál es la neutral.

### Qué significa la proyección para la economía

- **Tasa real:** con expectativas en 3%, la TPM real queda entre 1,1 y 1,3 pp hasta 2028. Es una política levemente contractiva.
- **Crédito:** con uno o dos recortes en dos años, las tasas de créditos y bonos se moverían poco.
- **Tipo de cambio:** con un diferencial de 0,75 pp con la Fed, recortes más rápidos presionarían al peso.
- **Riesgos al alza:** inflación persistente o neutral más alta, con la TPM en ~4,5%–4,8% y sin recortes.
- **Riesgos a la baja:** una actividad más débil, con la TPM cerca de 2,9% en 2028.

---

## Estructura del repositorio

```
Tasa-Politica-Monetaria/
├── README.md
├── requirements.txt
├── .env.example            # plantilla de credenciales (el .env real NO se sube)
├── .gitignore
├── src/
│   ├── config.py           # rutas y credenciales (leídas desde .env)
│   ├── extraccion.py       # funciones de conexión a las APIs (BDE BCCh + FRED)
│   ├── carga_db.py         # Hito 2: API -> db/macro.db (catálogo de las 14 series)
│   ├── aplicar_sql.py      # crea las vistas de sql/01_vistas.sql en la base
│   ├── exportar_powerbi.py # vista consolidada para Power BI (opcional)
│   └── dashboard.py        # Hito 3: dashboard generado solo desde la base SQL
├── db/                     # NO se versiona (.gitignore): aquí va macro.db
├── data/                   # carpeta de trabajo local (vacía en el repo)
├── sql/
│   ├── 00_esquema_macro.sql # tablas de macro.db: bloques, series_catalogo, observaciones, log_carga
│   ├── 01_esquema.sql      # esquema de la plantilla del curso (no lo usa macro.db)
│   ├── 01_vistas.sql       # vistas: v_obs_mensual, v_transformaciones, v_panel, v_panel_d12
│   ├── 02_consultas_ejemplo.sql
│   ├── 04_resumen_por_bloque.sql
│   ├── 05_resumen_tpm_anual.sql
│   └── 06_huecos_mensuales.sql
├── notebooks/
│   ├── 01_pipeline_datos.ipynb   # plantilla del curso: extracción, carga y SQL
│   ├── 02_analisis_ejemplo.ipynb # plantilla del curso: ejemplo con una serie
│   ├── analisis_tpm.ipynb        # Hito 2: análisis exploratorio, coyuntura y relaciones
│   └── hito3_tpm.ipynb           # Hito 3: modelos, evaluación fuera de muestra, proyección y dashboard
├── figuras/                # f1-f8 y dashboard_tpm.png, generadas por hito3_tpm.ipynb
├── dashboard/
│   └── README_powerbi.md   # cómo conectar Power BI a la base (opcional)
├── docs/
│   └── razones_series.md   # razón económica de cada serie
└── informe/
    ├── Hito1_Propuesta_TPM.pdf
    └── Informe_Final_Hito3_TPM.pdf
```

`db/macro.db` contiene las tablas `bloques`, `series_catalogo`, `observaciones` y `log_carga` (Hito 2), y las que escribe el notebook del Hito 3: `pronosticos_oos`, `metricas_oos`, `proyeccion_tpm` y `resultados_taylor`. No se sube al repositorio.

## Pipeline

```
API BDE (BCCh) + API FRED
        │  src/carga_db.py
        ▼
SQLite db/macro.db  (3 tablas relacionadas + log de cargas)
        │  sql/01_vistas.sql  (último dato del mes, var. 12m, medias móviles, panel mensual)
        ▼
notebooks/hito3_tpm.ipynb
   ├─ diagnóstico de coyuntura y análisis de relaciones
   ├─ brecha de actividad (filtro HP de una cola)
   ├─ Modelo 1: ARIMA(1,1,1)        ─┐
   ├─ Modelo 2: regla de Taylor     ─┼─ evaluación fuera de muestra vs benchmark ingenuo
   ├─ combinación ARIMA-Taylor      ─┘   (origen móvil, ventana expansiva, h = 1..24)
   ├─ proyección a 24 meses y escenarios de riesgo
   └─ escribe resultados en macro.db: pronosticos_oos, metricas_oos, proyeccion_tpm, resultados_taylor
        │  src/dashboard.py
        ▼
figuras/dashboard_tpm.png
```

---

## Cómo ejecutar el proyecto desde cero

### 1. Clonar e instalar dependencias (Python 3.10 o superior)

```bash
git clone https://github.com/diego19am/Tasa-Politica-Monetaria.git
cd Tasa-Politica-Monetaria
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configurar las credenciales de las APIs

La API de la BDE del Banco Central requiere usuario y clave (registro gratuito en <https://si3.bcentral.cl/estadisticas>), y FRED requiere una API key (<https://fred.stlouisfed.org/docs/api/api_key.html>).

```bash
cp .env.example .env               # luego completar .env con sus credenciales
```

El archivo `.env` está en `.gitignore`: **las credenciales nunca se suben al repositorio.**

### 3. Descargar los datos y construir la base

```bash
python src/carga_db.py --hasta 2026-10-19
python src/aplicar_sql.py
```

`carga_db.py` crea `db/macro.db` con el esquema de `sql/00_esquema_macro.sql`, descarga las 14 series desde enero de 2003 y registra cada descarga en `log_carga`. Debe terminar con 14 `[OK]`. `aplicar_sql.py` crea las vistas.

Si `db/macro.db` ya tiene datos, `carga_db.py` se detiene y no modifica la base. Para recargarla hay que agregar `--forzar`. Para construir una base aparte, sin tocar la existente, se usa `--db otra/ruta.db`.

- `--hasta 2026-10-19` es la fecha de corte usada en el informe final (registrada en la tabla `log_carga`). Con esa fecha se reproducen **exactamente** las cifras, tablas y figuras del informe.
- Sin `--hasta`, se descargan los datos hasta hoy: los modelos se re-estiman con la información nueva y las cifras cambian (es el uso normal como monitor).

### 4. Ejecutar los modelos

```bash
cd notebooks
jupyter notebook hito3_tpm.ipynb       # Kernel → Restart & Run All
```

Tarda entre 2 y 5 minutos; la parte más lenta es la evaluación fuera de muestra, que re-estima el ARIMA en cada mes. El notebook:
- recrea las vistas desde `sql/01_vistas.sql`;
- guarda las figuras en `figuras/` (las mismas del informe);
- escribe en `macro.db` las tablas `pronosticos_oos`, `metricas_oos`, `proyeccion_tpm` y `resultados_taylor`.

**Alternativa en Google Colab:** subir `hito3_tpm.ipynb`, y en el panel de archivos subir `macro.db` y `01_vistas.sql`. Luego, *Entorno de ejecución → Ejecutar todas*.

### 5. Regenerar el dashboard

```bash
cd ..
python src/dashboard.py                # lee solo desde db/macro.db
```

Genera `figuras/dashboard_tpm.png`. El dashboard incluye:
- la TPM con el último dato destacado;
- la proyección con el benchmark ingenuo y su banda;
- un semáforo de coyuntura;
- indicadores derivados (tasa de Taylor, TPM real);
- los escenarios de riesgo;
- el RMSE fuera de muestra.

---

## Datos

14 series descargadas por API, mensuales desde 2003 (las diarias se llevan a mensual con el último dato del mes):

| Bloque | Series | Fuente |
|---|---|---|
| Política monetaria | TPM | BCCh (BDE) |
| Precios | IPC general e IPC sin volátiles (var. 12m) | BCCh (BDE), INE |
| Expectativas | Encuesta de Expectativas Económicas a 11 y 23 meses | BCCh (BDE) |
| Actividad y empleo | Imacec, tasa de desocupación | BCCh (BDE), INE |
| Tipo de cambio | Dólar observado, tipo de cambio real | BCCh (BDE) |
| Tasas de mercado | BCP y BCU a 5 años (mercado secundario) | BCCh (BDE) |
| Externo | Precio del cobre, Federal Funds Rate, CPI de EE.UU. | BCCh (BDE), FRED |

El catálogo completo, con los códigos de serie, está en la tabla `series_catalogo` y en la Tabla 1 del informe.

## Decisiones principales

Todas están justificadas en el notebook y en el informe. Las diferencias respecto de la propuesta (Hito 1) y los pendientes del Hito 2 se registran en la **sección 3.1 del informe**.

- **Partición:** entrenamiento ene-2003 a jun-2023; evaluación jul-2023 a oct-2026, con origen móvil y ventana expansiva.
- **Prevención de *look-ahead bias*:** los regresores entran con su rezago de publicación (IPC y expectativas en *t−1*, Imacec en *t−2*). La brecha de actividad usa un filtro HP de una cola.
- **ARIMA(1,1,1):** d = 1 según ADF; el orden se eligió por BIC con la muestra de entrenamiento. La parte estacional se probó y se descartó.
- **Regla de Taylor con suavizamiento**, estimada por MCO con errores HAC de Newey-West. Con la muestra completa (2010-2026): ρ ≈ 0,95, β_π ≈ 1,4 (cumple el principio de Taylor), β_y ≈ 0,5 y neutral implícita ≈ 3,1%. **Limitación principal:** la regla no es estable; sin 2020-2023, β_π cae a 0,45 y deja de ser significativo.
- **Combinación ARIMA-Taylor** (promedio simple) como proyección central, con banda de 80% construida con los errores fuera de muestra (±1,28·RMSE por horizonte), porque los residuos del ARIMA no son normales (curtosis ≈ 13).
- **Evaluación:** dos benchmarks ingenuos (caminata aleatoria y promedio histórico). Métricas RMSE, MAE, sesgo, Theil U, R² fuera de muestra y prueba de Diebold-Mariano.

## Entregables por hito

| Hito | Entregable |
|---|---|
| 1 | `informe/Hito1_Propuesta_TPM.pdf` |
| 2 | `src/carga_db.py`, `db/macro.db` (local, no versionada), `sql/`, `notebooks/analisis_tpm.ipynb` |
| 3 | `notebooks/hito3_tpm.ipynb`, `src/dashboard.py`, `figuras/`, `informe/Informe_Final_Hito3_TPM.pdf` |

## Uso de herramientas de IA

Usamos asistentes de IA como apoyo para programar y redactar, según lo permite la sección 8 del portafolio. Todas las decisiones de especificación fueron revisadas por el equipo, y las cifras se verificaron ejecutando el código del repositorio.

## Fuentes

- Banco Central de Chile, Base de Datos Estadísticos (BDE): <https://si3.bcentral.cl/estadisticas>
- Federal Reserve Bank of St. Louis, FRED: <https://fred.stlouisfed.org>
- Banco Central de Chile, Informe de Política Monetaria (dic-2025 y sep-2026)

*Ejercicio académico. Las proyecciones no constituyen pronósticos oficiales ni recomendaciones de inversión.*
