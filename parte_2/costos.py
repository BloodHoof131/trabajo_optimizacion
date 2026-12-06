
import numpy as np
import pandas as pd

from parte_2.ciudades import (
    CIUDADES,
    INDICE_INICIAL
)

from parte_2.configuracion import (
    VEHICULO,
    COMBUSTIBLE,
    VALOR_HORA_BASE
)

from parte_2.obtener_datos import RUTA_DATOS


N = len(CIUDADES)



def cargar_matriz(nombre_archivo):

    ruta = RUTA_DATOS / nombre_archivo

    matriz = pd.read_csv(
        ruta,
        index_col=0
    )

    if not matriz.index.is_unique:
        raise ValueError("Indices duplicados")

    if not matriz.columns.is_unique:
        raise ValueError("Columnas duplicadas")

    if set(matriz.index) != set(CIUDADES):
        raise ValueError("Ciudades de origen incorrectas")

    if set(matriz.columns) != set(CIUDADES):
        raise ValueError("Ciudades de destino incorrectas")

    matriz = matriz.loc[
        CIUDADES,
        CIUDADES
    ].to_numpy(dtype=float)

    if matriz.shape != (47, 47):
        raise ValueError("Dimension incorrecta")

    if not np.isfinite(matriz).all():
        raise ValueError("Valores no finitos")

    if np.any(matriz < 0):
        raise ValueError("Valores negativos")

    if not np.allclose(np.diag(matriz), 0):
        raise ValueError("Diagonal diferente de cero")

    return matriz




def cargar_datos(modo_prueba=False):

    if modo_prueba:

        distancias = cargar_matriz(
            "distancias_km.csv"
        )

        tiempos = cargar_matriz(
            "tiempos_horas.csv"
        )

        peajes = np.zeros_like(distancias)

        print(
            "ADVERTENCIA: escenario preliminar "
            "OSRM sin peajes."
        )

    else:

        distancias = cargar_matriz(
            "trayectos_locales/distancias_km.csv"
        )

        tiempos = cargar_matriz(
            "trayectos_locales/"
            "tiempos_horas_calibrados.csv"
        )

        peajes = cargar_matriz(
            "peajes_eur.csv"
        )

        print(
            "Escenario: red vial local, "
            "tiempos calibrados y peajes estimados."
        )

    return distancias, tiempos, peajes



def construir_matriz_costos(
    distancias,
    tiempos,
    peajes,
    valor_hora=VALOR_HORA_BASE,
    consumo=None,
    precio_combustible=None
):

    if consumo is None:

        consumo = VEHICULO[
            "consumo_l_100km"
        ]

    if precio_combustible is None:

        precio_combustible = COMBUSTIBLE[
            "precio_eur_litro"
        ]

    parametros = [
        valor_hora,
        consumo,
        precio_combustible
    ]

    if not np.all(np.isfinite(parametros)):
        raise ValueError("Parametros no finitos")

    if any(p < 0 for p in parametros):
        raise ValueError("Parametros negativos")

    for matriz in [
        distancias,
        tiempos,
        peajes
    ]:

        if matriz.shape != (N, N):
            raise ValueError("Dimension incorrecta")

        if not np.all(np.isfinite(matriz)):
            raise ValueError("Matriz no finita")

        if np.any(matriz < 0):
            raise ValueError("Costes negativos")

    costo_combustible = (
        distancias
        * consumo
        / 100
        * precio_combustible
    )

    costo_tiempo = tiempos * valor_hora

    matriz_costos = (
        costo_combustible
        + costo_tiempo
        + peajes
    )

    np.fill_diagonal(
        matriz_costos,
        0
    )

    return matriz_costos


def validar_ruta(ruta):

    ruta = np.asarray(ruta)

    if ruta.shape != (N,):
        return False

    if not np.issubdtype(
        ruta.dtype,
        np.integer
    ):
        return False

    if set(ruta.tolist()) != set(range(N)):
        return False

    if ruta[0] != INDICE_INICIAL:
        return False

    return True


def evaluar_ruta(ruta, matriz_costos):

    ruta = np.asarray(ruta)

    siguientes = np.roll(
        ruta,
        -1
    )

    return float(
        matriz_costos[
            ruta,
            siguientes
        ].sum()
    )


def generar_ruta_aleatoria(semilla=None):

    rng = np.random.default_rng(
        semilla
    )

    restantes = np.array([
        i for i in range(N)
        if i != INDICE_INICIAL
    ])

    rng.shuffle(restantes)

    ruta = np.concatenate([
        [INDICE_INICIAL],
        restantes
    ])

    return ruta


def desglosar_ruta(
    ruta,
    distancias,
    tiempos,
    peajes,
    valor_hora=VALOR_HORA_BASE
):

    if not validar_ruta(ruta):

        raise ValueError(
            "La ruta no es valida"
        )

    ruta = np.asarray(ruta)

    siguientes = np.roll(
        ruta,
        -1
    )

    distancia_total = float(
        distancias[
            ruta,
            siguientes
        ].sum()
    )

    tiempo_total = float(
        tiempos[
            ruta,
            siguientes
        ].sum()
    )

    peajes_totales = float(
        peajes[
            ruta,
            siguientes
        ].sum()
    )

    litros_consumidos = (
        distancia_total
        * VEHICULO["consumo_l_100km"]
        / 100
    )

    costo_combustible = (
        litros_consumidos
        * COMBUSTIBLE["precio_eur_litro"]
    )

    costo_tiempo = (
        tiempo_total
        * valor_hora
    )

    costo_total = (
        costo_combustible
        + costo_tiempo
        + peajes_totales
    )

    return {
        "distancia_total_km": distancia_total,
        "tiempo_total_horas": tiempo_total,
        "litros_consumidos": litros_consumidos,
        "costo_combustible_eur": costo_combustible,
        "costo_tiempo_eur": costo_tiempo,
        "costo_peajes_eur": peajes_totales,
        "costo_total_eur": costo_total
    }


def obtener_nombres_ruta(ruta):

    nombres = [
        CIUDADES[i]
        for i in ruta
    ]

    return nombres + [nombres[0]]
