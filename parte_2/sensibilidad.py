
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

from parte_2.configuracion import (
    VALOR_HORA_BASE,
    VALORES_HORA_SENSIBILIDAD,
    PRESUPUESTO_MAXIMO
)

from parte_2.costos import (
    cargar_datos,
    construir_matriz_costos,
    evaluar_ruta,
    validar_ruta,
    desglosar_ruta,
    obtener_nombres_ruta
)

from parte_2.experimentos import ejecutar_algoritmo


RUTA_PROYECTO = Path(__file__).resolve().parent.parent

RUTA_RESULTADOS = (
    RUTA_PROYECTO
    / "resultados"
    / "parte_2"
    / "sensibilidad"
)

RUTA_BASE = (
    RUTA_PROYECTO
    / "resultados"
    / "parte_2"
    / "con_peajes"
    / "ejecuciones"
)

ALGORITMOS = ["genetico", "aco"]

SEMILLAS_SENSIBILIDAD = list(range(10))


def guardar_json(ruta, datos):

    ruta.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    temporal = ruta.with_suffix(".tmp")

    with open(
        temporal,
        "w",
        encoding="utf-8"
    ) as archivo:

        json.dump(
            datos,
            archivo,
            ensure_ascii=False,
            indent=2
        )

    temporal.replace(ruta)


def cargar_json(ruta):

    with open(
        ruta,
        "r",
        encoding="utf-8"
    ) as archivo:

        return json.load(archivo)


def ejecutar_sensibilidad():

    RUTA_RESULTADOS.mkdir(
        parents=True,
        exist_ok=True
    )

    distancias, tiempos, peajes = cargar_datos()

    registros = []

    total = (
        len(VALORES_HORA_SENSIBILIDAD)
        * len(ALGORITMOS)
        * len(SEMILLAS_SENSIBILIDAD)
    )

    contador = 0

    inicio_general = time.perf_counter()

    for valor_hora in VALORES_HORA_SENSIBILIDAD:

        matriz_costos = construir_matriz_costos(
            distancias,
            tiempos,
            peajes,
            valor_hora=valor_hora
        )

        print("\n" + "=" * 60)
        print(f"VALOR HORA: {valor_hora} EUR/h")
        print("=" * 60)

        for algoritmo in ALGORITMOS:

            for semilla in SEMILLAS_SENSIBILIDAD:

                contador += 1

                carpeta = (
                    RUTA_RESULTADOS
                    / "ejecuciones"
                    / f"hora_{valor_hora:g}"
                )

                ruta_archivo = (
                    carpeta
                    / f"{algoritmo}_{semilla}.json"
                )

                if ruta_archivo.exists():

                    registro = cargar_json(
                        ruta_archivo
                    )

                    origen = "recuperado"

                else:

                    if valor_hora == VALOR_HORA_BASE:

                        archivo_base = (
                            RUTA_BASE
                            / f"{algoritmo}_{semilla}.json"
                        )

                        if not archivo_base.exists():

                            raise FileNotFoundError(
                                archivo_base
                            )

                        resultado = cargar_json(
                            archivo_base
                        )

                        tiempo_ejecucion = float(
                            resultado[
                                "tiempo_ejecucion_segundos"
                            ]
                        )

                        evaluaciones = int(
                            resultado["evaluaciones"]
                        )

                        origen = "escenario_base"

                    else:

                        inicio = time.perf_counter()

                        resultado = ejecutar_algoritmo(
                            algoritmo,
                            matriz_costos,
                            semilla
                        )

                        tiempo_ejecucion = (
                            time.perf_counter() - inicio
                        )

                        evaluaciones = int(
                            resultado[
                                "evaluaciones_funcion"
                            ]
                        )

                        origen = "nueva_ejecucion"

                    ruta = np.asarray(
                        resultado["mejor_ruta"],
                        dtype=int
                    )

                    if not validar_ruta(ruta):

                        raise ValueError(
                            "Ruta invalida"
                        )

                    if evaluaciones != PRESUPUESTO_MAXIMO:

                        raise ValueError(
                            "Presupuesto incorrecto"
                        )

                    costo = float(
                        evaluar_ruta(
                            ruta,
                            matriz_costos
                        )
                    )

                    if not np.isclose(
                        costo,
                        resultado["mejor_costo"]
                    ):

                        raise ValueError(
                            "Costo inconsistente"
                        )

                    desglose = desglosar_ruta(
                        ruta,
                        distancias,
                        tiempos,
                        peajes,
                        valor_hora=valor_hora
                    )

                    registro = {
                        "valor_hora_eur": valor_hora,
                        "algoritmo": algoritmo,
                        "semilla": semilla,
                        "mejor_costo": costo,
                        "evaluaciones": evaluaciones,
                        "tiempo_ejecucion_segundos":
                            tiempo_ejecucion,
                        "mejor_ruta": ruta.tolist(),
                        "ciudades_ruta":
                            obtener_nombres_ruta(ruta),
                        "origen_resultado": origen,
                        **desglose
                    }

                    guardar_json(
                        ruta_archivo,
                        registro
                    )

                # Verificar tambien resultados recuperados.

                ruta = np.asarray(
                    registro["mejor_ruta"],
                    dtype=int
                )

                if not validar_ruta(ruta):
                    raise ValueError("Ruta invalida")

                if registro["evaluaciones"] != PRESUPUESTO_MAXIMO:
                    raise ValueError("Presupuesto incorrecto")

                if not np.isclose(
                    evaluar_ruta(ruta, matriz_costos),
                    registro["mejor_costo"]
                ):
                    raise ValueError(
                        "Resultado guardado incompatible "
                        "con la matriz actual"
                    )

                if (
                    registro["valor_hora_eur"] != valor_hora
                    or registro["algoritmo"] != algoritmo
                    or registro["semilla"] != semilla
                ):
                    raise ValueError(
                        "Configuracion incompatible"
                    )

                registros.append(registro)

                print(
                    f"[{contador}/{total}] "
                    f"{algoritmo:10s} | "
                    f"Semilla {semilla:2d} | "
                    f"Costo: "
                    f"{registro['mejor_costo']:.2f} EUR | "
                    f"{origen}"
                )

    df = pd.DataFrame(registros)

    df.to_csv(
        RUTA_RESULTADOS
        / "resultados_sensibilidad.csv",
        index=False
    )

    resumen = (
        df.groupby(
            ["valor_hora_eur", "algoritmo"]
        )
        .agg(
            ejecuciones=("mejor_costo", "size"),
            costo_promedio=("mejor_costo", "mean"),
            desviacion_estandar=("mejor_costo", "std"),
            mediana=("mejor_costo", "median"),
            mejor_costo=("mejor_costo", "min"),
            peor_costo=("mejor_costo", "max"),
            distancia_promedio_km=(
                "distancia_total_km", "mean"
            ),
            tiempo_promedio_horas=(
                "tiempo_total_horas", "mean"
            ),
            combustible_promedio_l=(
                "litros_consumidos", "mean"
            ),
            costo_combustible_promedio=(
                "costo_combustible_eur", "mean"
            ),
            costo_tiempo_promedio=(
                "costo_tiempo_eur", "mean"
            ),
            costo_peajes_promedio=(
                "costo_peajes_eur", "mean"
            ),
            tiempo_computacional_promedio=(
                "tiempo_ejecucion_segundos", "mean"
            )
        )
        .reset_index()
    )

    resumen.to_csv(
        RUTA_RESULTADOS
        / "resumen_sensibilidad.csv",
        index=False
    )

    mejores_indices = df.groupby(
        ["valor_hora_eur", "algoritmo"]
    )["mejor_costo"].idxmin()

    mejores = df.loc[mejores_indices]

    mejores.to_csv(
        RUTA_RESULTADOS
        / "mejores_rutas_sensibilidad.csv",
        index=False
    )

    guardar_json(
        RUTA_RESULTADOS
        / "mejores_rutas_sensibilidad.json",
        mejores.to_dict(orient="records")
    )

    tiempo_total = (
        time.perf_counter() - inicio_general
    )

    print("\n" + "=" * 60)
    print("ANALISIS DE SENSIBILIDAD COMPLETADO")
    print("=" * 60)

    print(f"Resultados: {len(df)}")
    print(f"Configuraciones: {len(resumen)}")
    print(f"Tiempo total: {tiempo_total:.2f} segundos")

    print("\nRESUMEN ESTADISTICO")

    print(
        resumen[
            [
                "valor_hora_eur",
                "algoritmo",
                "costo_promedio",
                "distancia_promedio_km",
                "tiempo_promedio_horas"
            ]
        ].to_string(index=False)
    )


if __name__ == "__main__":

    ejecutar_sensibilidad()
