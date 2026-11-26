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

## Estructura del repositorio

```
Tasa-Politica-Monetaria/
├── README.md
├── requirements.txt
├── .env.example            # plantilla de credenciales (el .env real NO se sube)
├── .gitignore
├── src/
│   ├── carga_db.py         # Hito 2: API (BDE BCCh + FRED) -> SQLite
│   └── dashboard.py        # Hito 3: dashboard generado solo desde la base SQL
├── db/
│   └── macro.db            # base SQLite: bloques, series_catalogo, observaciones, log_carga
├── sql/
│   ├── 01_vistas.sql       # vistas: v_obs_mensual, v_transformaciones, v_panel, v_panel_d12
│   ├── 04_resumen_por_bloque.sql
│   ├── 05_resumen_tpm_anual.sql
│   └── 06_huecos_mensuales.sql
├── notebooks/
│   ├── analisis_tpm.ipynb  # Hito 2: análisis exploratorio, coyuntura y relaciones
│   └── hito3_tpm.ipynb     # Hito 3: modelos, evaluación fuera de muestra, proyección y dashboard
├── figuras/                # figuras generadas por hito3_tpm.ipynb (las del informe)
└── informe/
    ├── Hito1_Propuesta_TPM.pdf
    ├── Informe_Final_Hito3_TPM.pdf
    └── Presentacion_Hito3_TPM.pdf
```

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
```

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
- **Regla de Taylor con suavizamiento**, estimada por MCO con errores HAC de Newey-West.
- **Evaluación:** dos benchmarks ingenuos (caminata aleatoria y promedio histórico). Métricas RMSE, MAE, sesgo, Theil U, R² fuera de muestra y prueba de Diebold-Mariano.

## Entregables por hito

| Hito | Entregable |
|---|---|
| 1 | `informe/Hito1_Propuesta_TPM.pdf` |
| 2 | `src/carga_db.py`, `db/macro.db`, `sql/`, `notebooks/analisis_tpm.ipynb` |
| 3 | `notebooks/hito3_tpm.ipynb`, `src/dashboard.py`, `figuras/`, `informe/Informe_Final_Hito3_TPM.pdf`, presentación |

## Uso de herramientas de IA

Usamos asistentes de IA como apoyo para programar y redactar, según lo permite la sección 8 del portafolio. Todas las decisiones de especificación fueron revisadas por el equipo, y las cifras se verificaron ejecutando el código del repositorio.

## Fuentes

- Banco Central de Chile, Base de Datos Estadísticos (BDE): <https://si3.bcentral.cl/estadisticas>
- Federal Reserve Bank of St. Louis, FRED: <https://fred.stlouisfed.org>
- Banco Central de Chile, Informe de Política Monetaria (dic-2025 y sep-2026)

*Ejercicio académico. Las proyecciones no constituyen pronósticos oficiales ni recomendaciones de inversión.*
