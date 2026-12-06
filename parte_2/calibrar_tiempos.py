
from pathlib import Path
import json

import numpy as np
import pandas as pd


DATOS = (
    Path(__file__).resolve().parent.parent
    / "datos"
    / "parte_2"
)

LOCAL = DATOS / "trayectos_locales"

SEMILLA = 42
PROPORCION_CALIBRACION = 0.8


def calcular_metricas(real, estimado):

    error = estimado - real

    error_porcentual = 100 * error / real

    return {
        "trayectos": int(len(real)),
        "mae_horas": float(
            np.mean(np.abs(error))
        ),
        "rmse_horas": float(
            np.sqrt(np.mean(error ** 2))
        ),
        "mape_porcentaje": float(
            np.mean(np.abs(error_porcentual))
        ),
        "sesgo_porcentual": float(
            np.mean(error_porcentual)
        ),
        "percentil_95_error_porcentual": float(
            np.percentile(
                np.abs(error_porcentual), 95
            )
        )
    }


def mostrar_metricas(titulo, metricas):

    print("\n" + titulo)

    for nombre, valor in metricas.items():

        if isinstance(valor, float):
            print(f"{nombre}: {valor:.6f}")
        else:
            print(f"{nombre}: {valor}")


def main():

    osrm = pd.read_csv(
        DATOS / "tiempos_horas.csv",
        index_col=0
    )

    local = pd.read_csv(
        LOCAL / "tiempos_horas.csv",
        index_col=0
    )

    local = local.loc[
        osrm.index,
        osrm.columns
    ]

    real = osrm.to_numpy(dtype=float)
    estimado = local.to_numpy(dtype=float)

    n = len(real)

    assert real.shape == (47, 47)
    assert estimado.shape == (47, 47)

    assert np.isfinite(real).all()
    assert np.isfinite(estimado).all()

    mascara = ~np.eye(n, dtype=bool)

    assert np.all(real[mascara] > 0)
    assert np.all(estimado[mascara] > 0)

    # Pares no dirigidos para mantener
    # juntos los recorridos de ida y vuelta.

    pares = np.array([
        (i, j)
        for i in range(n)
        for j in range(i + 1, n)
    ])

    rng = np.random.default_rng(SEMILLA)

    rng.shuffle(pares)

    corte = int(
        len(pares) * PROPORCION_CALIBRACION
    )

    pares_calibracion = pares[:corte]
    pares_validacion = pares[corte:]

    def obtener_mascara(pares):

        m = np.zeros(
            (n, n),
            dtype=bool
        )

        for i, j in pares:
            m[i, j] = True
            m[j, i] = True

        return m

    m_cal = obtener_mascara(
        pares_calibracion
    )

    m_val = obtener_mascara(
        pares_validacion
    )

    assert not np.any(m_cal & m_val)

    assert np.array_equal(
        m_cal | m_val,
        mascara
    )

    # Ajustar exclusivamente con el
    # conjunto de calibracion.

    factor = float(np.median(
        real[m_cal] / estimado[m_cal]
    ))

    calibrado = estimado * factor

    np.fill_diagonal(calibrado, 0)

    print("=" * 60)
    print("CALIBRACION DE TIEMPOS")
    print("=" * 60)

    print(
        "Trayectos de calibracion:",
        int(m_cal.sum())
    )

    print(
        "Trayectos de validacion:",
        int(m_val.sum())
    )

    print(f"Factor obtenido: {factor:.8f}")

    print(
        f"Incremento de tiempos: "
        f"{100 * (factor - 1):.2f}%"
    )

    resultados = {
        "semilla": SEMILLA,
        "proporcion_calibracion": (
            PROPORCION_CALIBRACION
        ),
        "factor": factor,
        "metodo": (
            "Mediana de cocientes OSRM/local"
        ),
        "calibracion_antes": calcular_metricas(
            real[m_cal],
            estimado[m_cal]
        ),
        "calibracion_despues": calcular_metricas(
            real[m_cal],
            calibrado[m_cal]
        ),
        "validacion_antes": calcular_metricas(
            real[m_val],
            estimado[m_val]
        ),
        "validacion_despues": calcular_metricas(
            real[m_val],
            calibrado[m_val]
        ),
        "global_antes": calcular_metricas(
            real[mascara],
            estimado[mascara]
        ),
        "global_despues": calcular_metricas(
            real[mascara],
            calibrado[mascara]
        )
    }

    for nombre, metricas in resultados.items():

        if isinstance(metricas, dict):

            mostrar_metricas(
                nombre.upper(),
                metricas
            )

    pd.DataFrame(
        calibrado,
        index=osrm.index,
        columns=osrm.columns
    ).to_csv(
        LOCAL / "tiempos_horas_calibrados.csv"
    )

    origenes, destinos = np.where(mascara)

    detalle = pd.DataFrame({
        "origen": (
            osrm.index.to_numpy()[origenes]
        ),
        "destino": (
            osrm.columns.to_numpy()[destinos]
        ),
        "tiempo_osrm": real[mascara],
        "tiempo_original": estimado[mascara],
        "tiempo_calibrado": calibrado[mascara],
        "conjunto": np.where(
            m_cal[mascara],
            "calibracion",
            "validacion"
        ),
        "error_porcentual_calibrado": (
            100
            * (calibrado[mascara] - real[mascara])
            / real[mascara]
        )
    })

    detalle.to_csv(
        LOCAL / "detalle_calibracion.csv",
        index=False
    )

    with open(
        LOCAL / "metadatos_calibracion.json",
        "w",
        encoding="utf-8"
    ) as archivo:

        json.dump(
            resultados,
            archivo,
            indent=4,
            ensure_ascii=False
        )

    print("\nArchivos generados:")

    print("tiempos_horas_calibrados.csv")
    print("detalle_calibracion.csv")
    print("metadatos_calibracion.json")

    print("\nCalibracion completada.")


if __name__ == "__main__":
    main()
