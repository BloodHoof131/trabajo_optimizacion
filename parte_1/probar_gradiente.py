
from parte_1.funciones import (
    rosenbrock,
    gradiente_rosenbrock,
    rastrigin,
    gradiente_rastrigin,
    DOMINIOS
)

from parte_1.gradiente import descenso_gradiente


experimentos = [
    {
        "nombre": "Rosenbrock 2D",
        "funcion": rosenbrock,
        "gradiente": gradiente_rosenbrock,
        "dimension": 2,
        "limites": DOMINIOS["rosenbrock"],
        "tasa": 0.001
    },
    {
        "nombre": "Rosenbrock 3D",
        "funcion": rosenbrock,
        "gradiente": gradiente_rosenbrock,
        "dimension": 3,
        "limites": DOMINIOS["rosenbrock"],
        "tasa": 0.001
    },
    {
        "nombre": "Rastrigin 2D",
        "funcion": rastrigin,
        "gradiente": gradiente_rastrigin,
        "dimension": 2,
        "limites": DOMINIOS["rastrigin"],
        "tasa": 0.01
    },
    {
        "nombre": "Rastrigin 3D",
        "funcion": rastrigin,
        "gradiente": gradiente_rastrigin,
        "dimension": 3,
        "limites": DOMINIOS["rastrigin"],
        "tasa": 0.01
    }
]


for experimento in experimentos:

    resultado = descenso_gradiente(
        funcion=experimento["funcion"],
        gradiente=experimento["gradiente"],
        dimension=experimento["dimension"],
        limites=experimento["limites"],
        tasa_aprendizaje=experimento["tasa"],
        max_iteraciones=10000,
        semilla=42
    )

    print("\n" + "=" * 45)
    print(experimento["nombre"])
    print("=" * 45)

    print("Posicion final:", resultado["mejor_posicion"])
    print("Valor final:", resultado["mejor_valor"])
    print("Iteraciones:", resultado["iteraciones"])

    print(
        "Evaluaciones de f:",
        resultado["evaluaciones_funcion"]
    )

    print(
        "Evaluaciones de gradiente:",
        resultado["evaluaciones_gradiente"]
    )

    print("Convergio:", resultado["convergio"])
