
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
    punto_inicial=None,
    presupuesto_maximo=10000
):
    rng = np.random.default_rng(semilla)

    inferior, superior = limites

    if presupuesto_maximo < 1:
        raise ValueError("Presupuesto insuficiente")

    if punto_inicial is None:
        x = rng.uniform(inferior, superior, dimension)
    else:
        x = np.asarray(punto_inicial, dtype=float).copy()

        if x.shape != (dimension,):
            raise ValueError("Dimension incorrecta")

        x = np.clip(x, inferior, superior)

    valor_actual = funcion(x)

    evaluaciones_funcion = 1
    evaluaciones_gradiente = 0

    historial = [x.copy()]
    historial_valores = [valor_actual]

    convergio = False

    def costo_actual():
        return (
            evaluaciones_funcion
            + 2 * dimension * evaluaciones_gradiente
        )

    for iteracion in range(max_iteraciones):

        # Verificar presupuesto antes de evaluar gradiente
        if costo_actual() + 2 * dimension > presupuesto_maximo:
            break

        grad = gradiente(x)
        evaluaciones_gradiente += 1

        if not np.all(np.isfinite(grad)):
            break

        # Gradiente proyectado
        grad_proyectado = x - np.clip(
            x - grad,
            inferior,
            superior
        )

        if np.linalg.norm(grad_proyectado) <= tolerancia:
            convergio = True
            break

        alpha = tasa_aprendizaje
        factor_reduccion = 0.5
        constante_armijo = 1e-4

        paso_aceptado = False

        for intento in range(50):

            # Verificar presupuesto antes de evaluar f
            if costo_actual() + 1 > presupuesto_maximo:
                break

            nuevo_x = np.clip(
                x - alpha * grad,
                inferior,
                superior
            )

            nuevo_valor = funcion(nuevo_x)
            evaluaciones_funcion += 1

            desplazamiento = nuevo_x - x

            condicion = (
                np.isfinite(nuevo_valor)
                and nuevo_valor <= valor_actual
                + constante_armijo
                * np.dot(grad, desplazamiento)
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
        historial_valores.append(valor_actual)

    return {
        "mejor_posicion": x,
        "mejor_valor": valor_actual,
        "historial": np.array(historial),
        "historial_valores": np.array(historial_valores),
        "evaluaciones_funcion": evaluaciones_funcion,
        "evaluaciones_gradiente": evaluaciones_gradiente,
        "costo_equivalente": costo_actual(),
        "iteraciones": len(historial) - 1,
        "convergio": convergio
    }
