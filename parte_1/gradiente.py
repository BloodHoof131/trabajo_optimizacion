
import numpy as np


def descenso_gradiente(
    funcion,
    gradiente,
    dimension,
    limites,
    tasa_aprendizaje=0.001,
    tolerancia=1e-6,
    max_iteraciones=10000,
    semilla=None,
    punto_inicial=None
):
    rng = np.random.default_rng(semilla)

    if punto_inicial is None:
        x = rng.uniform(limites[0], limites[1], dimension)
    else:
        x = np.asarray(punto_inicial, dtype=float).copy()

        if x.shape != (dimension,):
            raise ValueError("Dimension incorrecta del punto inicial")

    valor_actual = funcion(x)
    evaluaciones_funcion = 1
    evaluaciones_gradiente = 0

    historial = [x.copy()]
    convergio = False

    for iteracion in range(max_iteraciones):

        grad = gradiente(x)
        evaluaciones_gradiente += 1

        norma_gradiente = np.linalg.norm(grad)

        if not np.isfinite(norma_gradiente):
            break

        if norma_gradiente <= tolerancia:
            convergio = True
            break

        # Busqueda de paso mediante backtracking
        alpha = tasa_aprendizaje
        factor_reduccion = 0.5
        constante_armijo = 1e-4

        paso_aceptado = False

        for intento in range(50):

            nuevo_x = x - alpha * grad
            nuevo_valor = funcion(nuevo_x)
            evaluaciones_funcion += 1

            condicion = (
                np.isfinite(nuevo_valor)
                and nuevo_valor <= valor_actual
                - constante_armijo * alpha * norma_gradiente**2
            )

            if condicion:
                paso_aceptado = True
                break

            alpha *= factor_reduccion

        if not paso_aceptado:
            break

        x = nuevo_x
        valor_actual = nuevo_valor
        historial.append(x.copy())

    return {
        "mejor_posicion": x,
        "mejor_valor": valor_actual,
        "historial": np.array(historial),
        "evaluaciones_funcion": evaluaciones_funcion,
        "evaluaciones_gradiente": evaluaciones_gradiente,
        "iteraciones": len(historial) - 1,
        "convergio": convergio
    }
