
import numpy as np

from parte_2.ciudades import (
    CIUDADES,
    INDICE_INICIAL
)

from parte_2.costos import (
    evaluar_ruta,
    validar_ruta
)


def inicializar_poblacion(
    tamano_poblacion,
    rng
):

    restantes = np.array([
        i for i in range(len(CIUDADES))
        if i != INDICE_INICIAL
    ])

    poblacion = []

    for _ in range(tamano_poblacion):

        ruta = np.concatenate([
            [INDICE_INICIAL],
            rng.permutation(restantes)
        ])

        poblacion.append(ruta)

    return np.array(poblacion)


def seleccion_torneo(
    poblacion,
    costos,
    tamano_torneo,
    rng
):

    candidatos = rng.choice(
        len(poblacion),
        size=tamano_torneo,
        replace=False
    )

    ganador = candidatos[
        np.argmin(costos[candidatos])
    ]

    return poblacion[ganador].copy()


def cruzamiento_ox(
    padre1,
    padre2,
    rng
):

    n = len(padre1)

    inicio, fin = sorted(
        rng.choice(
            np.arange(1, n),
            size=2,
            replace=False
        )
    )

    hijo = np.full(
        n,
        -1,
        dtype=int
    )

    hijo[0] = INDICE_INICIAL

    hijo[inicio:fin + 1] = (
        padre1[inicio:fin + 1]
    )

    utilizados = set(
        hijo[hijo != -1]
    )

    posiciones = (
        list(range(fin + 1, n))
        + list(range(1, inicio))
    )

    orden_padre2 = np.concatenate([
        padre2[fin + 1:],
        padre2[1:fin + 1]
    ])

    genes_disponibles = [
        gen for gen in orden_padre2
        if gen not in utilizados
    ]

    for posicion, gen in zip(
        posiciones,
        genes_disponibles
    ):

        hijo[posicion] = gen

    return hijo


def mutacion_inversion(
    ruta,
    rng
):

    ruta = ruta.copy()

    inicio, fin = sorted(
        rng.choice(
            np.arange(1, len(ruta)),
            size=2,
            replace=False
        )
    )

    ruta[inicio:fin + 1] = (
        ruta[inicio:fin + 1][::-1]
    )

    return ruta


def algoritmo_genetico_tsp(
    matriz_costos,
    tamano_poblacion=100,
    prob_cruzamiento=0.9,
    prob_mutacion=0.2,
    tamano_torneo=5,
    presupuesto_maximo=50000,
    semilla=None
):

    if tamano_poblacion < 2:

        raise ValueError(
            "La poblacion debe tener al menos 2 individuos"
        )

    if not 1 <= tamano_torneo <= tamano_poblacion:

        raise ValueError(
            "Tamano de torneo incorrecto"
        )

    if presupuesto_maximo < tamano_poblacion:

        raise ValueError(
            "Presupuesto insuficiente"
        )

    if not 0 <= prob_cruzamiento <= 1:

        raise ValueError(
            "Probabilidad de cruzamiento incorrecta"
        )

    if not 0 <= prob_mutacion <= 1:

        raise ValueError(
            "Probabilidad de mutacion incorrecta"
        )

    rng = np.random.default_rng(semilla)

    poblacion = inicializar_poblacion(
        tamano_poblacion,
        rng
    )

    costos = np.array([
        evaluar_ruta(ruta, matriz_costos)
        for ruta in poblacion
    ])

    evaluaciones = tamano_poblacion

    indice_mejor = np.argmin(costos)

    mejor_ruta = poblacion[
        indice_mejor
    ].copy()

    mejor_costo = float(
        costos[indice_mejor]
    )

    # Inicializacion de los historiales.
    historial_costos = [mejor_costo]

    historial_rutas = [mejor_ruta.copy()]

    historial_evaluaciones = [
        evaluaciones
    ]

    generaciones = 0

    while evaluaciones < presupuesto_maximo:

        indice_elite = np.argmin(costos)

        nueva_poblacion = [
            poblacion[indice_elite].copy()
        ]

        nuevos_costos = [
            float(costos[indice_elite])
        ]

        while (
            len(nueva_poblacion)
            < tamano_poblacion
            and evaluaciones
            < presupuesto_maximo
        ):

            padre1 = seleccion_torneo(
                poblacion,
                costos,
                tamano_torneo,
                rng
            )

            padre2 = seleccion_torneo(
                poblacion,
                costos,
                tamano_torneo,
                rng
            )

            if rng.random() < prob_cruzamiento:

                hijo = cruzamiento_ox(
                    padre1,
                    padre2,
                    rng
                )

            else:

                hijo = padre1.copy()

            if rng.random() < prob_mutacion:

                hijo = mutacion_inversion(
                    hijo,
                    rng
                )

            if not validar_ruta(hijo):

                raise RuntimeError(
                    "Se genero una ruta invalida"
                )

            costo_hijo = evaluar_ruta(
                hijo,
                matriz_costos
            )

            evaluaciones += 1

            nueva_poblacion.append(hijo)

            nuevos_costos.append(
                costo_hijo
            )

            if costo_hijo < mejor_costo:

                mejor_costo = costo_hijo

                mejor_ruta = hijo.copy()

        poblacion = np.array(
            nueva_poblacion
        )

        costos = np.array(
            nuevos_costos
        )

        generaciones += 1

        # Registrar la evolucion de la mejor solucion.
        historial_rutas.append(
            mejor_ruta.copy()
        )

        historial_costos.append(
            mejor_costo
        )

        historial_evaluaciones.append(
            evaluaciones
        )

    # Verificar la consistencia de los historiales.
    assert (
        len(historial_rutas)
        == len(historial_costos)
        == len(historial_evaluaciones)
    ), "Los historiales tienen longitudes diferentes"

    return {
        "mejor_ruta": mejor_ruta,
        "mejor_costo": mejor_costo,
        "historial_costos": historial_costos,
        "historial_evaluaciones": historial_evaluaciones,
        "historial_rutas": historial_rutas,
        "evaluaciones_funcion": evaluaciones,
        "generaciones": generaciones
    }
