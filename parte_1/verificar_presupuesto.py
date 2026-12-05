
from parte_1.funciones import (
    rosenbrock,
    gradiente_rosenbrock,
    rastrigin,
    gradiente_rastrigin,
    DOMINIOS
)

from parte_1.gradiente import descenso_gradiente
from parte_1.genetico import algoritmo_genetico
from parte_1.pso import optimizacion_pso
from parte_1.evolucion_diferencial import evolucion_diferencial

from parte_1.metricas import costo_equivalente


PRESUPUESTO = 10000

funciones = {
    "rosenbrock": (
        rosenbrock,
        gradiente_rosenbrock,
        0.001
    ),
    "rastrigin": (
        rastrigin,
        gradiente_rastrigin,
        0.01
    )
}


for nombre, datos in funciones.items():

    funcion, gradiente, tasa = datos

    for dimension in [2, 3]:

        parametros = {
            "funcion": funcion,
            "dimension": dimension,
            "limites": DOMINIOS[nombre],
            "semilla": 42,
            "presupuesto_maximo": PRESUPUESTO
        }

        resultados = {
            "Gradiente": descenso_gradiente(
                **parametros,
                gradiente=gradiente,
                tasa_aprendizaje=tasa
            ),
            "Genetico": algoritmo_genetico(
                **parametros,
                max_generaciones=PRESUPUESTO
            ),
            "PSO": optimizacion_pso(
                **parametros,
                max_iteraciones=PRESUPUESTO
            ),
            "DE": evolucion_diferencial(
                **parametros,
                max_generaciones=PRESUPUESTO
            )
        }

        print("\n" + "=" * 50)
        print(f"{nombre.upper()} - {dimension}D")
        print("=" * 50)

        for algoritmo, resultado in resultados.items():

            nf = resultado["evaluaciones_funcion"]
            ng = resultado["evaluaciones_gradiente"]

            costo = costo_equivalente(
                nf,
                ng,
                dimension
            )

            assert costo <= PRESUPUESTO, (
                f"{algoritmo} supero el presupuesto"
            )

            assert costo == resultado["costo_equivalente"], (
                f"{algoritmo} tiene un contador incorrecto"
            )

            print(f"\nAlgoritmo: {algoritmo}")
            print(f"Valor final: {resultado['mejor_valor']:.10e}")
            print(f"Evaluaciones de f: {nf}")
            print(f"Evaluaciones de gradiente: {ng}")
            print(f"Costo equivalente: {costo}")
            print("Presupuesto: OK")


print("\nTodas las verificaciones fueron exitosas.")
