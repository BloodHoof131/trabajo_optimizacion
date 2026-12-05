
import numpy as np
import matplotlib.pyplot as plt

from parte_1.funciones import rosenbrock, rastrigin


def graficar_funcion(funcion, nombre, limites, resolucion=200):

    x = np.linspace(limites[0], limites[1], resolucion)
    y = np.linspace(limites[0], limites[1], resolucion)

    X, Y = np.meshgrid(x, y)

    Z = np.zeros_like(X)

    for i in range(resolucion):
        for j in range(resolucion):
            Z[i, j] = funcion([X[i, j], Y[i, j]])

    # Grafica 2D: curvas de nivel
    plt.figure(figsize=(8, 6))

    contorno = plt.contourf(X, Y, Z, levels=50, cmap="viridis")
    plt.colorbar(contorno)

    plt.title(f"{nombre} - Curvas de nivel")
    plt.xlabel("x1")
    plt.ylabel("x2")

    plt.savefig(f"resultados/{nombre.lower()}_2d.png", dpi=150)
    plt.close()

    # Grafica 3D: superficie
    figura = plt.figure(figsize=(10, 7))
    ax = figura.add_subplot(111, projection="3d")

    ax.plot_surface(X, Y, Z, cmap="viridis", edgecolor="none")

    ax.set_title(f"{nombre} - Superficie 3D")
    ax.set_xlabel("x1")
    ax.set_ylabel("x2")
    ax.set_zlabel("f(x)")

    figura.savefig(f"resultados/{nombre.lower()}_3d.png", dpi=150)
    plt.close()


if __name__ == "__main__":

    graficar_funcion(
        rosenbrock,
        "Rosenbrock",
        (-2, 2)
    )

    graficar_funcion(
        rastrigin,
        "Rastrigin",
        (-5.12, 5.12)
    )

    print("Graficas generadas correctamente.")
