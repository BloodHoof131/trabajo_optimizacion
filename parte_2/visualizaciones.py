
import json
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import folium


# Rutas del proyecto.

RAIZ = Path(__file__).resolve().parent.parent

RESULTADOS = RAIZ / "resultados" / "parte_2"

BASE = RESULTADOS / "con_peajes"

SENSIBILIDAD = RESULTADOS / "sensibilidad"

DATOS = RAIZ / "datos" / "parte_2"

GRAFICAS = RESULTADOS / "graficas"

MAPAS = RESULTADOS / "mapas"

ALGORITMOS = ["genetico", "aco"]

NOMBRES = {
    "genetico": "Algoritmo genetico",
    "aco": "Colonia de hormigas"
}

COLORES = {
    "genetico": "#2563eb",
    "aco": "#16a34a"
}


# Configuracion visual.

plt.rcParams.update({
    "figure.figsize": (10, 6),
    "font.size": 11,
    "axes.titlesize": 15,
    "axes.labelsize": 12,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "figure.dpi": 120
})


def guardar_figura(fig, nombre):

    ruta = GRAFICAS / nombre

    fig.tight_layout()

    fig.savefig(
        ruta,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

    print(f"Generada: {nombre}")


# 1. Convergencia.


def graficar_convergencia():

    evaluaciones = np.linspace(
        100,
        50000,
        500,
        dtype=int
    )

    fig, ax = plt.subplots()

    for algoritmo in ALGORITMOS:

        curvas = []

        for semilla in range(30):

            ruta = (
                BASE
                / "ejecuciones"
                / f"{algoritmo}_{semilla}.json"
            )

            with open(
                ruta,
                encoding="utf-8"
            ) as archivo:

                resultado = json.load(archivo)

            x = np.asarray(
                resultado["historial_evaluaciones"],
                dtype=float
            )

            y = np.asarray(
                resultado["historial_costos"],
                dtype=float
            )

            if len(x) != len(y):
                raise ValueError(
                    "Historial inconsistente"
                )

            # Mantener el ultimo mejor costo conocido.

            indices = np.searchsorted(
                x,
                evaluaciones,
                side="right"
            ) - 1

            curva = np.full(
                len(evaluaciones),
                np.nan
            )

            validos = indices >= 0

            curva[validos] = y[indices[validos]]

            curvas.append(curva)

        curvas = np.asarray(curvas)

        media = np.nanmean(curvas, axis=0)

        desviacion = np.nanstd(
            curvas,
            axis=0,
            ddof=1
        )

        ax.plot(
            evaluaciones,
            media,
            color=COLORES[algoritmo],
            label=NOMBRES[algoritmo],
            linewidth=2
        )

        ax.fill_between(
            evaluaciones,
            media - desviacion,
            media + desviacion,
            color=COLORES[algoritmo],
            alpha=0.15
        )

    ax.set_title(
        "Convergencia de los algoritmos"
    )

    ax.set_xlabel(
        "Evaluaciones de la funcion objetivo"
    )

    ax.set_ylabel("Costo total (EUR)")

    ax.legend()

    guardar_figura(
        fig,
        "01_convergencia.png"
    )


# 2. Distribucion de costos.


def graficar_boxplot(df):

    fig, ax = plt.subplots()

    datos = [
        df.loc[
            df["algoritmo"] == algoritmo,
            "mejor_costo"
        ].to_numpy()

        for algoritmo in ALGORITMOS
    ]

    cajas = ax.boxplot(
        datos,
        patch_artist=True,
        showmeans=True
    )

    for caja, algoritmo in zip(
        cajas["boxes"],
        ALGORITMOS
    ):

        caja.set_facecolor(
            COLORES[algoritmo]
        )

        caja.set_alpha(0.5)

    ax.set_xticks([1, 2])

    ax.set_xticklabels([
        NOMBRES[a]
        for a in ALGORITMOS
    ])

    ax.set_title(
        "Distribucion de costos: 30 ejecuciones"
    )

    ax.set_ylabel("Costo total (EUR)")

    guardar_figura(
        fig,
        "02_boxplot_costos.png"
    )


# 3. Tiempo computacional.


def graficar_tiempos(df):

    fig, ax = plt.subplots()

    resumen = (
        df.groupby("algoritmo")[
            "tiempo_ejecucion_segundos"
        ]
        .agg(["mean", "std"])
        .reindex(ALGORITMOS)
    )

    barras = ax.bar(
        [NOMBRES[a] for a in ALGORITMOS],
        resumen["mean"],
        yerr=resumen["std"],
        capsize=6,
        color=[
            COLORES[a]
            for a in ALGORITMOS
        ],
        alpha=0.8
    )

    ax.bar_label(
        barras,
        fmt="%.2f s",
        padding=4
    )

    ax.set_title(
        "Tiempo computacional promedio"
    )

    ax.set_ylabel("Tiempo (segundos)")

    guardar_figura(
        fig,
        "03_tiempo_computacional.png"
    )


# Obtener la mejor ejecucion de cada algoritmo.


def obtener_mejores(df):

    indices = df.groupby(
        "algoritmo"
    )["mejor_costo"].idxmin()

    return (
        df.loc[indices]
        .set_index("algoritmo")
        .loc[ALGORITMOS]
    )


# 4. Composicion economica.


def graficar_composicion(mejores):

    fig, ax = plt.subplots()

    componentes = [
        (
            "costo_tiempo_eur",
            "Tiempo del vendedor",
            "#2563eb"
        ),
        (
            "costo_combustible_eur",
            "Combustible",
            "#16a34a"
        ),
        (
            "costo_peajes_eur",
            "Peajes estimados",
            "#f59e0b"
        )
    ]

    acumulado = np.zeros(2)

    etiquetas = [
        NOMBRES[a]
        for a in ALGORITMOS
    ]

    for columna, nombre, color in componentes:

        valores = mejores[
            columna
        ].to_numpy()

        ax.bar(
            etiquetas,
            valores,
            bottom=acumulado,
            label=nombre,
            color=color
        )

        acumulado += valores

    for i, total in enumerate(acumulado):

        ax.text(
            i,
            total + 20,
            f"{total:.2f} EUR",
            ha="center"
        )

    ax.set_ylim(
        0,
        acumulado.max() * 1.15
    )

    ax.set_title(
        "Composicion de las mejores soluciones"
    )

    ax.set_ylabel("Costo (EUR)")

    ax.legend()

    guardar_figura(
        fig,
        "04_composicion_costos.png"
    )


# 5-8. Analisis de sensibilidad.


def graficar_sensibilidad(
    df,
    columna,
    titulo,
    etiqueta_y,
    nombre,
    mostrar_desviacion=False
):

    fig, ax = plt.subplots()

    for algoritmo in ALGORITMOS:

        datos = df[
            df["algoritmo"] == algoritmo
        ].sort_values(
            "valor_hora_eur"
        )

        x = datos[
            "valor_hora_eur"
        ].to_numpy(dtype=float)

        y = datos[
            columna
        ].to_numpy(dtype=float)

        ax.plot(
            x,
            y,
            marker="o",
            linewidth=2,
            color=COLORES[algoritmo],
            label=NOMBRES[algoritmo]
        )

        if mostrar_desviacion:

            desviacion = datos[
                "desviacion_estandar"
            ].to_numpy(dtype=float)

            ax.fill_between(
                x,
                y - desviacion,
                y + desviacion,
                color=COLORES[algoritmo],
                alpha=0.15
            )

    ax.set_title(titulo)

    ax.set_xlabel(
        "Valor de la hora del vendedor (EUR/h)"
    )

    ax.set_ylabel(etiqueta_y)

    ax.legend()

    guardar_figura(fig, nombre)


# 9-10. Mapas interactivos.


def generar_mapa(
    algoritmo,
    resultado,
    coordenadas
):

    ruta = json.loads(
        resultado["mejor_ruta"]
    )

    ciudades = coordenadas[
        "ciudad"
    ].tolist()

    if (
        len(ruta) != 47
        or set(ruta) != set(range(47))
        or ciudades[ruta[0]] != "Madrid"
    ):
        raise ValueError("Ruta invalida")

    # Cerrar el recorrido.

    ruta = ruta + [ruta[0]]

    puntos = []

    for indice in ruta:

        ciudad = coordenadas.iloc[indice]

        puntos.append([
            float(ciudad["latitud"]),
            float(ciudad["longitud"])
        ])

    mapa = folium.Map(
        location=[40.0, -3.5],
        zoom_start=6,
        tiles="OpenStreetMap"
    )

    folium.PolyLine(
        puntos,
        color=COLORES[algoritmo],
        weight=3,
        opacity=0.8,
        tooltip="Secuencia de visita"
    ).add_to(mapa)

    for orden, indice in enumerate(ruta[:-1]):

        ciudad = coordenadas.iloc[indice]

        nombre = ciudad["ciudad"]

        if orden == 0:

            color = "red"
            texto = "Inicio y regreso: Madrid"

        else:

            color = (
                "blue"
                if algoritmo == "genetico"
                else "green"
            )

            texto = f"{orden + 1}. {nombre}"

        folium.Marker(
            location=puntos[orden],
            tooltip=texto,
            popup=texto,
            icon=folium.Icon(
                color=color
            )
        ).add_to(mapa)

    titulo = f"""
    <div style="
        position: fixed;
        top: 10px;
        left: 50px;
        z-index: 9999;
        background: white;
        padding: 15px;
        border: 1px solid #888;
        border-radius: 6px;
        color: black;
        font-size: 13px;
    ">
        <b>{NOMBRES[algoritmo]}</b><br>
        Costo: {resultado['mejor_costo']:.2f} EUR<br>
        Distancia:
        {resultado['distancia_total_km']:.2f} km<br>
        Tiempo:
        {resultado['tiempo_total_horas']:.2f} h<br>
        Peajes estimados:
        {resultado['costo_peajes_eur']:.2f} EUR<br>
        Capitales: 47<br>
        Inicio y final: Madrid<br>
        <small>
        Lineas esquematicas entre capitales.
        No representan carreteras exactas.
        </small>
    </div>
    """

    mapa.get_root().html.add_child(
        folium.Element(titulo)
    )

    mapa.fit_bounds(puntos)

    archivo = MAPAS / f"ruta_{algoritmo}.html"

    mapa.save(str(archivo))

    print(f"Generado: {archivo.name}")


# 11. Comparacion geografica estatica.


def graficar_rutas(mejores, coordenadas):

    fig, ejes = plt.subplots(
        1,
        2,
        figsize=(15, 7),
        sharex=True,
        sharey=True
    )

    for ax, algoritmo in zip(
        ejes,
        ALGORITMOS
    ):

        resultado = mejores.loc[algoritmo]

        ruta = json.loads(
            resultado["mejor_ruta"]
        )

        ruta = ruta + [ruta[0]]

        puntos = coordenadas.iloc[ruta]

        ax.plot(
            puntos["longitud"],
            puntos["latitud"],
            color=COLORES[algoritmo],
            linewidth=1.5,
            alpha=0.8
        )

        ax.scatter(
            puntos["longitud"],
            puntos["latitud"],
            color=COLORES[algoritmo],
            s=18
        )

        madrid = coordenadas[
            coordenadas["ciudad"] == "Madrid"
        ].iloc[0]

        ax.scatter(
            madrid["longitud"],
            madrid["latitud"],
            color="red",
            marker="*",
            s=160,
            zorder=5,
            label="Madrid"
        )

        ax.set_title(
            f"{NOMBRES[algoritmo]}\n"
            f"{resultado['mejor_costo']:.2f} EUR"
        )

        ax.set_xlabel("Longitud")

        ax.set_aspect(
            1 / np.cos(np.deg2rad(40))
        )

        ax.legend()

    ejes[0].set_ylabel("Latitud")

    fig.suptitle(
        "Comparacion de las mejores secuencias de visita"
    )

    fig.text(
        0.5,
        0.01,
        "Representacion esquematica: "
        "las lineas no corresponden a carreteras.",
        ha="center",
        fontsize=10
    )

    guardar_figura(
        fig,
        "09_comparacion_rutas.png"
    )


# Programa principal.


def main():

    GRAFICAS.mkdir(
        parents=True,
        exist_ok=True
    )

    MAPAS.mkdir(
        parents=True,
        exist_ok=True
    )

    df = pd.read_csv(
        BASE / "resultados_individuales.csv"
    )

    sensibilidad = pd.read_csv(
        SENSIBILIDAD / "resumen_sensibilidad.csv"
    )

    coordenadas = pd.read_csv(
        DATOS / "coordenadas.csv"
    )

    from parte_2.ciudades import CIUDADES

    coordenadas = (
        coordenadas
        .set_index("ciudad")
        .loc[CIUDADES]
        .reset_index()
    )

    mejores = obtener_mejores(df)

    print("=" * 60)
    print("VISUALIZACIONES DE LA PARTE 2")
    print("=" * 60)

    graficar_convergencia()

    graficar_boxplot(df)

    graficar_tiempos(df)

    graficar_composicion(mejores)

    graficar_sensibilidad(
        sensibilidad,
        "costo_promedio",
        "Sensibilidad del costo total",
        "Costo promedio (EUR)",
        "05_sensibilidad_costos.png",
        mostrar_desviacion=True
    )

    graficar_sensibilidad(
        sensibilidad,
        "distancia_promedio_km",
        "Sensibilidad de la distancia",
        "Distancia promedio (km)",
        "06_sensibilidad_distancia.png"
    )

    graficar_sensibilidad(
        sensibilidad,
        "tiempo_promedio_horas",
        "Sensibilidad del tiempo de conduccion",
        "Tiempo promedio (horas)",
        "07_sensibilidad_tiempo.png"
    )

    graficar_sensibilidad(
        sensibilidad,
        "costo_peajes_promedio",
        "Sensibilidad del gasto en peajes",
        "Peajes estimados (EUR)",
        "08_sensibilidad_peajes.png"
    )

    for algoritmo in ALGORITMOS:

        generar_mapa(
            algoritmo,
            mejores.loc[algoritmo],
            coordenadas
        )

    graficar_rutas(
        mejores,
        coordenadas
    )

    print("\n" + "=" * 60)
    print("VISUALIZACIONES COMPLETADAS")
    print("=" * 60)

    print(f"Graficas: {GRAFICAS}")

    print(f"Mapas: {MAPAS}")

    print("\nMEJORES SOLUCIONES")

    print(
        mejores[
            [
                "semilla",
                "mejor_costo",
                "distancia_total_km",
                "tiempo_total_horas",
                "costo_peajes_eur"
            ]
        ].to_string()
    )


if __name__ == "__main__":

    main()
