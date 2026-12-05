
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


RUTA_RESULTADOS = (
    Path(__file__).resolve().parent.parent
    / "resultados"
    / "parte_1"
)

RUTA_GRAFICAS = RUTA_RESULTADOS / "graficas"

RUTA_GRAFICAS.mkdir(
    parents=True,
    exist_ok=True
)

NOMBRES = {
    "gradiente": "Gradiente",
    "genetico": "GA",
    "pso": "PSO",
    "evolucion_diferencial": "DE"
}

ORDEN = ["Gradiente", "GA", "PSO", "DE"]

COLORES = [
    "#64748b",
    "#e69f00",
    "#0072b2",
    "#009e73"
]

ESCENARIOS = [
    "Rosenbrock 2D",
    "Rosenbrock 3D",
    "Rastrigin 2D",
    "Rastrigin 3D"
]


def preparar_datos(df):

    df = df.copy()

    df["algoritmo"] = df["algoritmo"].map(NOMBRES)

    df["escenario"] = (
        df["funcion"].str.capitalize()
        + " "
        + df["dimension"].astype(str)
        + "D"
    )

    return df


def guardar_grafica(fig, nombre):

    fig.tight_layout()

    fig.savefig(
        RUTA_GRAFICAS / nombre,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

    print(f"Grafica generada: {nombre}")


def grafica_barras(
    df,
    columna,
    titulo,
    etiqueta_y,
    nombre,
    logaritmica=False,
    porcentaje=False
):

    tabla = df.pivot(
        index="escenario",
        columns="algoritmo",
        values=columna
    )

    tabla = tabla.reindex(
        index=ESCENARIOS,
        columns=ORDEN
    )

    fig, ax = plt.subplots(figsize=(11, 6))

    tabla.plot(
        kind="bar",
        ax=ax,
        color=COLORES,
        width=0.8
    )

    ax.set_title(titulo)
    ax.set_xlabel("Configuracion experimental")
    ax.set_ylabel(etiqueta_y)

    ax.tick_params(axis="x", rotation=0)

    ax.legend(title="Algoritmo")

    if logaritmica:
        ax.set_yscale("log")

    if porcentaje:
        ax.set_ylim(0, 105)

    ax.grid(
        axis="y",
        linestyle="--",
        alpha=0.3
    )

    ax.set_axisbelow(True)

    guardar_grafica(fig, nombre)


def grafica_boxplots(df):

    for escenario in ESCENARIOS:

        datos = df[
            df["escenario"] == escenario
        ]

        grupos = []

        for algoritmo in ORDEN:

            errores = datos.loc[
                datos["algoritmo"] == algoritmo,
                "error"
            ].to_numpy()

            # Evitar logaritmo de cero
            errores = np.maximum(errores, 1e-16)

            grupos.append(errores)

        fig, ax = plt.subplots(figsize=(9, 6))

        cajas = ax.boxplot(
            grupos,
            patch_artist=True,
            showmeans=True
        )

        ax.set_xticks(
            range(1, len(ORDEN) + 1),
            ORDEN
        )

        for caja, color in zip(
            cajas["boxes"],
            COLORES
        ):
            caja.set_facecolor(color)
            caja.set_alpha(0.7)

        ax.set_yscale("log")

        ax.axhline(
            y=1e-3,
            color="red",
            linestyle="--",
            label="Umbral de exito"
        )

        ax.set_title(
            f"Distribucion del error - {escenario}"
        )

        ax.set_xlabel("Algoritmo")
        ax.set_ylabel("Error respecto al optimo")

        ax.legend()

        ax.grid(
            axis="y",
            linestyle="--",
            alpha=0.3
        )

        nombre = (
            "boxplot_"
            + escenario.lower().replace(" ", "_")
            + ".png"
        )

        guardar_grafica(fig, nombre)


def main():

    resumen = pd.read_csv(
        RUTA_RESULTADOS / "resumen_estadistico.csv"
    )

    individuales = pd.read_csv(
        RUTA_RESULTADOS / "resultados_individuales.csv"
    )

    resumen = preparar_datos(resumen)
    individuales = preparar_datos(individuales)

    grafica_barras(
        resumen,
        "media",
        "Comparacion del error promedio",
        "Error promedio (escala logaritmica)",
        "error_promedio.png",
        logaritmica=True
    )

    grafica_barras(
        resumen,
        "tasa_exito",
        "Tasa de exito por algoritmo",
        "Tasa de exito (%)",
        "tasa_exito.png",
        porcentaje=True
    )

    grafica_barras(
        resumen,
        "media_costo_equivalente",
        "Costo computacional equivalente",
        "Evaluaciones equivalentes",
        "costo_computacional.png"
    )

    grafica_barras(
        resumen,
        "tiempo_medio_segundos",
        "Tiempo promedio de ejecucion",
        "Tiempo (segundos)",
        "tiempo_ejecucion.png"
    )

    grafica_boxplots(individuales)

    print("\nTodas las graficas fueron generadas.")
    print(RUTA_GRAFICAS)


if __name__ == "__main__":
    main()
