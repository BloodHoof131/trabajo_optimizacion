
from parte_1.funciones import (
    rosenbrock,
    rastrigin,
    DOMINIOS
)

from parte_1.genetico import algoritmo_genetico


experimentos = [
    {
        "nombre": "Rosenbrock 2D",
        "funcion": rosenbrock,
        "dimension": 2,
        "limites": DOMINIOS["rosenbrock"]
    },
    {
        "nombre": "Rosenbrock 3D",
        "funcion": rosenbrock,
        "dimension": 3,
        "limites": DOMINIOS["rosenbrock"]
    },
    {
        "nombre": "Rastrigin 2D",
        "funcion": rastrigin,
        "dimension": 2,
        "limites": DOMINIOS["rastrigin"]
    },
    {
        "nombre": "Rastrigin 3D",
        "funcion": rastrigin,
        "dimension": 3,
        "limites": DOMINIOS["rastrigin"]
    }
]


for experimento in experimentos:

    resultado = algoritmo_genetico(
        funcion=experimento["funcion"],
        dimension=experimento["dimension"],
        limites=experimento["limites"],
        tamano_poblacion=50,
        max_generaciones=200,
        prob_cruzamiento=0.9,
        prob_mutacion=0.1,
        sigma_mutacion=0.1,
        tamano_torneo=3,
        semilla=42
    )

    print("\n" + "=" * 45)
    print(experimento["nombre"])
    print("=" * 45)

    print("Posicion final:", resultado["mejor_posicion"])
    print("Valor final:", resultado["mejor_valor"])
    print("Generaciones:", resultado["iteraciones"])
    print("Evaluaciones de f:", resultado["evaluaciones_funcion"])
    print("Evaluaciones de gradiente:", resultado["evaluaciones_gradiente"])
    print("Convergio:", resultado["convergio"])
