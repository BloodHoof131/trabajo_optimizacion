from pathlib import Path

import numpy as np
import pandas as pd

from parte_2.tarifas_peajes import (
    TARIFAS_POR_KM,
    FUENTES
)


DATOS = (
    Path(__file__).resolve().parent.parent
    / "datos"
    / "parte_2"
)

LOCAL = DATOS / "trayectos_locales"


def main():

    tramos = pd.read_csv(
        LOCAL / "tramos_peajes_unicos.csv"
    )

    registros = []

    for tramo in tramos.itertuples(index=False):

        referencia = tramo.referencia

        registro = {
            "referencia": referencia,
            "nodo_entrada": tramo.nodo_entrada,
            "nodo_salida": tramo.nodo_salida,
            "km": tramo.km,
            "apariciones": tramo.apariciones,
            "latitud_entrada": tramo.latitud_entrada,
            "longitud_entrada": tramo.longitud_entrada,
            "latitud_salida": tramo.latitud_salida,
            "longitud_salida": tramo.longitud_salida,
            "costo_eur": np.nan,
            "metodo": "pendiente",
            "fuente": "",
            "observaciones": ""
        }

        if referencia in TARIFAS_POR_KM:

            registro["costo_eur"] = (
                tramo.km
                * TARIFAS_POR_KM[referencia]
            )

            registro["metodo"] = "estimacion_por_km"

            registro["fuente"] = FUENTES["SEITT"]

            registro["observaciones"] = (
                "Estimacion con tarifa maxima SEITT. "
                "No representa un cobro exacto."
            )

        elif referencia == "SIN REFERENCIA":

            registro["observaciones"] = (
                "Identificar carretera asociada "
                "y evitar doble cobro."
            )

        else:

            registro["observaciones"] = (
                "Pendiente de asignacion tarifaria."
            )

        registros.append(registro)

    resultado = pd.DataFrame(registros)

    archivo = DATOS / "asignacion_tramos_peajes.csv"

    if archivo.exists():

        raise FileExistsError(
            "El archivo de asignacion ya existe. "
            "No se sobrescribiran las tarifas."
        )

    resultado.to_csv(archivo, index=False)

    asignados = resultado["costo_eur"].notna()

    print("=" * 60)
    print("ASIGNACION DE TARIFAS")
    print("=" * 60)

    print("Tramos totales:", len(resultado))

    print("Tramos asignados:", asignados.sum())

    print("Tramos pendientes:", (~asignados).sum())

    print(
        f"Cobertura: "
        f"{100 * asignados.mean():.2f}%"
    )

    print("\nEstado por referencia:")

    print(
        resultado.groupby(
            ["referencia", "metodo"]
        ).size().to_string()
    )

    print("\nArchivo generado:")
    print(archivo)


if __name__ == "__main__":
    main()