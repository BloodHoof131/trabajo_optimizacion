
import json
from datetime import datetime, timezone

import requests
import pandas as pd

from parte_2.obtener_datos import RUTA_DATOS


URL_OVERPASS = (
    "https://overpass-api.de/api/interpreter"
)

ARCHIVO_ORIGINAL = (
    RUTA_DATOS / "respuesta_overpass_peajes.json"
)

ARCHIVO_PEAJES = (
    RUTA_DATOS / "carreteras_peaje.csv"
)

ARCHIVO_GEOMETRIAS = (
    RUTA_DATOS / "carreteras_peaje.geojson"
)


CONSULTA = """
[out:json][timeout:180];

area["ISO3166-1"="ES"]
    ["admin_level"="2"]->.espana;

way["highway"]["toll"="yes"](area.espana);

out geom;
"""


def consultar_overpass():

    if ARCHIVO_ORIGINAL.exists():

        print("Utilizando datos almacenados.")

        with open(
            ARCHIVO_ORIGINAL,
            encoding="utf-8"
        ) as archivo:

            return json.load(archivo)

    print("Consultando carreteras de peaje...")

    respuesta = requests.post(
        URL_OVERPASS,
        data={"data": CONSULTA},
        headers={
            "User-Agent": "TrabajoOptimizacionTSP-UNAL/1.0"
        },
        timeout=240
    )

    if not respuesta.ok:

        print(respuesta.text[:1000])

        respuesta.raise_for_status()

    datos = respuesta.json()

    if datos.get("remark"):

        raise RuntimeError(datos["remark"])

    if not datos.get("elements"):

        raise ValueError(
            "No se encontraron carreteras de peaje"
        )

    with open(
        ARCHIVO_ORIGINAL,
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
        "fuente": "OpenStreetMap / Overpass API",
        "url": URL_OVERPASS,
        "fecha_consulta": datetime.now(
            timezone.utc
        ).isoformat(),
        "consulta": CONSULTA,
        "atribucion": "© OpenStreetMap contributors"
    }

    with open(
        RUTA_DATOS / "metadatos_peajes_osm.json",
        "w",
        encoding="utf-8"
    ) as archivo:

        json.dump(
            metadatos,
            archivo,
            ensure_ascii=False,
            indent=2
        )

    return datos


def procesar_carreteras(datos):

    registros = []
    elementos_geojson = []

    for elemento in datos["elements"]:

        if elemento["type"] != "way":
            continue

        etiquetas = elemento.get("tags", {})

        geometria = elemento.get("geometry", [])

        coordenadas = [
            [punto["lon"], punto["lat"]]
            for punto in geometria
        ]

        if len(coordenadas) < 2:
            continue

        registro = {
            "osm_id": elemento["id"],
            "referencia": etiquetas.get(
                "ref", "Sin referencia"
            ),
            "nombre": etiquetas.get(
                "name", "Sin nombre"
            ),
            "tipo": etiquetas.get("highway", ""),
            "operador": etiquetas.get(
                "operator", ""
            ),
            "peaje": etiquetas.get("toll", ""),
            "sentido_unico": etiquetas.get(
                "oneway", ""
            ),
            "numero_puntos": len(coordenadas)
        }

        registros.append(registro)

        elementos_geojson.append({
            "type": "Feature",
            "properties": registro,
            "geometry": {
                "type": "LineString",
                "coordinates": coordenadas
            }
        })

    if not registros:

        raise ValueError(
            "No se encontraron geometrias validas"
        )

    df = pd.DataFrame(registros)

    df.to_csv(
        ARCHIVO_PEAJES,
        index=False,
        encoding="utf-8-sig"
    )

    geojson = {
        "type": "FeatureCollection",
        "features": elementos_geojson
    }

    with open(
        ARCHIVO_GEOMETRIAS,
        "w",
        encoding="utf-8"
    ) as archivo:

        json.dump(
            geojson,
            archivo,
            ensure_ascii=False
        )

    return df


def mostrar_resumen(df):

    print("\n" + "=" * 60)
    print("RESUMEN DE CARRETERAS DE PEAJE")
    print("=" * 60)

    print("Segmentos encontrados:", len(df))

    print(
        "Referencias diferentes:",
        df["referencia"].nunique()
    )

    print("\nSEGMENTOS POR REFERENCIA\n")

    resumen = (
        df.groupby("referencia")
        .size()
        .sort_values(ascending=False)
    )

    print(resumen.to_string())

    print("\nArchivos generados:")
    print(ARCHIVO_ORIGINAL)
    print(ARCHIVO_PEAJES)
    print(ARCHIVO_GEOMETRIAS)

    print("\nProceso finalizado correctamente.")


def main():

    datos = consultar_overpass()

    carreteras = procesar_carreteras(datos)

    mostrar_resumen(carreteras)


if __name__ == "__main__":
    main()
