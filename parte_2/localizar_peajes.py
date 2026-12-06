
from pathlib import Path

import numpy as np
import pandas as pd


DATOS = (
    Path(__file__).resolve().parent.parent
    / "datos"
    / "parte_2"
)

GRAFO = DATOS / "grafo_vial"
LOCAL = DATOS / "trayectos_locales"


def main():

    tramos = pd.read_csv(
        LOCAL / "tramos_peajes_locales.csv"
    )

    with np.load(GRAFO / "nodos.npz") as nodos:

        latitudes = nodos["latitud"]
        longitudes = nodos["longitud"]
        osm_ids = nodos["osm_id"]

    entradas = tramos["nodo_entrada"].to_numpy(
        dtype=np.int64
    )

    salidas = tramos["nodo_salida"].to_numpy(
        dtype=np.int64
    )

    assert np.all(entradas >= 0)
    assert np.all(salidas >= 0)
    assert np.all(entradas < len(latitudes))
    assert np.all(salidas < len(latitudes))

    tramos["osm_entrada"] = osm_ids[entradas]
    tramos["osm_salida"] = osm_ids[salidas]

    tramos["latitud_entrada"] = latitudes[entradas]
    tramos["longitud_entrada"] = longitudes[entradas]

    tramos["latitud_salida"] = latitudes[salidas]
    tramos["longitud_salida"] = longitudes[salidas]

    columnas = [
        "referencia",
        "nodo_entrada",
        "nodo_salida"
    ]

    unicos = (
        tramos.groupby(columnas, dropna=False)
        .agg(
            km=("km", "first"),
            apariciones=("km", "size"),
            osm_entrada=("osm_entrada", "first"),
            osm_salida=("osm_salida", "first"),
            latitud_entrada=("latitud_entrada", "first"),
            longitud_entrada=("longitud_entrada", "first"),
            latitud_salida=("latitud_salida", "first"),
            longitud_salida=("longitud_salida", "first")
        )
        .reset_index()
        .sort_values(
            ["referencia", "apariciones"],
            ascending=[True, False]
        )
    )

    unicos.to_csv(
        LOCAL / "tramos_peajes_unicos.csv",
        index=False
    )

    sin_referencia = unicos[
        unicos["referencia"] == "SIN REFERENCIA"
    ]

    sin_referencia.to_csv(
        LOCAL / "peajes_sin_referencia.csv",
        index=False
    )

    print("=" * 60)
    print("LOCALIZACION DE PEAJES")
    print("=" * 60)

    print("Tramos originales:", len(tramos))
    print("Tramos unicos dirigidos:", len(unicos))
    print(
        "Tramos unicos sin referencia:",
        len(sin_referencia)
    )

    print("\nTramos unicos por carretera:")

    print(
        unicos["referencia"]
        .value_counts()
        .to_string()
    )

    print("\nArchivos generados:")
    print("tramos_peajes_unicos.csv")
    print("peajes_sin_referencia.csv")

    print("\nLocalizacion completada.")


if __name__ == "__main__":
    main()
