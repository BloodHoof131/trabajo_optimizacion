
import numpy as np

from parte_2.costos import (
    cargar_datos,
    construir_matriz_costos,
    generar_ruta_aleatoria,
    validar_ruta,
    evaluar_ruta,
    desglosar_ruta,
    obtener_nombres_ruta
)

from parte_2.ciudades import CIUDADES


def main():

    distancias, tiempos, peajes = cargar_datos(
        modo_prueba=True
    )

    matriz_costos = construir_matriz_costos(
        distancias,
        tiempos,
        peajes,
        valor_hora=20
    )

    print("\n" + "=" * 60)
    print("VERIFICACION DE LA MATRIZ DE COSTOS")
    print("=" * 60)

    print(
        "Dimension:",
        matriz_costos.shape
    )

    print(
        "Costo maximo:",
        round(matriz_costos.max(), 2),
        "EUR"
    )

    print(
        "Matriz simetrica:",
        np.allclose(
            matriz_costos,
            matriz_costos.T
        )
    )

    assert matriz_costos.shape == (47, 47)

    assert np.all(
        np.isfinite(matriz_costos)
    )

    assert np.all(
        matriz_costos >= 0
    )

    assert np.allclose(
        np.diag(matriz_costos),
        0
    )

    i = CIUDADES.index("Madrid")
    j = CIUDADES.index("Barcelona")

    print("\nMadrid -> Barcelona")

    print(
        "Distancia:",
        round(distancias[i, j], 2),
        "km"
    )

    print(
        "Tiempo:",
        round(tiempos[i, j], 2),
        "horas"
    )

    print(
        "Costo sin peajes:",
        round(matriz_costos[i, j], 2),
        "EUR"
    )

    ruta = generar_ruta_aleatoria(
        semilla=42
    )

    assert validar_ruta(ruta)

    costo = evaluar_ruta(
        ruta,
        matriz_costos
    )

    desglose = desglosar_ruta(
        ruta,
        distancias,
        tiempos,
        peajes,
        valor_hora=20
    )

    assert np.isclose(
        costo,
        desglose["costo_total_eur"]
    )

    print("\n" + "=" * 60)
    print("PRUEBA DE RUTA ALEATORIA")
    print("=" * 60)

    print("Ciudades visitadas:", len(ruta))

    print("Ruta valida:", validar_ruta(ruta))

    print("\nDESGLOSE ECONOMICO")

    for clave, valor in desglose.items():

        print(
            f"{clave}: {valor:.2f}"
        )

    print("\nRECORRIDO COMPLETO")

    print(
        " -> ".join(
            obtener_nombres_ruta(ruta)
        )
    )

    print("\nTodas las verificaciones exitosas.")


if __name__ == "__main__":
    main()
