
import numpy as np


def rosenbrock(x):
    """
    Funcion de Rosenbrock.

    Minimo global:
        f(1, 1, ..., 1) = 0
    """
    x = np.asarray(x, dtype=float)

    if x.ndim != 1 or len(x) < 2:
        raise ValueError("Rosenbrock requiere un vector de al menos 2 dimensiones")

    return float(np.sum(
        100 * (x[1:] - x[:-1]**2)**2
        + (1 - x[:-1])**2
    ))


def gradiente_rosenbrock(x):
    """
    Gradiente analitico de la funcion de Rosenbrock.
    """
    x = np.asarray(x, dtype=float)

    if x.ndim != 1 or len(x) < 2:
        raise ValueError("Rosenbrock requiere un vector de al menos 2 dimensiones")

    grad = np.zeros_like(x)

    grad[:-1] += (
        -400 * x[:-1] * (x[1:] - x[:-1]**2)
        - 2 * (1 - x[:-1])
    )

    grad[1:] += 200 * (x[1:] - x[:-1]**2)

    return grad


def rastrigin(x):
    """
    Funcion de Rastrigin.

    Minimo global:
        f(0, 0, ..., 0) = 0
    """
    x = np.asarray(x, dtype=float)

    if x.ndim != 1 or len(x) < 2:
        raise ValueError("Rastrigin requiere un vector de al menos 2 dimensiones")

    n = len(x)

    return float(
        10 * n + np.sum(x**2 - 10 * np.cos(2 * np.pi * x))
    )


def gradiente_rastrigin(x):
    """
    Gradiente analitico de la funcion de Rastrigin.
    """
    x = np.asarray(x, dtype=float)

    if x.ndim != 1 or len(x) < 2:
        raise ValueError("Rastrigin requiere un vector de al menos 2 dimensiones")

    return 2 * x + 20 * np.pi * np.sin(2 * np.pi * x)


# Limites experimentales iniciales.
# Son decisiones de diseno, no limites impuestos por el enunciado.

DOMINIOS = {
    "rosenbrock": (-5.0, 10.0),
    "rastrigin": (-5.12, 5.12)
}
