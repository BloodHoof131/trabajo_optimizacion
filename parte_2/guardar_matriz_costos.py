
from pathlib import Path

import pandas as pd
import numpy as np

from parte_2.ciudades import CIUDADES
from parte_2.configuracion import VALOR_HORA_BASE
from parte_2.costos import (
    cargar_datos,
    construir_matriz_costos
)


def main():

    distancias, tiempos, peajes = cargar_datos()

    matriz = construir_matriz_costos(
        distancias,
        tiempos,
        peajes,
        valor_hora=VALOR_HORA_BASE
    )

    assert matriz.shape == (47, 47)
    assert np.all(np.isfinite(matriz))
    assert np.all(matriz >= 0)
    assert np.allclose(np.diag(matriz), 0)

    ruta = (
        Path(__file__).resolve().parent.parent
        / "datos"
        / "parte_2"
        / "costos_eur.csv"
    )

    df = pd.DataFrame(
        matriz,
        index=CIUDADES,
        columns=CIUDADES
    )

    df.to_csv(
        ruta,
        encoding="utf-8",
        float_format="%.10f"
    )

    print("=" * 60)
    print("MATRIZ DE COSTOS DEFINITIVA")
    print("=" * 60)

    print(f"Dimensiones: {matriz.shape}")
    print(f"Valor hora: {VALOR_HORA_BASE} EUR/h")
    print(f"Costo maximo: {matriz.max():.6f} EUR")
    print(f"Matriz asimetrica: {not np.allclose(matriz, matriz.T)}")
    print(f"Archivo guardado: {ruta}")


if __name__ == "__main__":
    main()
