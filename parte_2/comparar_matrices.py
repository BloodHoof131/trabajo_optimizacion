
from pathlib import Path

import numpy as np
import pandas as pd


DATOS = (
    Path(__file__).resolve().parent.parent
    / "datos"
    / "parte_2"
)

LOCAL = DATOS / "trayectos_locales"


def comparar(archivo, unidad):

    osrm = pd.read_csv(
        DATOS / archivo,
        index_col=0
    )

    local = pd.read_csv(
        LOCAL / archivo,
        index_col=0
    )

    local = local.loc[osrm.index, osrm.columns]

    a = osrm.to_numpy(dtype=float)
    b = local.to_numpy(dtype=float)

    assert a.shape == (47, 47)
    assert b.shape == (47, 47)
    assert np.isfinite(a).all()
    assert np.isfinite(b).all()

    mascara = ~np.eye(47, dtype=bool)

    a = a[mascara]
    b = b[mascara]

    assert np.all(a > 0)
    assert np.all(b > 0)

    error = b - a
    error_porcentual = 100 * error / a

    print("\n" + "=" * 60)
    print(archivo)
    print("=" * 60)

    print("Trayectos comparados:", len(a))

    print(f"Media OSRM: {a.mean():.4f} {unidad}")

    print(f"Media local: {b.mean():.4f} {unidad}")

    print(
        f"Error absoluto medio: "
        f"{np.abs(error).mean():.4f} {unidad}"
    )

    print(
        f"Error porcentual medio: "
        f"{error_porcentual.mean():.2f}%"
    )

    print(
        f"MAPE: "
        f"{np.abs(error_porcentual).mean():.2f}%"
    )

    print(
        f"Error porcentual mediano: "
        f"{np.median(error_porcentual):.2f}%"
    )

    print(
        f"Percentil 95 del error absoluto porcentual: "
        f"{np.percentile(np.abs(error_porcentual), 95):.2f}%"
    )

    print(
        f"Error porcentual absoluto maximo: "
        f"{np.abs(error_porcentual).max():.2f}%"
    )

    print(
        f"Factor mediano OSRM/local: "
        f"{np.median(a / b):.6f}"
    )

    print(
        f"Correlacion: "
        f"{np.corrcoef(a, b)[0, 1]:.6f}"
    )

    origenes, destinos = np.where(mascara)

    detalle = pd.DataFrame({
        "origen": osrm.index.to_numpy()[origenes],
        "destino": osrm.columns.to_numpy()[destinos],
        "osrm": a,
        "local": b,
        "error": error,
        "error_porcentual": error_porcentual,
        "error_absoluto_porcentual": np.abs(
            error_porcentual
        )
    })

    detalle.to_csv(
        LOCAL / f"comparacion_{archivo}",
        index=False
    )

    print("\nCinco trayectos con mayor diferencia:")

    print(
        detalle.nlargest(
            5,
            "error_absoluto_porcentual"
        ).to_string(index=False)
    )


def main():

    comparar("distancias_km.csv", "km")
    comparar("tiempos_horas.csv", "h")

    print("\nComparacion completada correctamente.")


if __name__ == "__main__":
    main()
