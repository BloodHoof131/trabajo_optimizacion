
import numpy as np

from parte_1.configuracion import UMBRAL_EXITO


def costo_equivalente(
    evaluaciones_funcion,
    evaluaciones_gradiente,
    dimension
):
    return (
        evaluaciones_funcion
        + 2 * dimension * evaluaciones_gradiente
    )


def calcular_error(valor_obtenido, valor_optimo=0.0):

    return abs(valor_obtenido - valor_optimo)


def es_exitoso(
    valor_obtenido,
    valor_optimo=0.0,
    umbral=UMBRAL_EXITO
):
    if not np.isfinite(valor_obtenido):
        return False

    error = calcular_error(
        valor_obtenido,
        valor_optimo
    )

    return error <= umbral
