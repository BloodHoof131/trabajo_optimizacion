
import numpy as np


def algoritmo_genetico(
    funcion,
    dimension,
    limites,
    tamano_poblacion=50,
    max_generaciones=200,
    prob_cruzamiento=0.9,
    prob_mutacion=0.1,
    sigma_mutacion=0.1,
    tamano_torneo=3,
    tolerancia=1e-6,
    semilla=None,
    presupuesto_maximo=10000
):
    rng = np.random.default_rng(semilla)

    inferior, superior = limites
    if presupuesto_maximo < tamano_poblacion:
        raise ValueError("Presupuesto insuficiente")

    # Generar poblacion inicial
    poblacion = rng.uniform(
        inferior,
        superior,
        size=(tamano_poblacion, dimension)
    )

    valores = np.array([
        funcion(individuo)
        for individuo in poblacion
    ])

    evaluaciones_funcion = tamano_poblacion

    # Identificar mejor individuo inicial
    indice_mejor = np.argmin(valores)

    mejor_posicion = poblacion[indice_mejor].copy()
    mejor_valor = float(valores[indice_mejor])

    historial = [mejor_posicion.copy()]
    historial_valores = [mejor_valor]

    convergio = mejor_valor <= tolerancia

    # Seleccion por torneo
    def seleccion_torneo():
        indices = rng.choice(
            tamano_poblacion,
            size=tamano_torneo,
            replace=False
        )

        ganador = indices[np.argmin(valores[indices])]

        return poblacion[ganador].copy()

    for generacion in range(max_generaciones):
        if convergio:
                break
        if (
                evaluaciones_funcion + tamano_poblacion - 1
                > presupuesto_maximo
            ):
            break

        # Elitismo: conservar el mejor individuo
        nueva_poblacion = [mejor_posicion.copy()]
        nuevos_valores = [mejor_valor]

        while len(nueva_poblacion) < tamano_poblacion:

            padre1 = seleccion_torneo()
            padre2 = seleccion_torneo()

            # Cruzamiento aritmetico
            if rng.random() < prob_cruzamiento:

                alpha = rng.random()

                hijo = (
                    alpha * padre1
                    + (1 - alpha) * padre2
                )

            else:
                hijo = padre1.copy()

            # Mutacion gaussiana
            for i in range(dimension):

                if rng.random() < prob_mutacion:

                    hijo[i] += rng.normal(
                        0,
                        sigma_mutacion
                    )

            # Respetar los limites del dominio
            hijo = np.clip(
                hijo,
                inferior,
                superior
            )

            valor_hijo = funcion(hijo)
            evaluaciones_funcion += 1

            nueva_poblacion.append(hijo)
            nuevos_valores.append(valor_hijo)

        poblacion = np.array(nueva_poblacion)
        valores = np.array(nuevos_valores)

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

        if mejor_valor <= tolerancia:
            convergio = True

    return {
        "mejor_posicion": mejor_posicion,
        "mejor_valor": mejor_valor,
        "historial": np.array(historial),
        "historial_valores": np.array(historial_valores),
        "evaluaciones_funcion": evaluaciones_funcion,
        "evaluaciones_gradiente": 0,
        "iteraciones": len(historial) - 1,
        "convergio": convergio,
        "costo_equivalente": evaluaciones_funcion,
    }
