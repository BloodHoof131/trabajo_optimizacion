
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt

from matplotlib.animation import FuncAnimation, PillowWriter

from parte_1.funciones import (
    rosenbrock,
    rastrigin,
    DOMINIOS
)

from parte_1.experimentos import ejecutar_algoritmo


RUTA_ANIMACIONES = (
    Path(__file__).resolve().parent.parent
    / "animaciones"
    / "parte_1"
)

RUTA_ANIMACIONES.mkdir(
    parents=True,
    exist_ok=True
)

FUNCIONES = {
    "rosenbrock": rosenbrock,
    "rastrigin": rastrigin
}

OPTIMOS = {
    "rosenbrock": [1, 1],
    "rastrigin": [0, 0]
}

SEMILLA = 42
FPS = 15
MAX_FOTOGRAMAS = 150


def preparar_superficie(nombre_funcion):

    funcion = FUNCIONES[nombre_funcion]

    inferior, superior = DOMINIOS[nombre_funcion]

    x = np.linspace(inferior, superior, 250)
    y = np.linspace(inferior, superior, 250)

    X, Y = np.meshgrid(x, y)

    Z = np.array([
        funcion([a, b])
        for a, b in zip(X.ravel(), Y.ravel())
    ]).reshape(X.shape)

    return X, Y, Z


def preparar_figura(nombre_funcion):

    X, Y, Z = preparar_superficie(
        nombre_funcion
    )

    fig, ax = plt.subplots(figsize=(8, 7))

    # Transformacion logaritmica para visualizar
    # mejor las diferencias entre valores
    contorno = ax.contourf(
        X,
        Y,
        np.log10(1 + Z),
        levels=50,
        cmap="viridis"
    )

    barra = fig.colorbar(
        contorno,
        ax=ax
    )

    barra.set_label("log10(1 + f(x, y))")

    optimo = OPTIMOS[nombre_funcion]

    ax.scatter(
        optimo[0],
        optimo[1],
        marker="*",
        color="red",
        edgecolors="white",
        s=220,
        label="Minimo global",
        zorder=5
    )

    ax.set_xlabel("x1")
    ax.set_ylabel("x2")

    inferior, superior = DOMINIOS[nombre_funcion]

    ax.set_xlim(inferior, superior)
    ax.set_ylim(inferior, superior)

    return fig, ax


def seleccionar_fotogramas(historial):

    cantidad = min(
        len(historial),
        MAX_FOTOGRAMAS
    )

    return np.unique(
        np.linspace(
            0,
            len(historial) - 1,
            cantidad,
            dtype=int
        )
    )


def animar_gradiente(nombre_funcion):

    resultado = ejecutar_algoritmo(
        "gradiente",
        nombre_funcion,
        dimension=2,
        semilla=SEMILLA
    )

    historial = resultado["historial"]
    valores = resultado["historial_valores"]

    fotogramas = seleccionar_fotogramas(
        historial
    )

    fig, ax = preparar_figura(
        nombre_funcion
    )

    trayectoria, = ax.plot(
        [],
        [],
        color="white",
        linewidth=1.5,
        label="Trayectoria"
    )

    punto, = ax.plot(
        [],
        [],
        "o",
        color="orange",
        markersize=9,
        label="Posicion actual"
    )

    ax.scatter(
        historial[0, 0],
        historial[0, 1],
        color="cyan",
        edgecolors="black",
        s=80,
        label="Punto inicial"
    )

    titulo = ax.set_title("")

    ax.legend(loc="upper right")

    def actualizar(indice):

        trayectoria.set_data(
            historial[:indice + 1, 0],
            historial[:indice + 1, 1]
        )

        punto.set_data(
            [historial[indice, 0]],
            [historial[indice, 1]]
        )

        titulo.set_text(
            f"Descenso por gradiente - "
            f"{nombre_funcion.capitalize()}\n"
            f"Iteracion: {indice} | "
            f"f(x): {valores[indice]:.6e}"
        )

        return trayectoria, punto, titulo

    animacion = FuncAnimation(
        fig,
        actualizar,
        frames=fotogramas,
        interval=1000 / FPS,
        blit=False,
        repeat=True
    )

    archivo = (
        RUTA_ANIMACIONES
        / f"gradiente_{nombre_funcion}_2d.gif"
    )

    animacion.save(
        archivo,
        writer=PillowWriter(fps=FPS),
        dpi=100
    )

    plt.close(fig)

    print(f"Animacion generada: {archivo.name}")


def animar_pso(nombre_funcion):

    resultado = ejecutar_algoritmo(
        "pso",
        nombre_funcion,
        dimension=2,
        semilla=SEMILLA
    )

    historial = resultado["historial_enjambre"]

    mejores = resultado["historial"]

    valores = resultado["historial_valores"]

    fotogramas = seleccionar_fotogramas(
        historial
    )

    fig, ax = preparar_figura(
        nombre_funcion
    )

    particulas = ax.scatter(
        historial[0, :, 0],
        historial[0, :, 1],
        color="cyan",
        edgecolors="black",
        linewidths=0.5,
        s=35,
        label="Particulas"
    )

    mejor = ax.scatter(
        mejores[0, 0],
        mejores[0, 1],
        marker="D",
        color="orange",
        edgecolors="black",
        s=90,
        label="Mejor solucion",
        zorder=6
    )

    titulo = ax.set_title("")

    ax.legend(loc="upper right")

    def actualizar(indice):

        particulas.set_offsets(
            historial[indice]
        )

        mejor.set_offsets(
            mejores[indice].reshape(1, 2)
        )

        titulo.set_text(
            f"PSO - "
            f"{nombre_funcion.capitalize()}\n"
            f"Iteracion: {indice} | "
            f"Mejor f(x): {valores[indice]:.6e}"
        )

        return particulas, mejor, titulo

    animacion = FuncAnimation(
        fig,
        actualizar,
        frames=fotogramas,
        interval=1000 / FPS,
        blit=False,
        repeat=True
    )

    archivo = (
        RUTA_ANIMACIONES
        / f"pso_{nombre_funcion}_2d.gif"
    )

    animacion.save(
        archivo,
        writer=PillowWriter(fps=FPS),
        dpi=100
    )

    plt.close(fig)

    print(f"Animacion generada: {archivo.name}")


def main():

    for nombre_funcion in FUNCIONES:

        print(
            f"\nGenerando animaciones de "
            f"{nombre_funcion.capitalize()}..."
        )

        animar_gradiente(nombre_funcion)

        animar_pso(nombre_funcion)

    print("\nTodas las animaciones fueron generadas.")
    print(RUTA_ANIMACIONES)


if __name__ == "__main__":
    main()
