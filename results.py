import csv
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
from matplotlib.patches import Patch


# ============================================================
# 1. CONFIGURACIÓN
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
CSV_FILE = BASE_DIR / "experiment_results.csv"
OUTPUT = BASE_DIR / "results"

OUTPUT.mkdir(exist_ok=True)

algorithms = ["BFS", "Greedy", "A*"]

colors = {
    "BFS": "#64748B",
    "Greedy": "#F59E0B",
    "A*": "#2563EB"
}

BACKGROUND = "#F1F5F9"
TEXT_COLOR = "#1E293B"
SECONDARY_TEXT = "#64748B"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.size": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.labelcolor": TEXT_COLOR,
    "axes.titlecolor": TEXT_COLOR,
    "xtick.color": SECONDARY_TEXT,
    "ytick.color": SECONDARY_TEXT,
    "figure.facecolor": BACKGROUND,
    "axes.facecolor": "white"
})


# ============================================================
# 2. CARGAR RESULTADOS
# ============================================================

def load_results():

    if not CSV_FILE.exists():
        return []

    with open(
        CSV_FILE,
        "r",
        encoding="utf-8",
        newline=""
    ) as file:

        return list(csv.DictReader(file))


# ============================================================
# 3. OBTENER ESCENARIOS
# ============================================================

def get_scenarios(results):

    return sorted({
        int(row["scenario"])
        for row in results
    })


def get_scenario_labels(results, scenarios):

    labels = []

    for scenario in scenarios:

        row = next(
            row for row in results
            if int(row["scenario"]) == scenario
        )

        obstacle_count = row["obstacle_count"]

        labels.append(
            f"E{scenario}\n{obstacle_count} obs."
        )

    return labels


# ============================================================
# 4. GRÁFICAS COMPARATIVAS
# ============================================================

def create_chart(
    ax,
    results,
    metric,
    title,
    ylabel,
    decimals=0,
    show_errors=False
):

    scenarios = get_scenarios(results)

    scenario_labels = get_scenario_labels(
        results,
        scenarios
    )

    x = np.arange(len(scenarios))
    width = 0.24

    for i, algorithm in enumerate(algorithms):

        values = []
        errors = []

        for scenario in scenarios:

            row = next(
                (
                    row for row in results
                    if int(row["scenario"]) == scenario
                    and row["algorithm"] == algorithm
                ),
                None
            )

            if row is None or row[metric] == "":

                values.append(np.nan)
                errors.append(0)

            else:

                values.append(float(row[metric]))
                errors.append(float(row["std_time"]))

        bars = ax.bar(
            x + (i - 1) * width,
            values,
            width,
            color=colors[algorithm],
            yerr=errors if show_errors else None,
            capsize=3 if show_errors else 0,
            zorder=3
        )

        # Etiquetas de las barras
        labels = [
            f"{value:.{decimals}f}"
            if not np.isnan(value)
            else ""
            for value in values
        ]

        if len(scenarios) <= 8:

            ax.bar_label(
                bars,
                labels=labels,
                padding=3,
                fontsize=8
            )

        # Identificar escenarios sin ruta válida
        if metric == "movements":

            for j, value in enumerate(values):

                if np.isnan(value):

                    ax.text(
                        x[j] + (i - 1) * width,
                        0,
                        "N/D",
                        ha="center",
                        va="bottom",
                        fontsize=7,
                        color=colors[algorithm]
                    )

    ax.set_title(
        title,
        fontsize=13,
        fontweight="bold",
        loc="left",
        pad=15
    )

    ax.set_ylabel(ylabel)

    ax.set_xticks(x)

    ax.set_xticklabels(
        scenario_labels,
        fontsize=8,
        rotation=45 if len(scenarios) > 8 else 0,
        ha="right" if len(scenarios) > 8 else "center"
    )

    ax.grid(
        axis="y",
        alpha=0.2,
        zorder=0
    )

    ax.set_axisbelow(True)
    ax.set_ylim(bottom=0)
    ax.margins(y=0.30)


# ============================================================
# 5. TASA DE ÉXITO
# ============================================================

def create_success_chart(ax, results):

    success_rates = []

    for algorithm in algorithms:

        algorithm_results = [
            row for row in results
            if row["algorithm"] == algorithm
        ]

        successful = sum(
            row["success"].strip().lower() == "true"
            for row in algorithm_results
        )

        total = len(algorithm_results)

        success_rate = (
            successful / total * 100
            if total > 0
            else 0
        )

        success_rates.append(success_rate)

    bars = ax.bar(
        algorithms,
        success_rates,
        color=[
            colors[algorithm]
            for algorithm in algorithms
        ],
        width=0.5,
        zorder=3
    )

    ax.bar_label(
        bars,
        labels=[
            f"{rate:.1f}%"
            for rate in success_rates
        ],
        padding=5,
        fontsize=11,
        fontweight="bold"
    )

    ax.set_title(
        "Tasa de éxito",
        fontsize=13,
        fontweight="bold",
        loc="left",
        pad=15
    )

    ax.set_ylabel("Escenarios exitosos (%)")

    ax.set_ylim(0, 115)

    ax.set_yticks([
        0, 25, 50, 75, 100
    ])

    ax.grid(
        axis="y",
        alpha=0.2,
        zorder=0
    )

    ax.set_axisbelow(True)


# ============================================================
# 6. GENERAR DASHBOARD
# ============================================================

def generate_charts():

    results = load_results()

    if not results:

        print("Todavía no hay experimentos guardados.")

        return False

    scenarios = get_scenarios(results)

    total_scenarios = len(scenarios)

    total_executions = sum(
        int(row["repetitions"])
        for row in results
    )

    # Crear una sola ventana con cuatro gráficas
    fig, axes = plt.subplots(
        2,
        2,
        figsize=(12, 7)
    )

    fig.canvas.manager.set_window_title(
        "Warehouse Robot AI - Resultados"
    )

    # --------------------------------------------------------
    # Encabezado
    # --------------------------------------------------------

    fig.suptitle(
        "Comparación de algoritmos de búsqueda",
        fontsize=21,
        fontweight="bold",
        color=TEXT_COLOR,
        y=0.97
    )

    fig.text(
        0.5,
        0.915,
        f"Escenarios evaluados: {total_scenarios}   |   "
        f"Ejecuciones realizadas: {total_executions:,}",
        ha="center",
        fontsize=11,
        color=SECONDARY_TEXT
    )

    # --------------------------------------------------------
    # Gráfica 1: Movimientos
    # --------------------------------------------------------

    create_chart(
        ax=axes[0, 0],
        results=results,
        metric="movements",
        title="01. Movimientos necesarios",
        ylabel="Número de movimientos"
    )

    # --------------------------------------------------------
    # Gráfica 2: Nodos explorados
    # --------------------------------------------------------

    create_chart(
        ax=axes[0, 1],
        results=results,
        metric="explored",
        title="02. Nodos explorados",
        ylabel="Número de nodos"
    )

    # --------------------------------------------------------
    # Gráfica 3: Tiempo computacional
    # --------------------------------------------------------

    create_chart(
        ax=axes[1, 0],
        results=results,
        metric="mean_time",
        title="03. Tiempo computacional",
        ylabel="Tiempo promedio (ms)",
        decimals=3,
        show_errors=True
    )

    # --------------------------------------------------------
    # Gráfica 4: Tasa de éxito
    # --------------------------------------------------------

    create_success_chart(
        axes[1, 1],
        results
    )

    # --------------------------------------------------------
    # Leyenda general
    # --------------------------------------------------------

    legend_elements = [
        Patch(
            facecolor=colors[algorithm],
            label=algorithm
        )
        for algorithm in algorithms
    ]

    fig.legend(
        handles=legend_elements,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.045),
        ncol=3,
        frameon=False,
        fontsize=11
    )

    # --------------------------------------------------------
    # Nota metodológica
    # --------------------------------------------------------

    fig.text(
        0.5,
        0.015,
        "E = Escenario | obs. = Obstáculos adicionales | "
        "N/D = Sin ruta válida | "
        "Barras de error: ±1 desviación estándar",
        ha="center",
        fontsize=8,
        color=SECONDARY_TEXT
    )

    # Ajustar distribución
    fig.subplots_adjust(
        left=0.08,
        right=0.96,
        top=0.85,
        bottom=0.15,
        hspace=0.55,
        wspace=0.30
    )

    # Guardar dashboard
    fig.savefig(
        OUTPUT / "dashboard.png",
        dpi=300,
        bbox_inches="tight",
        facecolor=BACKGROUND
    )

    print("\nDashboard generado correctamente.")
    print(f"Escenarios evaluados: {total_scenarios}")
    print(f"Ejecuciones realizadas: {total_executions:,}")
    print(f"Archivo guardado en: {OUTPUT / 'dashboard.png'}")

    plt.show()
    plt.close(fig)

    return True


# ============================================================
# 7. EJECUCIÓN INDEPENDIENTE
# ============================================================

if __name__ == "__main__":

    generate_charts()