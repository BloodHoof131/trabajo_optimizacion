
import json

import requests
import pandas as pd

from shapely.geometry import LineString, shape
from shapely import transform
from shapely.ops import unary_union
from shapely.strtree import STRtree

from pyproj import Transformer

from parte_2.obtener_datos import (
    RUTA_DATOS,
    ARCHIVO_COORDENADAS,
    HEADERS
)


URL_OSRM_RUTAS = (
    "https://router.project-osrm.org"
    "/route/v1/driving/"
)

TOLERANCIA_METROS = 15

COINCIDENCIA_MINIMA = 0.80

TRANSFORMADOR = Transformer.from_crs(
    "EPSG:4326",
    "EPSG:3035",
    always_xy=True
)


def proyectar(geometria):

    return transform(
        geometria,
        TRANSFORMADOR.transform,
        interleaved=False
    )


def cargar_carreteras_peaje():

    archivo = (
        RUTA_DATOS
        / "carreteras_peaje.geojson"
    )

    with open(
        archivo,
        encoding="utf-8"
    ) as f:

        datos = json.load(f)

    geometrias = []
    propiedades = []

    for elemento in datos["features"]:

        geometria = proyectar(
            shape(elemento["geometry"])
        )

        if geometria.is_empty:
            continue

        if geometria.length <= 0:
            continue

        geometrias.append(geometria)

        propiedades.append(
            elemento["properties"]
        )

    indice = STRtree(geometrias)

    return geometrias, propiedades, indice


def obtener_ruta(origen, destino):

    coordenadas = pd.read_csv(
        ARCHIVO_COORDENADAS
    ).set_index("ciudad")

    a = coordenadas.loc[origen]
    b = coordenadas.loc[destino]

    puntos = (
        f"{a.longitud:.7f},{a.latitud:.7f};"
        f"{b.longitud:.7f},{b.latitud:.7f}"
    )

    parametros = {
        "overview": "full",
        "geometries": "geojson",
        "steps": "false",
        "alternatives": "false"
    }

    respuesta = requests.get(
        URL_OSRM_RUTAS + puntos,
        params=parametros,
        headers=HEADERS,
        timeout=60
    )

    respuesta.raise_for_status()

    datos = respuesta.json()

    if datos.get("code") != "Ok":

        raise RuntimeError(datos)

    ruta = datos["routes"][0]

    geometria = LineString(
        ruta["geometry"]["coordinates"]
    )

    return {
        "geometria": proyectar(geometria),
        "distancia_km": ruta["distance"] / 1000,
        "tiempo_horas": ruta["duration"] / 3600
    }



def detectar_peajes(
    ruta,
    geometrias,
    propiedades,
    indice
):

    corredor = ruta.buffer(
        TOLERANCIA_METROS
    )

    candidatos = indice.query(
        corredor,
        predicate="intersects"
    )

    coincidencias = {}

    for i in candidatos:

        segmento = geometrias[i]

        referencia = propiedades[i]["referencia"]

        zona_peaje = segmento.buffer(
            TOLERANCIA_METROS
        )

        tramo_recorrido = ruta.intersection(
            zona_peaje
        )

        if tramo_recorrido.is_empty:
            continue

        if tramo_recorrido.length <= 0:
            continue

        if referencia not in coincidencias:

            coincidencias[referencia] = []

        coincidencias[referencia].append(
            tramo_recorrido
        )

    resultados = []

    recorrido_contabilizado = LineString()

    # Priorizar carreteras identificadas.
    referencias = sorted(
        coincidencias,
        key=lambda ref: (
            ref == "Sin referencia",
            -unary_union(
                coincidencias[ref]
            ).length
        )
    )

    for referencia in referencias:

        geometria_unificada = unary_union(
            coincidencias[referencia]
        )

        geometria_unica = (
            geometria_unificada.difference(
                recorrido_contabilizado
            )
        )

        longitud_km = (
            geometria_unica.length / 1000
        )

        if longitud_km <= 0:
            continue

        resultados.append({
            "referencia": referencia,
            "longitud_coincidente_km": longitud_km
        })

        recorrido_contabilizado = unary_union([
            recorrido_contabilizado,
            geometria_unica
        ])

    longitud_total_peajes = sum(
        registro["longitud_coincidente_km"]
        for registro in resultados
    )

    longitud_ruta = ruta.length / 1000

    assert longitud_total_peajes <= (
        longitud_ruta + 1e-6
    ), "La longitud de peajes supera la ruta"

    return pd.DataFrame(
        resultados,
        columns=[
            "referencia",
            "longitud_coincidente_km"
        ]
    )




def main():

    geometrias, propiedades, indice = (
        cargar_carreteras_peaje()
    )

    print(
        "Segmentos cargados:",
        len(geometrias)
    )

    trayectos = [
        ("Oviedo", "León"),
        ("Bilbao", "Zaragoza"),
        ("A Coruña", "Pontevedra"),
        ("Madrid", "Barcelona"),
        ("Madrid", "Ávila")
    ]

    registros = []

    for origen, destino in trayectos:

        print("\n" + "=" * 60)
        print(f"{origen} -> {destino}")

        ruta = obtener_ruta(
            origen,
            destino
        )

        distancia = ruta["distancia_km"]

        print(
            "Distancia OSRM:",
            round(distancia, 2),
            "km"
        )

        print(
            "Tiempo:",
            round(ruta["tiempo_horas"], 2),
            "horas"
        )

        peajes = detectar_peajes(
            ruta["geometria"],
            geometrias,
            propiedades,
            indice
        )

        total_peajes = peajes[
            "longitud_coincidente_km"
        ].sum()

        longitud_geometrica = (
            ruta["geometria"].length / 1000
        )

        porcentaje = (
            total_peajes
            / longitud_geometrica
            * 100
        )

        print(
            "Longitud geometrica:",
            round(longitud_geometrica, 2),
            "km"
        )

        print(
            "Longitud detectada de peajes:",
            round(total_peajes, 2),
            "km"
        )

        print(
            "Porcentaje del recorrido:",
            round(porcentaje, 2),
            "%"
        )

        if peajes.empty:

            print(
                "Sin coincidencias detectadas."
            )

        else:

            print("\nCoincidencias por referencia:")

            print(
                peajes.round(2).to_string(
                    index=False
                )
            )

            peajes["origen"] = origen
            peajes["destino"] = destino

            registros.extend(
                peajes.to_dict("records")
            )

    pd.DataFrame(
        registros,
        columns=[
            "referencia",
            "longitud_coincidente_km",
            "origen",
            "destino"
        ]
    ).to_csv(
        RUTA_DATOS / "prueba_deteccion_peajes_v2.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print("\nPrueba finalizada correctamente.")


if __name__ == "__main__":
    main()



if __name__ == "__main__":
    main()
