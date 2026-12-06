
import argparse
import json
import time
import numpy as np
import pandas as pd

from pathlib import Path

from parte_2.configuracion import (
    SEMILLAS,
    PRESUPUESTO_MAXIMO,
    PARAMETROS_GENETICO,
    PARAMETROS_ACO,
    VALOR_HORA_BASE
)

from parte_2.costos import (
    cargar_datos,
    construir_matriz_costos,
    evaluar_ruta,
    validar_ruta,
    desglosar_ruta,
    obtener_nombres_ruta
)

from parte_2.genetico_tsp import (
    algoritmo_genetico_tsp
)

from parte_2.colonia_hormigas import (
    colonia_hormigas_tsp
)


RUTA_RESULTADOS = (
    Path(__file__).resolve().parent.parent
    / "resultados"
    / "parte_2"
)

ALGORITMOS = [
    "genetico",
    "aco"
]


def ejecutar_algoritmo(
    algoritmo,
    matriz_costos,
    semilla
):

    if algoritmo == "genetico":

        return algoritmo_genetico_tsp(
            matriz_costos,
            presupuesto_maximo=PRESUPUESTO_MAXIMO,
            semilla=semilla,
            **PARAMETROS_GENETICO
        )

    elif algoritmo == "aco":

        return colonia_hormigas_tsp(
            matriz_costos,
            presupuesto_maximo=PRESUPUESTO_MAXIMO,
            semilla=semilla,
            **PARAMETROS_ACO
        )

    else:

        raise ValueError(
            f"Algoritmo desconocido: {algoritmo}"
        )


def guardar_json(archivo, contenido):

    temporal = archivo.with_suffix(".tmp")

    with open(
        temporal,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            contenido,
            f,
            ensure_ascii=False,
            indent=4,
            allow_nan=False
        )

    temporal.replace(archivo)


def ejecutar_experimentos(
    modo_prueba=False
):

    escenario = (
        "sin_peajes"
        if modo_prueba
        else "con_peajes"
    )

    carpeta = (
        RUTA_RESULTADOS
        / escenario
    )

    carpeta.mkdir(
        parents=True,
        exist_ok=True
    )

    carpeta_ejecuciones = (
        carpeta / "ejecuciones"
    )

    carpeta_ejecuciones.mkdir(
        exist_ok=True
    )

    distancias, tiempos, peajes = cargar_datos(
        modo_prueba=modo_prueba
    )

    matriz_costos = construir_matriz_costos(
        distancias,
        tiempos,
        peajes,
        valor_hora=VALOR_HORA_BASE
    )

    total = (
        len(ALGORITMOS)
        * len(SEMILLAS)
    )

    resultados = []

    completadas = 0

    inicio_general = time.perf_counter()

    print("=" * 60)
    print("EXPERIMENTOS TSP")
    print("=" * 60)

    print("Escenario:", escenario)
    print("Ejecuciones totales:", total)
    print("Presupuesto:", PRESUPUESTO_MAXIMO)

    for algoritmo in ALGORITMOS:

        for semilla in SEMILLAS:

            archivo = (
                carpeta_ejecuciones
                / f"{algoritmo}_{semilla}.json"
            )

            if archivo.exists():

                with open(
                    archivo,
                    encoding="utf-8"
                ) as f:

                    registro = json.load(f)

                completadas += 1

                resultados.append(registro)

                print(
                    f"[{completadas}/{total}] "
                    f"{algoritmo} | "
                    f"Semilla {semilla} | "
                    "Recuperado"
                )

                continue

            inicio = time.perf_counter()

            resultado = ejecutar_algoritmo(
                algoritmo,
                matriz_costos,
                semilla
            )

            tiempo_ejecucion = (
                time.perf_counter() - inicio
            )

            ruta = resultado["mejor_ruta"]

            costo = resultado["mejor_costo"]

            assert validar_ruta(ruta)

            assert np.isfinite(costo)

            assert resultado[
                "evaluaciones_funcion"
            ] == PRESUPUESTO_MAXIMO

            assert np.isclose(
                costo,
                evaluar_ruta(
                    ruta,
                    matriz_costos
                )
            )

            assert np.all(
                np.diff(
                    resultado["historial_costos"]
                ) <= 1e-9
            )

            desglose = desglosar_ruta(
                ruta,
                distancias,
                tiempos,
                peajes,
                valor_hora=VALOR_HORA_BASE
            )

            assert np.isclose(
                costo,
                desglose["costo_total_eur"]
            )

            registro = {
                "algoritmo": algoritmo,
                "semilla": int(semilla),
                "escenario": escenario,
                "valor_hora_eur": VALOR_HORA_BASE,
                "mejor_costo": float(costo),
                "evaluaciones": int(
                    resultado["evaluaciones_funcion"]
                ),
                "iteraciones": int(
                    resultado.get(
                        "generaciones",
                        resultado.get("iteraciones", 0)
                    )
                ),
                "tiempo_ejecucion_segundos": (
                    tiempo_ejecucion
                ),
                "mejor_ruta": ruta.tolist(),
                "ciudades_ruta": obtener_nombres_ruta(
                    ruta
                ),
                "historial_costos": [
                    float(v)
                    for v in resultado[
                        "historial_costos"
                    ]
                ],
                "historial_evaluaciones": [
                    int(v)
                    for v in resultado[
                        "historial_evaluaciones"
                    ]
                ],
                **desglose
            }

            guardar_json(
                archivo,
                registro
            )

            resultados.append(registro)

            completadas += 1

            print(
                f"[{completadas}/{total}] "
                f"{algoritmo} | "
                f"Semilla {semilla} | "
                f"Costo: {costo:.2f} EUR | "
                f"Tiempo: {tiempo_ejecucion:.2f} s",
                flush=True
            )

    df = exportar_resultados(
        resultados,
        carpeta
    )

    generar_resumen_estadistico(
        df,
        carpeta
    )

    tiempo_total = (
        time.perf_counter()
        - inicio_general
    )

    print("\n" + "=" * 60)

    print(
        f"Tiempo de esta sesion: "
        f"{tiempo_total:.2f} segundos"
    )

    print(
        "Resultados guardados en:",
        carpeta
    )


def exportar_resultados(
    resultados,
    carpeta
):

    filas = []

    historiales = []

    for registro in resultados:

        fila = {
            clave: valor
            for clave, valor in registro.items()
            if clave not in [
                "historial_costos",
                "historial_evaluaciones"
            ]
        }

        fila["mejor_ruta"] = json.dumps(
            fila["mejor_ruta"]
        )

        fila["ciudades_ruta"] = " -> ".join(
            fila["ciudades_ruta"]
        )

        filas.append(fila)

        for evaluaciones, costo in zip(
            registro["historial_evaluaciones"],
            registro["historial_costos"]
        ):

            historiales.append({
                "algoritmo": registro["algoritmo"],
                "semilla": registro["semilla"],
                "evaluaciones": evaluaciones,
                "mejor_costo": costo
            })

    df = pd.DataFrame(filas)

    df.to_csv(
        carpeta / "resultados_individuales.csv",
        index=False,
        encoding="utf-8-sig"
    )

    pd.DataFrame(historiales).to_csv(
        carpeta / "historial_convergencia.csv",
        index=False,
        encoding="utf-8-sig"
    )

    return df


def generar_resumen_estadistico(
    df,
    carpeta
):

    resumen = df.groupby(
        "algoritmo"
    ).agg(
        ejecuciones=("mejor_costo", "count"),
        media=("mejor_costo", "mean"),
        desviacion_estandar=("mejor_costo", "std"),
        mediana=("mejor_costo", "median"),
        mejor=("mejor_costo", "min"),
        peor=("mejor_costo", "max"),
        distancia_media_km=(
            "distancia_total_km", "mean"
        ),
        tiempo_medio_conduccion_horas=(
            "tiempo_total_horas", "mean"
        ),
        combustible_medio_litros=(
            "litros_consumidos", "mean"
        ),
        costo_medio_combustible=(
            "costo_combustible_eur", "mean"
        ),
        costo_medio_peajes=(
            "costo_peajes_eur", "mean"
        ),
        tiempo_medio_ejecucion_segundos=(
            "tiempo_ejecucion_segundos", "mean"
        ),
        evaluaciones_medias=(
            "evaluaciones", "mean"
        )
    ).reset_index()

    resumen.to_csv(
        carpeta / "resumen_estadistico.csv",
        index=False,
        encoding="utf-8-sig"
    )

    mejores = {}

    for algoritmo in ALGORITMOS:

        grupo = df[
            df["algoritmo"] == algoritmo
        ]

        if grupo.empty:
            continue

        mejor = grupo.loc[
            grupo["mejor_costo"].idxmin()
        ].to_dict()

        mejor["mejor_ruta"] = json.loads(
            mejor["mejor_ruta"]
        )

        mejores[algoritmo] = mejor

    guardar_json(
        carpeta / "mejores_rutas.json",
        mejores
    )

    print("\n" + "=" * 60)
    print("RESUMEN ESTADISTICO")
    print("=" * 60)

    print(
        resumen.to_string(
            index=False,
            float_format=lambda x: f"{x:.4f}"
        )
    )


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Experimentos comparativos TSP"
    )

    parser.add_argument(
        "--sin-peajes",
        action="store_true",
        help="Ejecutar escenario provisional sin peajes"
    )

    args = parser.parse_args()

    ejecutar_experimentos(
        modo_prueba=args.sin_peajes
    )
