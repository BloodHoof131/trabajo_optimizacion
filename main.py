
import argparse
import subprocess
import sys
from pathlib import Path


RAIZ = Path(__file__).resolve().parent


def ejecutar_modulo(modulo, argumentos=None):

    comando = [
        sys.executable,
        "-m",
        modulo
    ]

    if argumentos:
        comando.extend(argumentos)

    print("\nEjecutando:", modulo, flush=True)

    subprocess.run(
        comando,
        cwd=RAIZ,
        check=True
    )


def parte_1():

    ejecutar_modulo(
        "parte_1.verificar_funciones"
    )

    ejecutar_modulo(
        "parte_1.verificar_presupuesto"
    )

    ejecutar_modulo(
        "parte_1.experimentos"
    )

    ejecutar_modulo(
        "parte_1.visualizaciones"
    )

    ejecutar_modulo(
        "parte_1.graficas_comparativas"
    )

    ejecutar_modulo(
        "parte_1.generar_animaciones"
    )


def parte_2():

    ejecutar_modulo("parte_2.experimentos")

    ejecutar_modulo("parte_2.sensibilidad")

    ejecutar_modulo("parte_2.visualizaciones")

    ejecutar_modulo("parte_2.generar_animaciones")


def demo():

    from parte_1.experimentos import (
        ejecutar_algoritmo
    )

    from parte_2.costos import (
        cargar_datos,
        construir_matriz_costos,
        desglosar_ruta
    )

    from parte_2.genetico_tsp import (
        algoritmo_genetico_tsp
    )

    from parte_2.colonia_hormigas import (
        colonia_hormigas_tsp
    )

    print("=" * 60)
    print("DEMOSTRACION RAPIDA")
    print("=" * 60)

    print("\nPARTE 1: ROSENBROCK 2D")

    for algoritmo in [
        "gradiente",
        "genetico",
        "pso",
        "evolucion_diferencial"
    ]:

        resultado = ejecutar_algoritmo(
            algoritmo,
            "rosenbrock",
            2,
            42
        )

        print(
            f"{algoritmo}: "
            f"{resultado['mejor_valor']:.8f}"
        )

    print("\nPARTE 2: TSP ESPANA")

    distancias, tiempos, peajes = cargar_datos()

    matriz = construir_matriz_costos(
        distancias,
        tiempos,
        peajes
    )

    algoritmos = {
        "Genetico": algoritmo_genetico_tsp,
        "ACO": colonia_hormigas_tsp
    }

    for nombre, algoritmo in algoritmos.items():

        resultado = algoritmo(
            matriz,
            presupuesto_maximo=5000,
            semilla=42
        )

        desglose = desglosar_ruta(
            resultado["mejor_ruta"],
            distancias,
            tiempos,
            peajes
        )

        print(f"\n{nombre}")

        print(
            f"Costo: "
            f"{desglose['costo_total_eur']:.2f} EUR"
        )

        print(
            f"Distancia: "
            f"{desglose['distancia_total_km']:.2f} km"
        )

        print(
            f"Tiempo: "
            f"{desglose['tiempo_total_horas']:.2f} h"
        )

        print(
            f"Evaluaciones: "
            f"{resultado['evaluaciones_funcion']}"
        )

    print("\nDEMOSTRACION COMPLETADA")


def main():

    parser = argparse.ArgumentParser(
        description=(
            "Trabajo de optimizacion numerica, "
            "metaheuristica y combinatoria"
        )
    )

    parser.add_argument(
        "modo",
        choices=[
            "demo",
            "parte1",
            "parte2",
            "todo",
            "graficas",
            "sensibilidad"
        ],
        help="Modo de ejecucion"
    )

    args = parser.parse_args()

    if args.modo == "demo":

        demo()

    elif args.modo == "parte1":

        parte_1()

    elif args.modo == "parte2":

        parte_2()

    elif args.modo == "todo":

        parte_1()
        parte_2()

    elif args.modo == "graficas":

        ejecutar_modulo(
            "parte_1.graficas_comparativas"
        )

        ejecutar_modulo(
            "parte_2.visualizaciones"
        )

    elif args.modo == "sensibilidad":

        ejecutar_modulo(
            "parte_2.sensibilidad"
        )


if __name__ == "__main__":

    main()
