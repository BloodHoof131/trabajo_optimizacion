
import time
import json
from datetime import datetime, timezone
from pathlib import Path

import requests
import numpy as np
import pandas as pd

from parte_2.ciudades import CIUDADES


RUTA_DATOS = (
    Path(__file__).resolve().parent.parent
    / "datos"
    / "parte_2"
)

RUTA_DATOS.mkdir(
    parents=True,
    exist_ok=True
)

ARCHIVO_COORDENADAS = (
    RUTA_DATOS / "coordenadas.csv"
)

ARCHIVO_DISTANCIAS = (
    RUTA_DATOS / "distancias_km.csv"
)

ARCHIVO_TIEMPOS = (
    RUTA_DATOS / "tiempos_horas.csv"
)

URL_NOMINATIM = (
    "https://nominatim.openstreetmap.org/search"
)

URL_OSRM = (
    "https://router.project-osrm.org/table/v1/driving/"
)

HEADERS = {
    "User-Agent": (
        "TrabajoOptimizacionTSP-UNAL/"
        "1.0 (Proyecto academico individual)"
    )
}


def fecha_consulta():

    return datetime.now(timezone.utc).isoformat()


def obtener_coordenadas():

    registros = []

    if ARCHIVO_COORDENADAS.exists():

        registros = pd.read_csv(
            ARCHIVO_COORDENADAS
        ).to_dict("records")

    ciudades_guardadas = {
        registro["ciudad"]
        for registro in registros
    }

    for indice, ciudad in enumerate(CIUDADES):

        if ciudad in ciudades_guardadas:

            print(
                f"[{indice + 1}/47] "
                f"{ciudad}: datos almacenados"
            )

            continue

        parametros = {
            "city": ciudad,
            "country": "España",
            "countrycodes": "es",
            "format": "jsonv2",
            "limit": 1
        }

        time.sleep(1.2)

        respuesta = requests.get(
            URL_NOMINATIM,
            params=parametros,
            headers=HEADERS,
            timeout=60
        )

        respuesta.raise_for_status()

        datos = respuesta.json()

        if not datos:

            raise ValueError(
                f"No se encontraron coordenadas "
                f"para {ciudad}"
            )

        resultado = datos[0]

        registro = {
            "ciudad": ciudad,
            "latitud": float(resultado["lat"]),
            "longitud": float(resultado["lon"]),
            "nombre_osm": resultado["display_name"],
            "fuente": "OpenStreetMap / Nominatim",
            "fecha_consulta": fecha_consulta()
        }

        registros.append(registro)

        pd.DataFrame(registros).to_csv(
            ARCHIVO_COORDENADAS,
            index=False,
            encoding="utf-8-sig"
        )

        print(
            f"[{indice + 1}/47] {ciudad}: "
            f"{registro['latitud']:.6f}, "
            f"{registro['longitud']:.6f}"
        )

    df = pd.DataFrame(registros)

    df = df.set_index("ciudad").loc[
        CIUDADES
    ].reset_index()

    df.to_csv(
        ARCHIVO_COORDENADAS,
        index=False,
        encoding="utf-8-sig"
    )

    assert len(df) == 47

    print("\nCoordenadas obtenidas correctamente.")

    return df


def obtener_matrices(df):

    archivo_original = (
        RUTA_DATOS / "respuesta_osrm.json"
    )

    if archivo_original.exists():

        print("\nUtilizando respuesta OSRM almacenada.")

        with open(
            archivo_original,
            encoding="utf-8"
        ) as archivo:

            datos = json.load(archivo)

    else:

        coordenadas = ";".join(
            f"{fila.longitud:.7f},{fila.latitud:.7f}"
            for fila in df.itertuples()
        )

        url = URL_OSRM + coordenadas

        parametros = {
            "annotations": "distance,duration"
        }

        print("\nConsultando matrices de OSRM...")

        respuesta = requests.get(
            url,
            params=parametros,
            headers=HEADERS,
            timeout=180
        )

        respuesta.raise_for_status()

        datos = respuesta.json()

        if datos.get("code") != "Ok":

            raise RuntimeError(
                f"Error de OSRM: {datos}"
            )

        with open(
            archivo_original,
            "w",
            encoding="utf-8"
        ) as archivo:

            json.dump(
                datos,
                archivo,
                ensure_ascii=False,
                indent=2
            )

        metadatos = {
            "fuente": "OSRM / OpenStreetMap",
            "fecha_consulta": fecha_consulta(),
            "url_consultada": respuesta.url,
            "perfil": "driving",
            "numero_ciudades": len(CIUDADES),
            "orden_ciudades": CIUDADES,
            "distancia_original": "metros",
            "duracion_original": "segundos",
            "distancia_exportada": "kilometros",
            "duracion_exportada": "horas",
            "atribucion": "© OpenStreetMap contributors"
        }

        with open(
            RUTA_DATOS / "metadatos_osrm.json",
            "w",
            encoding="utf-8"
        ) as archivo:

            json.dump(
                metadatos,
                archivo,
                ensure_ascii=False,
                indent=2
            )

    distancias = np.asarray(
        datos["distances"],
        dtype=float
    ) / 1000

    tiempos = np.asarray(
        datos["durations"],
        dtype=float
    ) / 3600

    assert distancias.shape == (47, 47)
    assert tiempos.shape == (47, 47)

    assert np.all(np.isfinite(distancias))
    assert np.all(np.isfinite(tiempos))

    assert np.all(distancias >= 0)
    assert np.all(tiempos >= 0)

    assert np.allclose(
        np.diag(distancias), 0
    )

    assert np.allclose(
        np.diag(tiempos), 0
    )

    fuera_diagonal = ~np.eye(
        47, dtype=bool
    )

    assert np.all(
        distancias[fuera_diagonal] > 0
    )

    assert np.all(
        tiempos[fuera_diagonal] > 0
    )

    pd.DataFrame(
        distancias,
        index=CIUDADES,
        columns=CIUDADES
    ).to_csv(
        ARCHIVO_DISTANCIAS,
        encoding="utf-8-sig"
    )

    pd.DataFrame(
        tiempos,
        index=CIUDADES,
        columns=CIUDADES
    ).to_csv(
        ARCHIVO_TIEMPOS,
        encoding="utf-8-sig"
    )

    print("\nMatrices generadas correctamente.")

    return distancias, tiempos


def verificar_datos(distancias, tiempos):

    print("\n" + "=" * 50)
    print("VERIFICACION DE DATOS")
    print("=" * 50)

    print(
        "Dimension matriz distancias:",
        distancias.shape
    )

    print(
        "Dimension matriz tiempos:",
        tiempos.shape
    )

    print(
        "Distancia maxima:",
        round(np.max(distancias), 2),
        "km"
    )

    print(
        "Tiempo maximo:",
        round(np.max(tiempos), 2),
        "horas"
    )

    trayectos = [
        ("Madrid", "Barcelona"),
        ("Madrid", "Valencia"),
        ("Madrid", "Sevilla"),
        ("Barcelona", "Bilbao"),
        ("A Coruña", "Almería")
    ]

    print("\nTRAYECTOS DE EJEMPLO")

    for origen, destino in trayectos:

        i = CIUDADES.index(origen)
        j = CIUDADES.index(destino)

        print(
            f"{origen} -> {destino}: "
            f"{distancias[i, j]:.2f} km | "
            f"{tiempos[i, j]:.2f} horas"
        )

    print(
        "\nMatriz de distancias simetrica:",
        np.allclose(distancias, distancias.T)
    )

    print(
        "Matriz de tiempos simetrica:",
        np.allclose(tiempos, tiempos.T)
    )

    print("\nVerificaciones numericas exitosas.")


def main():

    coordenadas = obtener_coordenadas()

    distancias, tiempos = obtener_matrices(
        coordenadas
    )

    verificar_datos(
        distancias,
        tiempos
    )

    print("\nArchivos guardados en:")
    print(RUTA_DATOS)


if __name__ == "__main__":
    main()
