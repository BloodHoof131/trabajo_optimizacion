
# Configuracion general de los experimentos

SEMILLAS = list(range(30))

DIMENSIONES = [2, 3]

FUNCIONES = [
    "rosenbrock",
    "rastrigin"
]

ALGORITMOS = [
    "gradiente",
    "genetico",
    "pso",
    "evolucion_diferencial"
]

PRESUPUESTO_MAXIMO = 10000

UMBRAL_EXITO = 1e-3

TOLERANCIA = 1e-6

OPTIMOS = {
    "rosenbrock": 0.0,
    "rastrigin": 0.0
}

PARAMETROS_GRADIENTE = {
    "rosenbrock": {
        "tasa_aprendizaje": 0.001
    },
    "rastrigin": {
        "tasa_aprendizaje": 0.01
    }
}

PARAMETROS_GENETICO = {
    "tamano_poblacion": 50,
    "prob_cruzamiento": 0.9,
    "prob_mutacion": 0.1,
    "sigma_mutacion": 0.1,
    "tamano_torneo": 3
}

PARAMETROS_PSO = {
    "tamano_enjambre": 50,
    "w": 0.729,
    "c1": 1.49445,
    "c2": 1.49445
}

PARAMETROS_DE = {
    "tamano_poblacion": 50,
    "F": 0.8,
    "CR": 0.9
}
