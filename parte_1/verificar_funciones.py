
import numpy as np

from parte_1.funciones import (
    rosenbrock,
    gradiente_rosenbrock,
    rastrigin,
    gradiente_rastrigin
)


def gradiente_numerico(funcion, x, h=1e-6):
    """
    Aproxima el gradiente mediante diferencias centrales.
    """
    x = np.asarray(x, dtype=float)
    grad = np.zeros_like(x)

    for i in range(len(x)):
        x_mas = x.copy()
        x_menos = x.copy()

        x_mas[i] += h
        x_menos[i] -= h

        grad[i] = (
            funcion(x_mas) - funcion(x_menos)
        ) / (2 * h)

    return grad


def verificar_minimos():
    print("\n--- VERIFICACION DE MINIMOS ---")

    for n in [2, 3]:
        x_rosenbrock = np.ones(n)
        x_rastrigin = np.zeros(n)

        print(f"\nDimension: {n}")
        print("Rosenbrock:", rosenbrock(x_rosenbrock))
        print("Gradiente:", gradiente_rosenbrock(x_rosenbrock))

        print("Rastrigin:", rastrigin(x_rastrigin))
        print("Gradiente:", gradiente_rastrigin(x_rastrigin))


def verificar_gradientes():
    print("\n--- VERIFICACION DE GRADIENTES ---")

    casos = [
        ("Rosenbrock", rosenbrock, gradiente_rosenbrock),
        ("Rastrigin", rastrigin, gradiente_rastrigin)
    ]

    for nombre, funcion, gradiente in casos:
        for n in [2, 3]:
            x = np.linspace(0.3, 0.8, n)

            analitico = gradiente(x)
            numerico = gradiente_numerico(funcion, x)

            error = np.max(np.abs(analitico - numerico))

            print(f"\n{nombre} - {n}D")
            print("Gradiente analitico:", analitico)
            print("Gradiente numerico:", numerico)
            print("Error maximo:", error)

            assert np.allclose(
                analitico,
                numerico,
                rtol=1e-5,
                atol=1e-5
            ), "Los gradientes no coinciden"


if __name__ == "__main__":
    verificar_minimos()
    verificar_gradientes()

    print("\nTodas las verificaciones fueron exitosas.")
