
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from matplotlib.animation import (
    FuncAnimation,
    PillowWriter
)

from matplotlib.patches import Polygon

from parte_2.ciudades import (
    CIUDADES,
    INDICE_INICIAL
)

from parte_2.configuracion import (
    VALOR_HORA_BASE,
    PRESUPUESTO_MAXIMO
)

from parte_2.costos import (
    cargar_datos,
    construir_matriz_costos,
    evaluar_ruta,
    validar_ruta
)

from parte_2.experimentos import ejecutar_algoritmo


RAIZ = Path(__file__).resolve().parent.parent

SALIDA = RAIZ / "animaciones" / "parte_2"

ARCHIVO_MAPA = (
    RAIZ / "datos" / "parte_2" / "paises.geojson"
)

SEMILLA = 42

MAX_FOTOGRAMAS = 120

FPS = 4


def cargar_mapa():

    if not ARCHIVO_MAPA.exists():

        raise FileNotFoundError(
            f"No se encontro el mapa: {ARCHIVO_MAPA}"
        )

    with open(
        ARCHIVO_MAPA,
        encoding="utf-8"
    ) as archivo:

        datos = json.load(archivo)

    paises = {}

    for elemento in datos["features"]:

        propiedades = elemento["properties"]

        nombre = propiedades.get("ADMIN")

        if nombre in (
            "Spain",
            "Portugal",
            "France"
        ):

            paises[nombre] = elemento["geometry"]

    if "Spain" not in paises:

        raise ValueError(
            "No se encontro España en el mapa"
        )

    return paises


def dibujar_mapa(ax, paises):

    ax.set_facecolor("#e8f3fa")

    for nombre, geometria in paises.items():

        if geometria["type"] == "Polygon":

            poligonos = [
                geometria["coordinates"]
            ]

        elif geometria["type"] == "MultiPolygon":

            poligonos = geometria["coordinates"]

        else:

            continue

        color = (
            "#f4efdf"
            if nombre == "Spain"
            else "#dddddd"
        )

        for poligono in poligonos:

            contorno = np.asarray(
                poligono[0]
            )

            parche = Polygon(
                contorno,
                closed=True,
                facecolor=color,
                edgecolor="#777777",
                linewidth=0.8,
                zorder=1
            )

            ax.add_patch(parche)

    ax.text(
        -8.0, 39.7,
        "PORTUGAL",
        fontsize=8,
        color="#777777",
        rotation=90,
        ha="center"
    )

    ax.text(
        1.3, 43.6,
        "FRANCIA",
        fontsize=8,
        color="#777777",
        ha="center"
    )

    ax.text(
        -3.5, 43.9,
        "Mar Cantábrico",
        fontsize=8,
        color="#63839b",
        ha="center",
        style="italic"
    )

    ax.text(
        2.5, 38.0,
        "Mar Mediterráneo",
        fontsize=8,
        color="#63839b",
        ha="center",
        style="italic"
    )


def validar_historial(resultado, matriz):

    rutas = resultado["historial_rutas"]

    costos = np.asarray(
        resultado["historial_costos"]
    )

    evaluaciones = np.asarray(
        resultado["historial_evaluaciones"]
    )

    assert (
        len(rutas)
        == len(costos)
        == len(evaluaciones)
    )

    assert evaluaciones[-1] == PRESUPUESTO_MAXIMO

    assert np.all(
        np.diff(costos) <= 1e-9
    )

    assert np.array_equal(
        rutas[-1],
        resultado["mejor_ruta"]
    )

    for ruta, costo in zip(rutas, costos):

        assert validar_ruta(ruta)

        assert np.isclose(
            evaluar_ruta(ruta, matriz),
            costo
        )

    return rutas, costos, evaluaciones


def seleccionar_fotogramas(costos):

    cambios = np.r_[
        0,
        np.flatnonzero(
            np.diff(costos) < 0
        ) + 1,
        len(costos) - 1
    ]

    indices = np.unique(cambios)

    if len(indices) > MAX_FOTOGRAMAS:

        indices = indices[
            np.linspace(
                0,
                len(indices) - 1,
                MAX_FOTOGRAMAS,
                dtype=int
            )
        ]

    return indices


def generar_animacion(
    algoritmo,
    resultado,
    matriz,
    x,
    y,
    paises
):

    rutas, costos, evaluaciones = (
        validar_historial(
            resultado,
            matriz
        )
    )

    indices = seleccionar_fotogramas(
        costos
    )

    nombre = (
        "Algoritmo genético"
        if algoritmo == "genetico"
        else "Colonia de hormigas (ACO)"
    )

    color_ruta = (
        "#1565c0"
        if algoritmo == "genetico"
        else "#16834a"
    )

    fig, ax = plt.subplots(
        figsize=(10, 7),
        dpi=100
    )

    dibujar_mapa(
        ax,
        paises
    )

    ax.scatter(
        x,
        y,
        s=18,
        color="#333333",
        edgecolors="white",
        linewidths=0.4,
        zorder=4,
        label="Capitales provinciales"
    )

    ax.scatter(
        x[INDICE_INICIAL],
        y[INDICE_INICIAL],
        marker="*",
        s=180,
        color="#d62828",
        edgecolors="white",
        linewidths=0.7,
        zorder=5,
        label="Madrid"
    )

    ax.annotate(
        "Madrid",
        (
            x[INDICE_INICIAL],
            y[INDICE_INICIAL]
        ),
        xytext=(8, 8),
        textcoords="offset points",
        fontsize=9,
        fontweight="bold",
        zorder=6
    )

    linea, = ax.plot(
        [],
        [],
        color=color_ruta,
        linewidth=1.6,
        alpha=0.85,
        zorder=3,
        label="Mejor recorrido"
    )

    ax.set_xlim(-10, 4.5)

    ax.set_ylim(35.5, 44.5)

    ax.set_aspect(
        1 / np.cos(
            np.deg2rad(y.mean())
        )
    )

    ax.set_xlabel("Longitud")

    ax.set_ylabel("Latitud")

    ax.grid(
        alpha=0.15,
        linestyle="--"
    )

    ax.legend(
        loc="lower left",
        fontsize=8
    )

    informacion = ax.text(
        0.98,
        0.03,
        "",
        transform=ax.transAxes,
        ha="right",
        va="bottom",
        fontsize=9,
        bbox={
            "facecolor": "white",
            "edgecolor": "#cccccc",
            "alpha": 0.95,
            "boxstyle": "round,pad=0.5"
        },
        zorder=10
    )

    fig.suptitle(
        f"Optimización del problema del viajero\n{nombre}",
        fontsize=14,
        fontweight="bold"
    )

    fig.text(
        0.5,
        0.035,
        "Fuente cartográfica: Natural Earth, escala 1:50 millones.",
        ha="center",
        fontsize=8
    )

    fig.text(
        0.5,
        0.015,
        "Las líneas representan el orden de visita, no el trazado exacto de las carreteras.",
        ha="center",
        fontsize=8
    )

    def actualizar(i):

        ruta = rutas[i]

        cerrada = np.r_[
            ruta,
            ruta[0]
        ]

        linea.set_data(
            x[cerrada],
            y[cerrada]
        )

        reduccion = (
            (costos[0] - costos[i])
            / costos[0]
            * 100
            if costos[0] > 0
            else 0.0
        )

        informacion.set_text(
            f"Semilla: {SEMILLA}\n"
            f"Capitales: {len(CIUDADES)}\n"
            f"Evaluaciones: {evaluaciones[i]:,}\n"
            f"Mejor costo: {costos[i]:.2f} EUR\n"
            f"Reducción: {reduccion:.2f}%"
        )

        return linea, informacion

    fig.tight_layout(
        rect=(0, 0.06, 1, 0.90)
    )

    animacion = FuncAnimation(
        fig,
        actualizar,
        frames=indices,
        repeat=True,
        blit=False
    )

    archivo = (
        SALIDA
        / f"evolucion_{algoritmo}.gif"
    )

    animacion.save(
        archivo,
        writer=PillowWriter(fps=FPS)
    )

    plt.close(fig)

    print(
        f"{archivo.name}: "
        f"{len(indices)} cuadros, "
        f"costo final {costos[-1]:.2f} EUR",
        flush=True
    )


def main():

    SALIDA.mkdir(
        parents=True,
        exist_ok=True
    )

    paises = cargar_mapa()

    print("Mapa geográfico cargado correctamente.")

    coordenadas = pd.read_csv(
        RAIZ / "datos" / "parte_2" / "coordenadas.csv"
    ).set_index("ciudad").loc[CIUDADES]

    x = coordenadas["longitud"].to_numpy()

    y = coordenadas["latitud"].to_numpy()

    distancias, tiempos, peajes = cargar_datos()

    matriz = construir_matriz_costos(
        distancias,
        tiempos,
        peajes,
        valor_hora=VALOR_HORA_BASE
    )

    for algoritmo in ("genetico", "aco"):

        print(
            f"Ejecutando {algoritmo}...",
            flush=True
        )

        resultado = ejecutar_algoritmo(
            algoritmo,
            matriz,
            SEMILLA
        )

        generar_animacion(
            algoritmo,
            resultado,
            matriz,
            x,
            y,
            paises
        )

    print("\nAnimaciones generadas correctamente.")

    print("Archivos guardados en:", SALIDA)


if __name__ == "__main__":

    main()
