
import numpy as np


def optimizacion_pso(
    funcion,
    dimension,
    limites,
    tamano_enjambre=50,
    max_iteraciones=200,
    w=0.729,
    c1=1.49445,
    c2=1.49445,
    tolerancia=1e-6,
    semilla=None,
    presupuesto_maximo=10000
):
    rng = np.random.default_rng(semilla)

    inferior, superior = limites
    amplitud = superior - inferior
    if presupuesto_maximo < tamano_enjambre:
        raise ValueError("Presupuesto insuficiente")

    # Inicializar posiciones
    posiciones = rng.uniform(
        inferior,
        superior,
        size=(tamano_enjambre, dimension)
    )

    # Limite de velocidad
    velocidad_maxima = 0.2 * amplitud

    # Inicializar velocidades
    velocidades = rng.uniform(
        -velocidad_maxima,
        velocidad_maxima,
        size=(tamano_enjambre, dimension)
    )

    # Evaluar las posiciones iniciales
    valores = np.array([
        funcion(particula)
        for particula in posiciones
    ])

    evaluaciones_funcion = tamano_enjambre

    # Mejores posiciones individuales
    mejores_individuales = posiciones.copy()
    valores_individuales = valores.copy()

    # Mejor posicion global
    indice_mejor = np.argmin(valores_individuales)

    mejor_posicion = mejores_individuales[
        indice_mejor
    ].copy()

    mejor_valor = float(
        valores_individuales[indice_mejor]
    )

    historial = [mejor_posicion.copy()]
    historial_valores = [mejor_valor]
    historial_enjambre = [posiciones.copy()]

    convergio = mejor_valor <= tolerancia

    for iteracion in range(max_iteraciones):
        if convergio:
                break
        if (
                evaluaciones_funcion + tamano_enjambre
                > presupuesto_maximo
            ):
                break

        r1 = rng.random(
            (tamano_enjambre, dimension)
        )

        r2 = rng.random(
            (tamano_enjambre, dimension)
        )

        # Componente de inercia
        inercia = w * velocidades

        # Componente cognitiva
        cognitivo = (
            c1 * r1
            * (mejores_individuales - posiciones)
        )

        # Componente social
        social = (
            c2 * r2
            * (mejor_posicion - posiciones)
        )

        # Actualizar velocidades
        velocidades = inercia + cognitivo + social

        velocidades = np.clip(
            velocidades,
            -velocidad_maxima,
            velocidad_maxima
        )

        # Actualizar posiciones
        posiciones = posiciones + velocidades

        # Detectar particulas fuera del dominio
        fuera = (
            (posiciones < inferior)
            | (posiciones > superior)
        )

        # Respetar limites
        posiciones = np.clip(
            posiciones,
            inferior,
            superior
        )

        velocidades[fuera] = 0.0

        # Evaluar nuevas posiciones
        valores = np.array([
            funcion(particula)
            for particula in posiciones
        ])

        evaluaciones_funcion += tamano_enjambre

        # Actualizar mejores posiciones individuales
        mejoras = valores < valores_individuales

        mejores_individuales[mejoras] = (
            posiciones[mejoras]
        )

        valores_individuales[mejoras] = (
            valores[mejoras]
        )

        # Actualizar mejor posicion global
        indice_mejor = np.argmin(
            valores_individuales
        )

        if valores_individuales[indice_mejor] < mejor_valor:

            mejor_posicion = mejores_individuales[
                indice_mejor
            ].copy()

            mejor_valor = float(
                valores_individuales[indice_mejor]
            )

        historial.append(mejor_posicion.copy())
        historial_valores.append(mejor_valor)
        historial_enjambre.append(posiciones.copy())

        if mejor_valor <= tolerancia:
            convergio = True

    return {
        "mejor_posicion": mejor_posicion,
        "mejor_valor": mejor_valor,
        "historial": np.array(historial),
        "historial_valores": np.array(historial_valores),
        "historial_enjambre": np.array(historial_enjambre),
        "evaluaciones_funcion": evaluaciones_funcion,
        "evaluaciones_gradiente": 0,
        "iteraciones": len(historial) - 1,
        "convergio": convergio,
        "costo_equivalente": evaluaciones_funcion,
    }
