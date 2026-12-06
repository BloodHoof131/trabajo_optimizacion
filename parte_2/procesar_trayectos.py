
import json
import time
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import requests

from shapely.geometry import LineString

from parte_2.ciudades import CIUDADES

from parte_2.obtener_datos import (
    RUTA_DATOS,
    ARCHIVO_COORDENADAS,
    HEADERS
)

from parte_2.detectar_peajes import (
    cargar_carreteras_peaje,
    detectar_peajes,
    proyectar,
    URL_OSRM_RUTAS
)


INTERVALO_CONSULTAS = 2.0

UMBRAL_PEAJE_KM = 1.0

# Limitar inicialmente la prueba.
# Usar None para eliminar el limite.
MAX_NUEVAS_CONSULTAS = 10

CARPETA_RUTAS = RUTA_DATOS / "rutas_osrm"

CARPETA_RUTAS.mkdir(
    parents=True,
    exist_ok=True
)

ARCHIVO_PROGRESO = (
    RUTA_DATOS / "trayectos_procesados.jsonl"
)

ARCHIVO_RESUMEN = (
    RUTA_DATOS / "resumen_trayectos.csv"
)

ARCHIVO_DETALLE = (
    RUTA_DATOS / "detalle_peajes_trayectos.csv"
)


def cargar_progreso():

    registros = {}

    if ARCHIVO_PROGRESO.exists():

        with open(
            ARCHIVO_PROGRESO,
            encoding="utf-8"
        ) as archivo:

            for linea in archivo:

                if not linea.strip():
                    continue

                registro = json.loads(linea)

                clave = (
                    registro["origen"],
                    registro["destino"]
                )

                registros[clave] = registro

    return registros


def guardar_progreso(registro):

    with open(
        ARCHIVO_PROGRESO,
        "a",
        encoding="utf-8"
    ) as archivo:

        archivo.write(
            json.dumps(
                registro,
                ensure_ascii=False
            ) + "\n"
        )


def obtener_ruta(
    i,
    j,
    coordenadas,
    sesion
):

    archivo_ruta = (
        CARPETA_RUTAS
        / f"ruta_{i:02d}_{j:02d}.json"
    )

    if archivo_ruta.exists():

        with open(
            archivo_ruta,
            encoding="utf-8"
        ) as archivo:

            return json.load(archivo)

    a = coordenadas.loc[CIUDADES[i]]
    b = coordenadas.loc[CIUDADES[j]]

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

    time.sleep(INTERVALO_CONSULTAS)

    respuesta = sesion.get(
        URL_OSRM_RUTAS + puntos,
        params=parametros,
        timeout=90
    )

    respuesta.raise_for_status()

    datos = respuesta.json()

    if datos.get("code") != "Ok":

        raise RuntimeError(datos)

    datos["fecha_consulta"] = (
        datetime.now(timezone.utc).isoformat()
    )

    datos["url_consultada"] = respuesta.url

    with open(
        archivo_ruta,
        "w",
        encoding="utf-8"
    ) as archivo:

        json.dump(
            datos,
            archivo,
            ensure_ascii=False
        )

    return datos


def procesar_trayecto(
    i,
    j,
    coordenadas,
    sesion,
    geometrias,
    propiedades,
    indice,
    distancias_originales,
    tiempos_originales
):

    datos = obtener_ruta(
        i,
        j,
        coordenadas,
        sesion
    )

    ruta = datos["routes"][0]

    distancia = ruta["distance"] / 1000

    tiempo = ruta["duration"] / 3600

    geometria = proyectar(
        LineString(
            ruta["geometry"]["coordinates"]
        )
    )

    peajes = detectar_peajes(
        geometria,
        geometrias,
        propiedades,
        indice
    )

    total_detectado = float(
        peajes["longitud_coincidente_km"].sum()
    )

    peajes_filtrados = peajes[
        peajes["longitud_coincidente_km"]
        >= UMBRAL_PEAJE_KM
    ]

    total_filtrado = float(
        peajes_filtrados[
            "longitud_coincidente_km"
        ].sum()
    )

    diferencia_distancia = abs(
        distancia - distancias_originales[i, j]
    )

    diferencia_tiempo = abs(
        tiempo - tiempos_originales[i, j]
    )

    return {
        "origen": CIUDADES[i],
        "destino": CIUDADES[j],
        "distancia_km": distancia,
        "tiempo_horas": tiempo,
        "longitud_geometrica_km": (
            geometria.length / 1000
        ),
        "km_peaje_detectados": total_detectado,
        "km_peaje_filtrados": total_filtrado,
        "diferencia_distancia_km": (
            float(diferencia_distancia)
        ),
        "diferencia_tiempo_horas": (
            float(diferencia_tiempo)
        ),
        "fecha_consulta": datos["fecha_consulta"],
        "peajes": peajes.to_dict("records")
    }


def exportar_resultados(registros):

    resumen = []
    detalle = []

    for registro in registros.values():

        fila = {
            clave: valor
            for clave, valor in registro.items()
            if clave != "peajes"
        }

        resumen.append(fila)

        for peaje in registro["peajes"]:

            detalle.append({
                "origen": registro["origen"],
                "destino": registro["destino"],
                "referencia": peaje["referencia"],
                "longitud_coincidente_km": (
                    peaje["longitud_coincidente_km"]
                ),
                "supera_umbral": (
                    peaje["longitud_coincidente_km"]
                    >= UMBRAL_PEAJE_KM
                )
            })

    pd.DataFrame(resumen).to_csv(
        ARCHIVO_RESUMEN,
        index=False,
        encoding="utf-8-sig"
    )

    pd.DataFrame(
        detalle,
        columns=[
            "origen",
            "destino",
            "referencia",
            "longitud_coincidente_km",
            "supera_umbral"
        ]
    ).to_csv(
        ARCHIVO_DETALLE,
        index=False,
        encoding="utf-8-sig"
    )


def main():

    coordenadas = pd.read_csv(
        ARCHIVO_COORDENADAS
    ).set_index("ciudad")

    distancias_originales = pd.read_csv(
        RUTA_DATOS / "distancias_km.csv",
        index_col=0
    ).loc[CIUDADES, CIUDADES].to_numpy()

    tiempos_originales = pd.read_csv(
        RUTA_DATOS / "tiempos_horas.csv",
        index_col=0
    ).loc[CIUDADES, CIUDADES].to_numpy()

    geometrias, propiedades, indice = (
        cargar_carreteras_peaje()
    )

    registros = cargar_progreso()

    total = len(CIUDADES) * (
        len(CIUDADES) - 1
    )

    print("Trayectos totales:", total)

    print(
        "Trayectos almacenados:",
        len(registros)
    )

    nuevos = 0

    sesion = requests.Session()
    sesion.headers.update(HEADERS)

    try:

        for i, origen in enumerate(CIUDADES):

            for j, destino in enumerate(CIUDADES):

                if i == j:
                    continue

                clave = (origen, destino)

                if clave in registros:
                    continue

                if (
                    MAX_NUEVAS_CONSULTAS is not None
                    and nuevos >= MAX_NUEVAS_CONSULTAS
                ):
                    return

                registro = procesar_trayecto(
                    i,
                    j,
                    coordenadas,
                    sesion,
                    geometrias,
                    propiedades,
                    indice,
                    distancias_originales,
                    tiempos_originales
                )

                guardar_progreso(registro)

                registros[clave] = registro

                nuevos += 1

                print(
                    f"[{len(registros)}/{total}] "
                    f"{origen} -> {destino} | "
                    f"{registro['distancia_km']:.2f} km | "
                    f"Peaje detectado: "
                    f"{registro['km_peaje_filtrados']:.2f} km",
                    flush=True
                )

    except KeyboardInterrupt:

        print("\nProceso detenido por el usuario.")

    except requests.RequestException as error:

        print("\nError de conexion:")
        print(error)

        print(
            "El progreso se ha conservado. "
            "Revisar el error antes de reanudar."
        )

    finally:

        sesion.close()

        exportar_resultados(registros)

        print("\n" + "=" * 60)

        print(
            "Trayectos procesados:",
            len(registros)
        )

        print(
            "Trayectos pendientes:",
            total - len(registros)
        )

        print("Nuevos trayectos:", nuevos)

        print(
            f"Progreso: "
            f"{100 * len(registros) / total:.2f}%"
        )

        if registros:

            print(
                "Maxima diferencia de distancia:",
                round(max(
                    r["diferencia_distancia_km"]
                    for r in registros.values()
                ), 4),
                "km"
            )

            print(
                "Maxima diferencia de tiempo:",
                round(max(
                    r["diferencia_tiempo_horas"]
                    for r in registros.values()
                ), 4),
                "horas"
            )

        print("\nProgreso guardado correctamente.")


if __name__ == "__main__":
    main()
