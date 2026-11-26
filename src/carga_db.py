"""
Hito 2: descarga las 14 series por API (BDE del BCCh + FRED) y construye db/macro.db.

Flujo:
  1. Crea el esquema con sql/00_esquema_macro.sql: bloques, series_catalogo,
     observaciones y log_carga.
  2. Registra los bloques y el catálogo de series (definidos abajo).
  3. Descarga cada serie y guarda las observaciones tal como vienen de la API:
     un dato faltante queda como NULL (no se rellena ni se descarta).
  4. Anota cada descarga en log_carga (estado, n.º de observaciones, faltantes).

Las vistas (último dato del mes, var. 12m, panel mensual) se crean después con
    python src/aplicar_sql.py
o al correr notebooks/hito3_tpm.ipynb, que las recrea desde sql/01_vistas.sql.

Uso desde la raíz del repositorio:
    python src/carga_db.py --hasta 2026-10-19    # fecha de corte del informe final
    python src/carga_db.py                       # datos hasta hoy
    python src/carga_db.py --db otra/ruta.db     # construir en otra ruta

Protección: si la base de destino ya tiene datos, el script se detiene sin
tocarla. Para recargar sobre una base existente hay que pasar --forzar.
"""
from __future__ import annotations

import argparse
import math
import sqlite3
from datetime import date, datetime
from pathlib import Path

try:
    import config
    from extraccion import URL_BCCH, URL_FRED, enmascarar, pedir_json
except ImportError:  # permite importar como src.carga_db
    from src import config  # type: ignore
    from src.extraccion import URL_BCCH, URL_FRED, enmascarar, pedir_json  # type: ignore

RUTA_DB = config.RAIZ / "db" / "macro.db"
RUTA_ESQUEMA = config.RUTA_SQL / "00_esquema_macro.sql"
DESDE = "2003-01-01"

BLOQUES = [
    (1, "Politica monetaria"),
    (2, "Expectativas"),
    (3, "Precios"),
    (4, "Actividad"),
    (5, "Empleo"),
    (6, "Tipo de cambio"),
    (7, "Tasas"),
    (8, "Externo"),
]

# (codigo, alias, nombre, fuente, frecuencia, unidad, tipo, bloque_id, notas)
# La razón económica de cada serie está en docs/razones_series.md.
CATALOGO = [
    ("F022.TPM.TIN.D001.NO.Z.D", "tpm", "Tasa de politica monetaria", "BDE", "Diaria", "%", "nivel", 1,
     "Diaria; se agrega a mensual (ultimo valor del mes)"),
    ("F089.IPC.V12.14.M", "eee_12m", "Expectativas inflacion EEE a 11 meses (mediana)", "BDE", "Mensual", "%", "nivel", 2,
     "Horizonte 11 meses; alias historico eee_12m"),
    ("F089.IPC.V12.15.M", "eee_24m", "Expectativas inflacion EEE a 23 meses (mediana)", "BDE", "Mensual", "%", "nivel", 2,
     "Horizonte 23 meses; alias historico eee_24m"),
    ("G073.IPC.V12.2023.M", "ipc_12m", "IPC general var. 12 meses (empalme BCCh, base 2023)", "BDE", "Mensual", "%", "variacion", 3,
     "Empalme BCCh: no coincide exacto con cifras oficiales INE"),
    ("G073.IPCSV.V12.2023.M", "ipc_sv", "IPC sin volatiles var. 12 meses (empalme BCCh)", "BDE", "Mensual", "%", "variacion", 3,
     "Medida subyacente; reemplaza IPCX1 (discontinuado en 2018)"),
    ("F032.IMC.IND.Z.Z.EP18.Z.Z.0.M", "imacec", "Imacec empalmado (2018=100)", "BDE", "Mensual", "indice", "indice", 4,
     ""),
    ("F049.DES.TAS.INE9.10.M", "desempleo", "Tasa de desocupacion INE", "BDE", "Mensual", "%", "nivel", 5,
     "Serie parte en 2010-03"),
    ("F073.TCO.PRE.HIST.M", "dolar", "Dolar observado (mensual)", "BDE", "Mensual", "CLP/USD", "nivel", 6,
     ""),
    ("F073.TCR.IND.199101.M", "tcr", "Tipo de cambio real", "BDE", "Mensual", "indice", "nivel", 6,
     ""),
    ("F022.BCLP.TIS.AN05.NO.Z.D", "bcp5", "Tasa BCP 5 anos, mercado secundario (nominal)", "BDE", "Diaria", "%", "nivel", 7,
     "Diaria -> ultimo valor del mes; reemplaza BCU5 licitado (termino en 2017)"),
    ("F022.BUF.TIS.AN05.UF.Z.D", "bcu5r", "Tasa BCU/BTU 5 anos, mercado secundario (real, UF)", "BDE", "Diaria", "%", "nivel", 7,
     "Diaria -> ultimo valor del mes; tasa real de largo plazo"),
    ("F019.PPB.PRE.40.M", "cobre", "Precio cobre BML", "BDE", "Mensual", "USD/lb", "nivel", 8,
     ""),
    ("FEDFUNDS", "fedfunds", "Federal Funds Rate", "FRED", "Mensual", "%", "nivel", 8,
     ""),
    ("CPIAUCSL", "cpi_usa", "CPI EE.UU. (SA)", "FRED", "Mensual", "indice", "indice", 8,
     ""),
]


# ------------------------------------------------------------
# Descarga: se conservan los faltantes como None
# ------------------------------------------------------------
def _a_float(texto) -> float | None:
    try:
        v = float(texto)
    except (TypeError, ValueError):  # 'NaN' (BDE) o '.' (FRED)
        return None
    return None if math.isnan(v) else v


def descargar_bde(codigo: str, desde: str, hasta: str) -> list[tuple[str, float | None]]:
    if not (config.BCCH_USUARIO and config.BCCH_PASSWORD):
        raise RuntimeError("Faltan BCCH_USUARIO y BCCH_PASSWORD en el archivo .env")
    params = {"user": config.BCCH_USUARIO, "pass": config.BCCH_PASSWORD, "timeseries": codigo,
              "firstdate": desde, "lastdate": hasta, "function": "GetSeries"}
    obs = pedir_json(URL_BCCH, params).get("Series", {}).get("Obs") or []
    return [(datetime.strptime(o["indexDateString"], "%d-%m-%Y").date().isoformat(), _a_float(o.get("value")))
            for o in obs]


def descargar_fred(codigo: str, desde: str, hasta: str) -> list[tuple[str, float | None]]:
    if not config.FRED_API_KEY:
        raise RuntimeError("Falta FRED_API_KEY en el archivo .env")
    params = {"series_id": codigo, "api_key": config.FRED_API_KEY, "file_type": "json",
              "observation_start": desde, "observation_end": hasta}
    obs = pedir_json(URL_FRED, params).get("observations") or []
    return [(o["date"], _a_float(o.get("value"))) for o in obs]


# ------------------------------------------------------------
# Carga
# ------------------------------------------------------------
def tiene_datos(ruta: Path) -> bool:
    if not ruta.exists():
        return False
    con = sqlite3.connect(f"file:{ruta.as_posix()}?mode=ro", uri=True)
    try:
        return con.execute("SELECT EXISTS (SELECT 1 FROM observaciones)").fetchone()[0] == 1
    except sqlite3.OperationalError:  # base sin la tabla observaciones
        return False
    finally:
        con.close()


def main(ruta: Path, desde: str, hasta: str, forzar: bool) -> None:
    if tiene_datos(ruta) and not forzar:
        raise SystemExit(
            f"{ruta} ya tiene datos y no se modificó.\n"
            "Para recargarla sobre la base existente, agregue --forzar "
            "(o use --db para construir una base nueva en otra ruta)."
        )
    ruta.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(ruta)
    con.executescript(RUTA_ESQUEMA.read_text(encoding="utf-8"))
    with con:
        con.executemany("INSERT OR REPLACE INTO bloques (bloque_id, bloque) VALUES (?, ?)", BLOQUES)
        con.executemany(
            "INSERT OR REPLACE INTO series_catalogo (codigo, alias, nombre, fuente, frecuencia, unidad, tipo, bloque_id, notas) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", CATALOGO)
    print(f"[OK] Esquema y catálogo: {len(BLOQUES)} bloques, {len(CATALOGO)} series.")
    print(f"Descargando desde {desde} hasta {hasta} -> {ruta}")

    n_ok = 0
    for codigo, alias, _nombre, fuente, *_ in CATALOGO:
        try:
            descargar = descargar_bde if fuente == "BDE" else descargar_fred
            obs = descargar(codigo, desde, hasta)
            if not obs:
                raise ValueError("la API no devolvió observaciones")
            faltantes = sum(v is None for _, v in obs)
            with con:  # una transacción por serie: si algo falla, la serie queda como estaba
                con.execute("DELETE FROM observaciones WHERE codigo = ?", (codigo,))
                con.executemany("INSERT INTO observaciones (codigo, fecha, valor) VALUES (?, ?, ?)",
                                [(codigo, f, v) for f, v in obs])
                con.execute("INSERT INTO log_carga (codigo, estado, n_obs, detalle) VALUES (?, 'OK', ?, ?)",
                            (codigo, len(obs), f"{faltantes} faltantes"))
            n_ok += 1
            print(f"  [OK] {alias}: {len(obs)} obs. ({faltantes} faltantes), hasta {obs[-1][0]}")
        except Exception as e:  # noqa: BLE001 - se informa y se sigue con las demás
            detalle = enmascarar(str(e))
            with con:
                con.execute("INSERT INTO log_carga (codigo, estado, n_obs, detalle) VALUES (?, 'ERROR', 0, ?)",
                            (codigo, detalle))
            print(f"  [ERROR] {alias} ({codigo}): {detalle}")
    con.close()
    print(f"\n{n_ok} de {len(CATALOGO)} series cargadas. Siguiente paso: python src/aplicar_sql.py --db \"{ruta}\"")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Descarga las series por API y construye db/macro.db")
    ap.add_argument("--desde", default=DESDE, metavar="AAAA-MM-DD", help=f"primera fecha (por defecto {DESDE})")
    ap.add_argument("--hasta", default=None, metavar="AAAA-MM-DD",
                    help="fecha de corte; el informe final usa 2026-10-19 (por defecto, hoy)")
    ap.add_argument("--db", type=Path, default=RUTA_DB, help="ruta de la base (por defecto db/macro.db)")
    ap.add_argument("--forzar", action="store_true", help="recargar aunque la base ya tenga datos")
    a = ap.parse_args()
    main(a.db, a.desde, a.hasta or date.today().isoformat(), a.forzar)
