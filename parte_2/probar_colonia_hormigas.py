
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

from parte_2.colonia_hormigas import (
    colonia_hormigas_tsp,
    construir_ruta,
    construir_rutas_vectorizadas,
    actualizar_feromonas
)

from parte_2.configuracion import (
    PARAMETROS_ACO,
    PRESUPUESTO_MAXIMO,
    VALOR_HORA_BASE
)


def verificar_operadores(matriz_costos):

    rng = np.random.default_rng(42)

    n = len(matriz_costos)

    feromonas = np.ones((n, n))

    np.fill_diagonal(
        feromonas,
        0
    )

    heuristica = (
        1.0 / np.maximum(
            matriz_costos,
            1e-12
        )
    )

    np.fill_diagonal(
        heuristica,
        0
    )

    for _ in range(1000):

        ruta = construir_ruta(
            feromonas,
            heuristica,
            alpha=1.0,
            beta=3.0,
            rng=rng
        )

        assert validar_ruta(ruta)

    print(
        "1000 pruebas de construccion "
        "de rutas exitosas."
    )

    
    for _ in range(20):

        rutas = construir_rutas_vectorizadas(
            feromonas,
            heuristica,
            alpha=1.0,
            beta=3.0,
            numero_hormigas=50,
            rng=rng
        )

        assert rutas.shape == (50, n)

        for ruta_vectorizada in rutas:

            assert validar_ruta(
                ruta_vectorizada
            )

        costos_vectorizados = matriz_costos[
            rutas,
            np.roll(rutas, -1, axis=1)
        ].sum(axis=1)

        costos_individuales = np.array([
            evaluar_ruta(r, matriz_costos)
            for r in rutas
        ])

        assert np.allclose(
            costos_vectorizados,
            costos_individuales
        )

    print(
        "1000 pruebas de rutas vectorizadas exitosas."
    )

    ruta = generar_ruta_aleatoria(
        semilla=42
    )

    costo = evaluar_ruta(
        ruta,
        matriz_costos
    )

    actualizar_feromonas(
        feromonas,
        [ruta],
        [costo],
        rho=0.2,
        Q=100.0
    )

    i = ruta[0]
    j = ruta[1]

    assert feromonas[i, j] > feromonas[j, i]

    assert np.isclose(
        feromonas[i, j],
        0.8 + 100.0 / costo
    )

    assert np.isclose(
        feromonas[j, i],
        0.8
    )

    assert np.allclose(
        np.diag(feromonas),
        0
    )

    print(
        "Actualizacion dirigida de "
        "feromonas verificada."
    )


def main():

    distancias, tiempos, peajes = cargar_datos(
        modo_prueba=True
    )

    matriz_costos = construir_matriz_costos(
        distancias,
        tiempos,
        peajes,
        valor_hora=VALOR_HORA_BASE
    )

    verificar_operadores(
        matriz_costos
    )

    ruta_aleatoria = generar_ruta_aleatoria(
        semilla=42
    )

    costo_aleatorio = evaluar_ruta(
        ruta_aleatoria,
        matriz_costos
    )

    print(
        "\nEjecutando colonia de hormigas vectorizada..."
    )

    inicio = time.perf_counter()

    resultado = colonia_hormigas_tsp(
        matriz_costos,
        presupuesto_maximo=PRESUPUESTO_MAXIMO,
        semilla=42,
        **PARAMETROS_ACO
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
    print("RESULTADOS DE COLONIA DE HORMIGAS")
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
        "Iteraciones:",
        resultado["iteraciones"]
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
