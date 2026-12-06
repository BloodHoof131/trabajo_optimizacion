
import time
import numpy as np

from parte_2.costos import (
    cargar_datos,
    construir_matriz_costos,
    generar_ruta_aleatoria,
    evaluar_ruta,
    validar_ruta,
    desglosar_ruta,
    obtener_nombres_ruta
)

from parte_2.genetico_tsp import (
    algoritmo_genetico_tsp,
    cruzamiento_ox,
    mutacion_inversion
)

from parte_2.configuracion import (
    PARAMETROS_GENETICO,
    PRESUPUESTO_MAXIMO,
    VALOR_HORA_BASE
)


def verificar_operadores():

    rng = np.random.default_rng(42)

    for i in range(1000):

        padre1 = generar_ruta_aleatoria(
            semilla=i
        )

        padre2 = generar_ruta_aleatoria(
            semilla=i + 1000
        )

        hijo = cruzamiento_ox(
            padre1,
            padre2,
            rng
        )

        assert validar_ruta(hijo)

        mutado = mutacion_inversion(
            hijo,
            rng
        )

        assert validar_ruta(mutado)

    print(
        "1000 pruebas de cruzamiento "
        "y mutacion exitosas."
    )


def main():

    verificar_operadores()

    distancias, tiempos, peajes = cargar_datos(
        modo_prueba=True
    )

    matriz_costos = construir_matriz_costos(
        distancias,
        tiempos,
        peajes,
        valor_hora=VALOR_HORA_BASE
    )

    ruta_aleatoria = generar_ruta_aleatoria(
        semilla=42
    )

    costo_aleatorio = evaluar_ruta(
        ruta_aleatoria,
        matriz_costos
    )

    print("\nEjecutando algoritmo genetico...")

    inicio = time.perf_counter()

    resultado = algoritmo_genetico_tsp(
        matriz_costos,
        presupuesto_maximo=PRESUPUESTO_MAXIMO,
        semilla=42,
        **PARAMETROS_GENETICO
    )

    tiempo_ejecucion = (
        time.perf_counter() - inicio
    )

    mejor_ruta = resultado["mejor_ruta"]

    mejor_costo = resultado["mejor_costo"]

    assert validar_ruta(mejor_ruta)

    assert resultado[
        "evaluaciones_funcion"
    ] == PRESUPUESTO_MAXIMO

    assert np.isclose(
        mejor_costo,
        evaluar_ruta(
            mejor_ruta,
            matriz_costos
        )
    )

    assert np.all(
        np.diff(
            resultado["historial_costos"]
        ) <= 1e-9
    )

    desglose = desglosar_ruta(
        mejor_ruta,
        distancias,
        tiempos,
        peajes,
        valor_hora=VALOR_HORA_BASE
    )

    assert np.isclose(
        mejor_costo,
        desglose["costo_total_eur"]
    )

    mejora = (
        (costo_aleatorio - mejor_costo)
        / costo_aleatorio
        * 100
    )

    print("\n" + "=" * 60)
    print("RESULTADOS DEL ALGORITMO GENETICO")
    print("=" * 60)

    print(
        f"Costo ruta aleatoria: "
        f"{costo_aleatorio:.2f} EUR"
    )

    print(
        f"Mejor costo encontrado: "
        f"{mejor_costo:.2f} EUR"
    )

    print(
        f"Reduccion del costo: "
        f"{mejora:.2f}%"
    )

    print(
        "Generaciones:",
        resultado["generaciones"]
    )

    print(
        "Evaluaciones:",
        resultado["evaluaciones_funcion"]
    )

    print(
        f"Tiempo de ejecucion: "
        f"{tiempo_ejecucion:.4f} segundos"
    )

    print(
        "Ruta valida:",
        validar_ruta(mejor_ruta)
    )

    print("\nDESGLOSE ECONOMICO")

    for clave, valor in desglose.items():

        print(
            f"{clave}: {valor:.2f}"
        )

    print("\nMEJOR RECORRIDO")

    print(
        " -> ".join(
            obtener_nombres_ruta(mejor_ruta)
        )
    )

    print("\nTodas las verificaciones exitosas.")


if __name__ == "__main__":
    main()
