
from pathlib import Path

import pandas as pd
import numpy as np


KEY = [
    "referencia",
    "nodo_entrada",
    "nodo_salida"
]


def generar(datos):

    datos = Path(datos)
    local = datos / "trayectos_locales"

    a = pd.read_csv(
        datos / "asignacion_tramos_peajes_final.csv"
    )

    t = pd.read_csv(
        local / "tramos_peajes_locales.csv"
    )

    r = pd.read_csv(
        local / "resumen_peajes_locales.csv"
    )

    ciudades = pd.read_csv(
        datos / "coordenadas.csv"
    )["ciudad"].tolist()

    # Validar los datos de entrada.

    assert len(ciudades) == len(set(ciudades)) == 47

    assert not a.duplicated(KEY).any()

    assert not r.duplicated(
        ["origen", "destino"]
    ).any() and len(r) == 2162

    assert set(zip(r.origen, r.destino)) == {
        (i, j)
        for i in ciudades
        for j in ciudades
        if i != j
    }

    assert np.isfinite(a.costo_eur).all()

    assert (a.costo_eur >= 0).all()

    # Asociar los costos a cada tramo recorrido.

    t = t.merge(
        a[KEY + ["km", "costo_eur"]],
        on=KEY,
        how="left",
        validate="many_to_one",
        suffixes=("", "_asignado")
    )

    assert t.costo_eur.notna().all()

    assert np.allclose(
        t.km,
        t.km_asignado,
        rtol=1e-6,
        atol=1e-6
    )

    # Sumar los peajes de cada trayecto.

    sumas = t.groupby(
        ["origen", "destino"]
    ).costo_eur.sum()

    # Construir la matriz de 47 x 47.

    m = pd.DataFrame(
        0.0,
        index=ciudades,
        columns=ciudades
    )

    for (i, j), v in sumas.items():

        assert i in ciudades
        assert j in ciudades
        assert i != j

        m.loc[i, j] = v

    assert np.isclose(
        m.to_numpy().sum(),
        t.costo_eur.sum()
    )

    # Guardar la matriz monetaria.

    m.to_csv(
        datos / "peajes_eur.csv",
        float_format="%.6f"
    )

    print("=" * 60)
    print("MATRIZ DE PEAJES")
    print("=" * 60)

    print("Matriz:", m.shape)

    print(
        "Trayectos positivos:",
        int((m.to_numpy() > 0).sum())
    )

    print(
        "Maximo:",
        m.to_numpy().max()
    )

    print(
        "ESCENARIO ESTIMADO: "
        "no representa tarifas efectivas verificadas."
    )


if __name__ == "__main__":

    generar(
        Path(__file__).resolve().parent.parent
        / "datos"
        / "parte_2"
    )
