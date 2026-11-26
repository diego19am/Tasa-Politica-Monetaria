"""Dashboard del monitor de la TPM.

Lee SOLO desde la base SQL del proyecto (vista v_panel y tablas proyeccion_tpm,
resultados_taylor y metricas_oos que escribe notebooks/hito3_tpm.ipynb) y guarda
figuras/dashboard_tpm.png. Se regenera sin pasos manuales:

    python src/dashboard.py            # usa db/macro.db
    python src/dashboard.py ruta/a/macro.db
"""
import os, sys, sqlite3
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")                      # sin ventana: sirve en servidores y en GitHub Actions
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, "db", "macro.db")
FIG = os.path.join(RAIZ, "figuras") + os.sep
os.makedirs(FIG, exist_ok=True)
plt.rcParams.update({"axes.grid": True, "grid.alpha": .3, "axes.spines.top": False, "axes.spines.right": False,
                     "savefig.dpi": 150})

con = sqlite3.connect(DB)
faltan = {"proyeccion_tpm", "resultados_taylor", "metricas_oos"} - set(
    pd.read_sql("SELECT name FROM sqlite_master WHERE type='table'", con)["name"])
if faltan:
    sys.exit(f"Faltan tablas {sorted(faltan)}: ejecuta antes notebooks/hito3_tpm.ipynb")
panel = pd.read_sql("SELECT * FROM v_panel", con, index_col="mes", parse_dates=["mes"]).asfreq("MS")

# DASHBOARD: se construye SOLO con consultas a macro.db (tablas del pipeline y de los modelos).
# Se regenera corriendo esta celda (o src/dashboard.py, que contiene el mismo código).
def dashboard(con, ruta=f"{FIG}dashboard_tpm.png"):
    pnl = pd.read_sql("SELECT mes, tpm, ipc_12m, eee_23m, tpm_real_exante FROM v_panel WHERE mes >= '2018-01-01'",
                      con, parse_dates=["mes"]).set_index("mes")
    pr = pd.read_sql("SELECT * FROM proyeccion_tpm", con, parse_dates=["mes"]).set_index("mes")
    tay = pd.read_sql("SELECT mes, tasa_taylor FROM resultados_taylor WHERE mes >= '2018-01-01'",
                      con, parse_dates=["mes"]).set_index("mes")
    mt = pd.read_sql("SELECT modelo, horizonte, mse FROM metricas_oos WHERE horizonte IN (1,3,6,12,24)", con)
    mt["rmse"] = np.sqrt(mt["mse"])

    fig = plt.figure(figsize=(15, 8.5))
    gs = fig.add_gridspec(2, 3, height_ratios=[1.15, 1], hspace=.38, wspace=.28)
    fig.suptitle("Monitor TPM Chile — coyuntura y proyección a 24 meses", x=.01, ha="left", fontsize=15, fontweight="bold")
    u = pnl["tpm"].dropna(); fu = u.index[-1]
    fig.text(.01, .935, f"Último dato TPM: {u.iloc[-1]:.2f}% ({fu:%b-%Y}) · Proyección central a 12 meses: "
             f"{pr['Central (combinación)'].iloc[11]:.2f}% · a 24 meses: {pr['Central (combinación)'].iloc[23]:.2f}%",
             fontsize=10, color="dimgray")

    ax = fig.add_subplot(gs[0, :2])   # 1) serie principal + proyección + benchmark + banda
    ax.plot(pnl.index, pnl["tpm"], "k-", lw=2.4, label="TPM")
    ax.scatter([fu], [u.iloc[-1]], s=70, color="crimson", zorder=6)
    ax.annotate(f"{u.iloc[-1]:.2f}%", (fu, u.iloc[-1]), xytext=(-10, 12), textcoords="offset points",
                color="crimson", fontweight="bold")
    ax.fill_between(pr.index, pr["Banda inf"], pr["Banda sup"], color="tab:green", alpha=.18, label="Banda 80% (errores OOS)")
    ax.plot(pr.index, pr["Central (combinación)"], "tab:green", lw=2.2, label="Proyección central")
    ax.plot(pr.index, pr["Caminata aleatoria"], color="gray", ls="--", lw=1.3, label="Benchmark ingenuo")
    ax.plot(pnl.index, pnl["ipc_12m"], "tab:blue", lw=1, alpha=.7, label="IPC 12m")
    ax.axhline(3, color="red", ls=":", lw=1)
    ax.set_title("TPM, inflación y proyección", loc="left", fontweight="bold"); ax.set_ylabel("%")
    ax.legend(fontsize=8, frameon=False, ncol=3, loc="upper right")

    ax = fig.add_subplot(gs[0, 2])    # 2) semáforo
    ax.axis("off"); ax.set_title("Semáforo de coyuntura", loc="left", fontweight="bold")
    s_ = lambda c: panel[c].dropna().iloc[-1]
    filas_s = [("Inflación 12m", s_("ipc_12m"), "%", 2 <= s_("ipc_12m") <= 4, 1.5 <= s_("ipc_12m") <= 4.5),
               ("Inflación sin volátiles", s_("ipc_sv_12m"), "%", 2 <= s_("ipc_sv_12m") <= 4, 1.5 <= s_("ipc_sv_12m") <= 4.5),
               ("Expectativas 23m", s_("eee_23m"), "%", 2.5 <= s_("eee_23m") <= 3.5, 2 <= s_("eee_23m") <= 4),
               ("TPM real ex ante", s_("tpm_real_exante"), "pp", .5 <= s_("tpm_real_exante") <= 2, 0 <= s_("tpm_real_exante") <= 3),
               ("Imacec 12m (mm3)", s_("imacec_12m_mm3"), "%", s_("imacec_12m_mm3") >= 2, s_("imacec_12m_mm3") >= 0),
               ("Desempleo", s_("desempleo"), "%", s_("desempleo") <= 7.4, s_("desempleo") <= 8.4),
               ("Pendiente BCP5−TPM", s_("pendiente_5y"), "pp", abs(s_("pendiente_5y")) <= .75, abs(s_("pendiente_5y")) <= 1.5)]
    for i, (n, v, un, verde, amarillo) in enumerate(filas_s):
        yy = .88 - i * .125
        col = "#2e7d32" if verde else ("#f9a825" if amarillo else "#c62828")
        ax.add_patch(plt.Circle((.05, yy), .035, color=col, transform=ax.transAxes))
        ax.text(.13, yy, n, va="center", fontsize=10, transform=ax.transAxes)
        ax.text(.97, yy, f"{v:.2f} {un}", va="center", ha="right", fontsize=10, fontweight="bold", transform=ax.transAxes)

    ax = fig.add_subplot(gs[1, 0])    # 3) indicador derivado: TPM vs tasa de Taylor y TPM real
    ax.plot(pnl.index, pnl["tpm"], "k-", lw=2, label="TPM")
    ax.plot(tay.index, tay["tasa_taylor"], "tab:orange", lw=1.4, label="Tasa de Taylor")
    ax.plot(pnl.index, pnl["tpm_real_exante"], "tab:purple", lw=1.2, label="TPM real ex ante")
    ax.axhline(0, color="gray", lw=.8)
    ax.xaxis.set_major_locator(mdates.YearLocator(2)); ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.set_title("Indicadores derivados", loc="left", fontweight="bold"); ax.legend(fontsize=8, frameon=False)

    ax = fig.add_subplot(gs[1, 1])    # 4) escenarios
    for c, col in [("Regla de Taylor", "tab:orange"), ("Alza: inflación persistente (+1 pp)", "crimson"),
                   ("Baja: actividad más débil (brecha −2 pp)", "tab:blue"), ("Neutral más alta (IPoM, 4,25%)", "tab:purple")]:
        ax.plot(pr.index, pr[c], color=col, lw=1.6, label=c)
    ax.axhline(u.iloc[-1], color="gray", ls="--", lw=1)
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 7])); ax.xaxis.set_major_formatter(mdates.DateFormatter("%m-%y"))
    ax.set_ylabel("%"); ax.set_title("Escenarios de riesgo (regla de Taylor)", loc="left", fontweight="bold")
    ax.legend(fontsize=7, frameon=False)

    ax = fig.add_subplot(gs[1, 2])    # 5) evaluación fuera de muestra
    piv = mt.pivot(index="horizonte", columns="modelo", values="rmse")
    cols = [c for c in ["Caminata aleatoria", "Promedio histórico", "ARIMA(1,1,1)", "Regla de Taylor", "Combinación ARIMA-Taylor"] if c in piv]
    piv[cols].plot.bar(ax=ax, color=["gray", "tab:brown", "tab:blue", "tab:orange", "tab:green"], width=.85, rot=0)
    ax.set_title("RMSE fuera de muestra (pp)", loc="left", fontweight="bold"); ax.set_xlabel("Horizonte (meses)")
    ax.legend(fontsize=7, frameon=False)
    fig.text(.01, .01, "Fuente: BCCh (BDE), INE, FRED vía pipeline API → SQLite → Python. Evaluación jul-2023 en adelante, "
             "origen móvil. Umbrales del semáforo: supuestos del equipo.", fontsize=8, color="gray")
    fig.savefig(ruta, bbox_inches="tight"); plt.show()
    return ruta

if __name__ == "__main__":
    print("Dashboard guardado en", dashboard(con))
