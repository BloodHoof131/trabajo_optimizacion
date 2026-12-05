
import numpy as np


def evolucion_diferencial(
    funcion,
    dimension,
    limites,
    tamano_poblacion=50,
    max_generaciones=200,
    F=0.8,
    CR=0.9,
    tolerancia=1e-6,
    semilla=None,
    presupuesto_maximo=10000
):
    rng = np.random.default_rng(semilla)

    inferior, superior = limites
    if presupuesto_maximo < tamano_poblacion:
        raise ValueError("Presupuesto insuficiente")

    if tamano_poblacion < 4:
        raise ValueError(
            "La poblacion debe tener al menos 4 individuos"
        )

    # Inicializar poblacion
    poblacion = rng.uniform(
        inferior,
        superior,
        size=(tamano_poblacion, dimension)
    )

    # Evaluar poblacion inicial
    valores = np.array([
        funcion(individuo)
        for individuo in poblacion
    ])

    evaluaciones_funcion = tamano_poblacion

    indice_mejor = np.argmin(valores)

    mejor_posicion = poblacion[indice_mejor].copy()
    mejor_valor = float(valores[indice_mejor])

    historial = [mejor_posicion.copy()]
    historial_valores = [mejor_valor]
    historial_poblacion = [poblacion.copy()]

    convergio = mejor_valor <= tolerancia

    for generacion in range(max_generaciones):
        if convergio:
                break
        if (
        evaluaciones_funcion + tamano_poblacion
        > presupuesto_maximo
    ):
            break

        nueva_poblacion = poblacion.copy()
        nuevos_valores = valores.copy()

        for i in range(tamano_poblacion):

            # Seleccionar tres individuos distintos
            indices_disponibles = np.delete(
                np.arange(tamano_poblacion),
                i
            )

            r1, r2, r3 = rng.choice(
                indices_disponibles,
                size=3,
                replace=False
            )

            # Mutacion diferencial
            mutante = (
                poblacion[r1]
                + F * (poblacion[r2] - poblacion[r3])
            )

            # Respetar limites del dominio
            mutante = np.clip(
                mutante,
                inferior,
                superior
            )

            # Cruzamiento binomial
            mascara = rng.random(dimension) < CR

            # Garantizar al menos una componente mutante
            j_rand = rng.integers(dimension)
            mascara[j_rand] = True

            candidato = np.where(
                mascara,
                mutante,
                poblacion[i]
            )

            # Evaluar candidato
            valor_candidato = funcion(candidato)
            evaluaciones_funcion += 1

            # Seleccion
            if valor_candidato <= valores[i]:

                nueva_poblacion[i] = candidato
                nuevos_valores[i] = valor_candidato

        # Actualizacion generacional
        poblacion = nueva_poblacion
        valores = nuevos_valores

        indice_mejor = np.argmin(valores)

        if valores[indice_mejor] < mejor_valor:

            mejor_posicion = poblacion[
                indice_mejor
            ].copy()

            mejor_valor = float(
                valores[indice_mejor]
            )

        historial.append(mejor_posicion.copy())
        historial_valores.append(mejor_valor)
        historial_poblacion.append(poblacion.copy())

        if mejor_valor <= tolerancia:
            convergio = True

    return {
        "mejor_posicion": mejor_posicion,
        "mejor_valor": mejor_valor,
        "historial": np.array(historial),
        "historial_valores": np.array(historial_valores),
        "historial_poblacion": np.array(historial_poblacion),
        "evaluaciones_funcion": evaluaciones_funcion,
        "evaluaciones_gradiente": 0,
        "iteraciones": len(historial) - 1,
        "convergio": convergio,
        "costo_equivalente": evaluaciones_funcion,
    }
