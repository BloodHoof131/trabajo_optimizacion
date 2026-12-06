
import numpy as np

from parte_2.ciudades import (
    CIUDADES,
    INDICE_INICIAL
)

from parte_2.costos import (
    evaluar_ruta,
    validar_ruta
)


def construir_ruta(
    feromonas,
    heuristica,
    alpha,
    beta,
    rng
):

    n = len(CIUDADES)

    ruta = np.empty(
        n,
        dtype=int
    )

    ruta[0] = INDICE_INICIAL

    disponibles = np.ones(
        n,
        dtype=bool
    )

    disponibles[INDICE_INICIAL] = False

    for posicion in range(1, n):

        actual = ruta[posicion - 1]

        candidatos = np.flatnonzero(
            disponibles
        )

        pesos = (
            feromonas[actual, candidatos] ** alpha
            * heuristica[actual, candidatos] ** beta
        )

        suma_pesos = pesos.sum()

        if (
            not np.isfinite(suma_pesos)
            or suma_pesos <= 0
        ):

            siguiente = rng.choice(
                candidatos
            )

        else:

            probabilidades = (
                pesos / suma_pesos
            )

            siguiente = rng.choice(
                candidatos,
                p=probabilidades
            )

        ruta[posicion] = siguiente

        disponibles[siguiente] = False

    return ruta


def construir_rutas_vectorizadas(
    feromonas,
    heuristica,
    alpha,
    beta,
    numero_hormigas,
    rng
):

    n = len(CIUDADES)

    rutas = np.empty(
        (numero_hormigas, n),
        dtype=int
    )

    rutas[:, 0] = INDICE_INICIAL

    disponibles = np.ones(
        (numero_hormigas, n),
        dtype=bool
    )

    disponibles[:, INDICE_INICIAL] = False

    filas = np.arange(
        numero_hormigas
    )

    pesos_base = (
        feromonas ** alpha
        * heuristica ** beta
    )

    for posicion in range(1, n):

        actuales = rutas[:, posicion - 1]

        pesos = np.where(
            disponibles,
            pesos_base[actuales],
            0.0
        )

        sumas = pesos.sum(axis=1)

        invalidas = (
            ~np.isfinite(sumas)
            | (sumas <= 0)
        )

        if np.any(invalidas):

            pesos[invalidas] = (
                disponibles[invalidas]
                .astype(float)
            )

        acumuladas = np.cumsum(
            pesos,
            axis=1
        )

        totales = acumuladas[:, -1]

        aleatorios = (
            rng.random(numero_hormigas)
            * totales
        )

        aleatorios = np.minimum(
            aleatorios,
            np.nextafter(totales, 0.0)
        )

        siguientes = np.sum(
            acumuladas <= aleatorios[:, None],
            axis=1
        )

        if not np.all(
            disponibles[filas, siguientes]
        ):

            raise RuntimeError(
                "Se selecciono una ciudad visitada"
            )

        rutas[:, posicion] = siguientes

        disponibles[
            filas,
            siguientes
        ] = False

    return rutas


def actualizar_feromonas(
    feromonas,
    rutas,
    costos,
    rho,
    Q
):

    # Evaporacion.
    feromonas *= (1 - rho)

    # Deposito de cada hormiga.
    for ruta, costo in zip(
        rutas,
        costos
    ):

        deposito = Q / max(
            costo,
            1e-12
        )

        siguientes = np.roll(
            ruta,
            -1
        )

        # Actualizacion dirigida.
        feromonas[
            ruta,
            siguientes
        ] += deposito

    # Evitar valores numericamente extremos.
    np.clip(
        feromonas,
        1e-12,
        1e12,
        out=feromonas
    )

    np.fill_diagonal(
        feromonas,
        0
    )


def colonia_hormigas_tsp(
    matriz_costos,
    numero_hormigas=50,
    alpha=1.0,
    beta=3.0,
    rho=0.2,
    Q=100.0,
    presupuesto_maximo=50000,
    semilla=None
):

    n = len(CIUDADES)

    matriz_costos = np.asarray(
        matriz_costos,
        dtype=float
    )

    if matriz_costos.shape != (n, n):

        raise ValueError(
            "Dimension incorrecta"
        )

    if not np.all(
        np.isfinite(matriz_costos)
    ):

        raise ValueError(
            "Costos no finitos"
        )

    if np.any(matriz_costos < 0):

        raise ValueError(
            "Costos negativos"
        )

    if numero_hormigas < 1:

        raise ValueError(
            "Numero de hormigas incorrecto"
        )

    if presupuesto_maximo < 1:

        raise ValueError(
            "Presupuesto insuficiente"
        )

    if not 0 < rho < 1:

        raise ValueError(
            "Evaporacion incorrecta"
        )

    if alpha < 0 or beta < 0 or Q <= 0:

        raise ValueError(
            "Parametros incorrectos"
        )

    rng = np.random.default_rng(
        semilla
    )

    feromonas = np.ones(
        (n, n),
        dtype=float
    )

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

    mejor_ruta = None

    mejor_costo = np.inf

    # Inicializacion de los historiales.
    historial_costos = []

    historial_rutas = []

    historial_evaluaciones = []

    evaluaciones = 0

    iteraciones = 0

    while evaluaciones < presupuesto_maximo:

        hormigas_actuales = min(
            numero_hormigas,
            presupuesto_maximo - evaluaciones
        )

        rutas = construir_rutas_vectorizadas(
            feromonas,
            heuristica,
            alpha,
            beta,
            hormigas_actuales,
            rng
        )

        siguientes = np.roll(
            rutas,
            -1,
            axis=1
        )

        costos = matriz_costos[
            rutas,
            siguientes
        ].sum(axis=1)

        evaluaciones += len(rutas)

        indice_mejor = np.argmin(costos)

        costo_actual = float(
            costos[indice_mejor]
        )

        if costo_actual < mejor_costo:

            mejor_costo = costo_actual

            mejor_ruta = rutas[
                indice_mejor
            ].copy()

            if not validar_ruta(mejor_ruta):

                raise RuntimeError(
                    "Se genero una ruta invalida"
                )

        actualizar_feromonas(
            feromonas,
            rutas,
            costos,
            rho,
            Q
        )

        iteraciones += 1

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
        "iteraciones": iteraciones
    }
