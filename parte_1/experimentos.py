
import time
import json
from pathlib import Path

import numpy as np
import pandas as pd

from parte_1.funciones import (
    rosenbrock,
    gradiente_rosenbrock,
    rastrigin,
    gradiente_rastrigin,
    DOMINIOS
)

from parte_1.gradiente import descenso_gradiente
from parte_1.genetico import algoritmo_genetico
from parte_1.pso import optimizacion_pso
from parte_1.evolucion_diferencial import evolucion_diferencial

from parte_1.configuracion import (
    SEMILLAS,
    DIMENSIONES,
    FUNCIONES,
    ALGORITMOS,
    PRESUPUESTO_MAXIMO,
    TOLERANCIA,
    OPTIMOS,
    PARAMETROS_GRADIENTE,
    PARAMETROS_GENETICO,
    PARAMETROS_PSO,
    PARAMETROS_DE
)

from parte_1.metricas import (
    costo_equivalente,
    calcular_error,
    es_exitoso
)


DIRECTORIO_RESULTADOS = (
    Path(__file__).resolve().parent.parent
    / "resultados"
    / "parte_1"
)


FUNCIONES_DISPONIBLES = {
    "rosenbrock": {
        "funcion": rosenbrock,
        "gradiente": gradiente_rosenbrock
    },
    "rastrigin": {
        "funcion": rastrigin,
        "gradiente": gradiente_rastrigin
    }
}


def ejecutar_algoritmo(
    algoritmo,
    nombre_funcion,
    dimension,
    semilla
):
    datos = FUNCIONES_DISPONIBLES[nombre_funcion]

    parametros = {
        "funcion": datos["funcion"],
        "dimension": dimension,
        "limites": DOMINIOS[nombre_funcion],
        "semilla": semilla,
        "tolerancia": TOLERANCIA,
        "presupuesto_maximo": PRESUPUESTO_MAXIMO
    }

    if algoritmo == "gradiente":

        return descenso_gradiente(
            **parametros,
            gradiente=datos["gradiente"],
            max_iteraciones=PRESUPUESTO_MAXIMO,
            **PARAMETROS_GRADIENTE[nombre_funcion]
        )

    elif algoritmo == "genetico":

        return algoritmo_genetico(
            **parametros,
            max_generaciones=PRESUPUESTO_MAXIMO,
            **PARAMETROS_GENETICO
        )

    elif algoritmo == "pso":

        return optimizacion_pso(
            **parametros,
            max_iteraciones=PRESUPUESTO_MAXIMO,
            **PARAMETROS_PSO
        )

    elif algoritmo == "evolucion_diferencial":

        return evolucion_diferencial(
            **parametros,
            max_generaciones=PRESUPUESTO_MAXIMO,
            **PARAMETROS_DE
        )

    else:
        raise ValueError(
            f"Algoritmo desconocido: {algoritmo}"
        )


def ejecutar_experimentos():

    DIRECTORIO_RESULTADOS.mkdir(
        parents=True,
        exist_ok=True
    )

    registros = []

    total = (
        len(FUNCIONES)
        * len(DIMENSIONES)
        * len(ALGORITMOS)
        * len(SEMILLAS)
    )

    contador = 0

    inicio_total = time.perf_counter()

    for nombre_funcion in FUNCIONES:

        for dimension in DIMENSIONES:

            for algoritmo in ALGORITMOS:

                print("\n" + "=" * 60)
                print(
                    f"{nombre_funcion.upper()} | "
                    f"{dimension}D | {algoritmo.upper()}"
                )
                print("=" * 60)

                for semilla in SEMILLAS:

                    inicio = time.perf_counter()

                    resultado = ejecutar_algoritmo(
                        algoritmo,
                        nombre_funcion,
                        dimension,
                        semilla
                    )

                    tiempo = (
                        time.perf_counter() - inicio
                    )

                    valor = resultado["mejor_valor"]

                    nf = resultado[
                        "evaluaciones_funcion"
                    ]

                    ng = resultado[
                        "evaluaciones_gradiente"
                    ]

                    costo = costo_equivalente(
                        nf,
                        ng,
                        dimension
                    )

                    assert costo <= PRESUPUESTO_MAXIMO

                    assert costo == resultado[
                        "costo_equivalente"
                    ]

                    assert np.isfinite(valor), (
                        "Resultado no finito"
                    )

                    posicion = resultado["mejor_posicion"]

                    inferior, superior = DOMINIOS[
                        nombre_funcion
                    ]

                    assert np.all(np.isfinite(posicion))

                    assert np.all(
                        (posicion >= inferior)
                        & (posicion <= superior)
                    )

                    error = calcular_error(
                        valor,
                        OPTIMOS[nombre_funcion]
                    )

                    exito = es_exitoso(
                        valor,
                        OPTIMOS[nombre_funcion]
                    )

                    registro = {
                        "funcion": nombre_funcion,
                        "dimension": dimension,
                        "algoritmo": algoritmo,
                        "semilla": semilla,
                        "mejor_valor": valor,
                        "mejor_posicion": json.dumps(
                            posicion.tolist()
                        ),
                        "error": error,
                        "evaluaciones_funcion": nf,
                        "evaluaciones_gradiente": ng,
                        "costo_equivalente": costo,
                        "iteraciones": resultado["iteraciones"],
                        "tiempo_segundos": tiempo,
                        "convergio": resultado["convergio"],
                        "exito": exito
                    }

                    registros.append(registro)

                    contador += 1

                    print(
                        f"[{contador:03d}/{total}] "
                        f"Semilla: {semilla:02d} | "
                        f"Error: {error:.6e} | "
                        f"Costo: {costo:5d} | "
                        f"Exito: {exito}"
                    )

                # Guardar avance de cada configuracion
                pd.DataFrame(registros).to_csv(
                    DIRECTORIO_RESULTADOS
                    / "resultados_individuales.csv",
                    index=False
                )

    df = pd.DataFrame(registros)

    tiempo_total = (
        time.perf_counter() - inicio_total
    )

    print("\n" + "=" * 60)
    print("EXPERIMENTOS FINALIZADOS")
    print("=" * 60)

    print(f"Ejecuciones realizadas: {len(df)}")
    print(f"Tiempo total: {tiempo_total:.2f} segundos")

    return df


def generar_resumen_estadistico(df):

    resumen = df.groupby(
        ["funcion", "dimension", "algoritmo"]
    ).agg(
        ejecuciones=("error", "count"),
        media=("error", "mean"),
        desviacion_estandar=("error", "std"),
        mediana=("error", "median"),
        mejor=("error", "min"),
        peor=("error", "max"),
        tasa_exito=("exito", "mean"),
        media_evaluaciones_f=(
            "evaluaciones_funcion", "mean"
        ),
        media_evaluaciones_gradiente=(
            "evaluaciones_gradiente", "mean"
        ),
        media_costo_equivalente=(
            "costo_equivalente", "mean"
        ),
        tiempo_medio_segundos=(
            "tiempo_segundos", "mean"
        )
    ).reset_index()

    # Convertir tasa de exito a porcentaje
    resumen["tasa_exito"] *= 100

    resumen.to_csv(
        DIRECTORIO_RESULTADOS
        / "resumen_estadistico.csv",
        index=False
    )

    print("\nRESUMEN ESTADISTICO\n")

    print(
        resumen.to_string(
            index=False,
            float_format=lambda x: f"{x:.6e}"
        )
    )

    return resumen


if __name__ == "__main__":

    resultados = ejecutar_experimentos()

    generar_resumen_estadistico(resultados)

    print("\nArchivos guardados en:")
    print(DIRECTORIO_RESULTADOS)
