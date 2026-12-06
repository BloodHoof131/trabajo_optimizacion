# Optimización numérica, metaheurística y combinatoria

## Información académica

- Universidad Nacional de Colombia – Sede Medellín.
- Asignatura: Redes neuronales y algoritmos bioinspirados.
- Trabajo 1: Optimización numérica, metaheurística y combinatoria.
- Autor: Brayan Laverde Florez.
- Modalidad: Individual.
- Año: 2026.

## Descripción

Este proyecto estudia y compara diferentes algoritmos de optimización aplicados a problemas continuos y combinatorios.

La primera parte analiza el comportamiento de cuatro algoritmos sobre funciones matemáticas de referencia en dos y tres dimensiones.

La segunda parte aborda el problema del viajero (TSP) aplicado a las 47 capitales provinciales de la España peninsular, considerando distancias, tiempos de desplazamiento, consumo de combustible y peajes estimados.

## Objetivos

- Implementar algoritmos de optimización numérica y bioinspirados.
- Comparar su desempeño bajo presupuestos computacionales equivalentes.
- Analizar la influencia de la dimensionalidad y la geometría de las funciones.
- Resolver un problema combinatorio basado en una red vial real.
- Estudiar la sensibilidad de las soluciones frente al valor económico del tiempo.
- Garantizar la reproducibilidad de los experimentos.

## Parte 1. Optimización numérica

### Funciones de prueba

- Rosenbrock.
- Rastrigin.

Ambas funciones se estudian en dos y tres dimensiones.

### Algoritmos implementados

- Descenso de gradiente con búsqueda de paso de Armijo.
- Algoritmo genético (GA).
- Optimización por enjambre de partículas (PSO).
- Evolución diferencial (DE).

### Diseño experimental

| Parámetro | Valor |
|---|---|
| Funciones | 2 |
| Dimensiones | 2 y 3 |
| Algoritmos | 4 |
| Ejecuciones por configuración | 30 |
| Semillas | 0 a 29 |
| Presupuesto equivalente | 10.000 |
| Umbral de éxito | 0.001 |
| Total de experimentos | 480 |

El costo computacional equivalente se calcula mediante:

C = Nf + 2nNg

Donde:

- Nf: número de evaluaciones de la función objetivo.
- Ng: número de evaluaciones del gradiente.
- n: dimensión del problema.

El factor 2n corresponde al costo de aproximar un gradiente mediante diferencias finitas centrales.

Se utiliza como criterio de comparación computacional, aunque el gradiente implementado sea analítico.

### Métricas

- Mejor valor encontrado.
- Error respecto al mínimo global.
- Media y mediana.
- Desviación estándar.
- Mejor y peor ejecución.
- Tasa de éxito.
- Evaluaciones de la función.
- Evaluaciones del gradiente.
- Costo computacional equivalente.
- Tiempo de ejecución.

## Parte 2. Optimización combinatoria

### Problema del viajero

Se busca encontrar una ruta cerrada que visite exactamente una vez cada una de las 47 capitales provinciales de la España peninsular, comenzando y terminando en Madrid.

El problema se modela como un TSP asimétrico, debido a que los costos de desplazamiento pueden variar según el sentido del recorrido.

### Algoritmos implementados

#### Algoritmo genético

- Representación mediante permutaciones.
- Selección por torneo.
- Cruzamiento ordenado (OX).
- Mutación por inversión.
- Elitismo.

#### Colonia de hormigas (ACO)

- Construcción probabilística de soluciones.
- Información heurística basada en el costo.
- Evaporación de feromonas.
- Actualización dirigida de feromonas.
- Construcción vectorizada de rutas.

### Función objetivo

El costo de desplazamiento entre dos ciudades se define como:

Cij = H × Tij + (q × p / 100) × Dij + Pij

Donde:

- H: valor económico de una hora de desplazamiento.
- Tij: tiempo de desplazamiento en horas.
- Dij: distancia en kilómetros.
- q: consumo del vehículo en litros por cada 100 km.
- p: precio del combustible en euros por litro.
- Pij: costo estimado de los peajes.

El objetivo consiste en minimizar la suma de los costos de todos los trayectos de la ruta cerrada.

### Configuración del vehículo

| Parámetro | Valor utilizado |
|---|---|
| Vehículo | Toyota Corolla Hatchback Hybrid 140 |
| Combustible | Gasolina 95 |
| Consumo | 4.7 L/100 km |
| Precio del combustible | 1.773 EUR/L |
| Valor de la hora base | 20 EUR/h |

Estos valores corresponden a los parámetros utilizados en el modelo experimental y no representan una cotización actual de combustible o costos de viaje.

### Procesamiento de la red vial

La red vial fue construida a partir de datos de OpenStreetMap obtenidos mediante Geofabrik.

El procesamiento incluye:

1. Extracción de carreteras mediante Osmium.
2. Identificación de nodos y vías.
3. Construcción de un grafo dirigido.
4. Reducción de nodos intermedios.
5. Identificación de componentes fuertemente conexas.
6. Asociación de las capitales con nodos de la red.
7. Cálculo de trayectos mediante Dijkstra.
8. Comparación con datos de OSRM.
9. Calibración de tiempos de desplazamiento.
10. Identificación de tramos etiquetados con peaje.
11. Estimación de costos monetarios.

### Características de la red

| Característica | Cantidad |
|---|---:|
| Vías extraídas | 725.584 |
| Nodos originales | 7.101.508 |
| Nodos del grafo reducido | 683.899 |
| Aristas dirigidas | 1.165.746 |
| Capitales conectadas | 47 |
| Trayectos dirigidos | 2.162 |
| Trayectos con peajes estimados positivos | 968 |

### Diseño experimental

| Parámetro | Valor |
|---|---|
| Algoritmos | GA y ACO |
| Ejecuciones por algoritmo | 30 |
| Semillas | 0 a 29 |
| Presupuesto por ejecución | 50.000 evaluaciones |
| Total de ejecuciones principales | 60 |
| Ciudad inicial | Madrid |

### Análisis de sensibilidad

Se estudian los siguientes valores económicos de una hora de desplazamiento:

0, 5, 10, 15, 20, 30, 50, 75 y 100 EUR/h.

Para cada valor se utilizan diez semillas por algoritmo, obteniendo 180 resultados comparables, de los cuales 20 se reutilizan del escenario base.

Se analiza el efecto sobre:

- Costo total.
- Distancia recorrida.
- Tiempo de desplazamiento.
- Consumo de combustible.
- Costo de peajes.
- Orden de visita de las ciudades.

## Estructura del repositorio

```text
trabajo_optimizacion/
|
|-- main.py
|-- README.md
|-- requirements.txt
|-- .gitignore
|
|-- parte_1/
|   |-- funciones.py
|   |-- gradiente.py
|   |-- genetico.py
|   |-- pso.py
|   |-- evolucion_diferencial.py
|   |-- configuracion.py
|   |-- metricas.py
|   |-- experimentos.py
|   |-- visualizaciones.py
|   |-- graficas_comparativas.py
|   |-- generar_animaciones.py
|   |-- verificar_funciones.py
|   |-- verificar_presupuesto.py
|
|-- parte_2/
|   |-- configuracion.py
|   |-- ciudades.py
|   |-- costos.py
|   |-- genetico_tsp.py
|   |-- colonia_hormigas.py
|   |-- experimentos.py
|   |-- sensibilidad.py
|   |-- visualizaciones.py
|   |-- generar_animaciones.py
|   |-- Scripts de procesamiento y validacion vial
|
|-- datos/
|   |-- parte_2/
|
|-- resultados/
|   |-- parte_1/
|   |-- parte_2/
|
|-- animaciones/
    |-- parte_1/
    |-- parte_2/
```

## Instalación

### Requisitos

- Python 3.14.4.
- Git.
- Sistema operativo compatible con las dependencias.

El proyecto fue desarrollado y verificado en Windows.

### Crear el entorno virtual

Desde la raíz del repositorio:

```cmd
py -3.14 -m venv .venv
```

Activar el entorno:

```cmd
.venv\Scripts\activate
```

Instalar las dependencias:

```cmd
py -m pip install -r requirements.txt
```

Verificar las dependencias:

```cmd
py -m pip check
```

Comprobar el intérprete:

```cmd
py -c "import sys; print(sys.executable); print(sys.version)"
```

Las versiones exactas de las dependencias se encuentran en requirements.txt.

## Ejecución

### Demostración rápida

```cmd
py main.py demo
```

Ejecuta los cuatro algoritmos sobre Rosenbrock 2D y los dos algoritmos del TSP.

Para el TSP se utiliza un presupuesto reducido de 5.000 evaluaciones.

La demostración utiliza la semilla 42 y no reemplaza los experimentos estadísticos completos.

### Parte 1 completa

```cmd
py main.py parte1
```

### Parte 2 completa

```cmd
py main.py parte2
```

### Ejecutar ambas partes

```cmd
py main.py todo
```

### Regenerar gráficas comparativas

```cmd
py main.py graficas
```

### Ejecutar análisis de sensibilidad

```cmd
py main.py sensibilidad
```

### Consultar comandos disponibles

```cmd
py main.py --help
```

Los experimentos completos pueden requerir un tiempo considerable, dependiendo de las características del equipo. Los módulos de experimentos y sensibilidad del TSP reutilizan ejecuciones guardadas cuando están disponibles. Para repetirlas desde cero, respalde y retire previamente los directorios de resultados correspondientes.

## Configuración de parámetros

Los parámetros experimentales pueden modificarse en:

- parte_1/configuracion.py
- parte_2/configuracion.py

Entre los parámetros disponibles se encuentran:

- Semillas aleatorias.
- Presupuestos computacionales.
- Dimensiones.
- Tasa de aprendizaje.
- Tamaño de población.
- Probabilidades de cruzamiento y mutación.
- Parámetros de colonia de hormigas.
- Valor económico del tiempo.
- Consumo y precio del combustible.

Si se modifican los parámetros o las matrices de datos, deben conservarse los resultados anteriores en otra ubicación y utilizarse directorios de resultados nuevos para evitar reutilizar ejecuciones incompatibles.

## Pruebas y validaciones

### Parte 1

```cmd
py -m parte_1.verificar_funciones
py -m parte_1.verificar_presupuesto
```

### Parte 2

```cmd
py -m parte_2.probar_costos
py -m parte_2.probar_genetico_tsp
py -m parte_2.probar_colonia_hormigas
```

Las verificaciones incluyen:

- Validación de gradientes.
- Cumplimiento del presupuesto computacional.
- Integridad de las matrices.
- Validez de las permutaciones.
- Consistencia de los costos.
- Funcionamiento de los operadores genéticos.
- Actualización de feromonas.
- Conservación de la mejor solución encontrada.

## Resultados

Los resultados individuales y los resúmenes estadísticos se almacenan en:

```text
resultados/parte_1/
resultados/parte_2/
```

Los experimentos del TSP se organizan en:

```text
resultados/parte_2/sin_peajes/
resultados/parte_2/con_peajes/
resultados/parte_2/sensibilidad/
```

El escenario sin peajes corresponde a una evaluación preliminar con matrices de OSRM.

El escenario con peajes utiliza las distancias de la red vial local, los tiempos calibrados y los peajes estimados.

Por lo tanto, las diferencias entre ambos escenarios no pueden atribuirse exclusivamente a los peajes.

## Animaciones

Las animaciones permiten observar la evolución de las mejores soluciones durante la optimización.

### Parte 1. Optimización numérica

```cmd
py -m parte_1.generar_animaciones
```

Se almacenan en `animaciones/parte_1/`. Se incluyen animaciones del descenso de gradiente y PSO sobre Rosenbrock y Rastrigin en dos dimensiones.

### Parte 2. Problema del viajero (TSP)

```cmd
py -m parte_2.generar_animaciones
```

Se almacenan en `animaciones/parte_2/`:

| Archivo | Semilla | Evaluaciones | Fotogramas | Costo final |
|---|---:|---:|---:|---:|
| `evolucion_genetico.gif` | 42 | 50.000 | 78 | 2.223,29 € |
| `evolucion_aco.gif` | 42 | 50.000 | 10 | 2.278,49 € |

![Evolución del algoritmo genético](animaciones/parte_2/evolucion_genetico.gif)

![Evolución de la colonia de hormigas](animaciones/parte_2/evolucion_aco.gif)

Los GIF muestran las mejoras registradas durante una ejecución de cada algoritmo, con un máximo de 120 fotogramas y una velocidad de 4 fotogramas por segundo. Se comprueba la validez de las rutas, la consistencia de los costos y el cumplimiento del presupuesto.

La cartografía de Natural Earth, a escala 1:50 millones, se almacena en `datos/parte_2/paises.geojson`. La generación de los GIF no requiere conexión a internet si este archivo y las matrices están disponibles localmente.

Si falta el archivo cartográfico, puede descargarse desde la raíz del proyecto:

```cmd
curl -L --fail -o datos\parte_2\paises.geojson https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson
```

Las líneas representan el orden de visita de las capitales, no el trazado exacto de las carreteras. Los costos se calculan con la red vial local, los tiempos calibrados y los peajes estimados. Los resultados de estas dos ejecuciones ilustrativas no sustituyen la comparación estadística de 30 semillas por algoritmo.

## Mapas interactivos

Los mapas de las mejores rutas encontradas se almacenan en:

```text
resultados/parte_2/mapas/
```

Para regenerarlos:

```cmd
py -m parte_2.visualizaciones
```

Para visualizarlos mediante un servidor local:

```cmd
py -m http.server 8000 --bind 127.0.0.1 --directory resultados\parte_2\mapas
```

Abrir en el navegador:

- http://127.0.0.1:8000/ruta_genetico.html
- http://127.0.0.1:8000/ruta_aco.html

Los mapas requieren conexión a internet para cargar el fondo cartográfico.

Las líneas representan el orden de visita de las ciudades y no la geometría exacta de las carreteras.

## Reproducibilidad

Los experimentos utilizan semillas aleatorias documentadas y presupuestos computacionales definidos.

Las matrices y los datos complementarios del TSP se almacenan localmente:

```text
datos/parte_2/coordenadas.csv
datos/parte_2/distancias_km.csv
datos/parte_2/tiempos_horas.csv
datos/parte_2/peajes_eur.csv
datos/parte_2/trayectos_locales/distancias_km.csv
datos/parte_2/trayectos_locales/tiempos_horas.csv
datos/parte_2/trayectos_locales/tiempos_horas_calibrados.csv
datos/parte_2/costos_eur.csv
datos/parte_2/asignacion_tramos_peajes_final.csv
datos/parte_2/paises.geojson
```

Los experimentos de optimización no requieren consultas a servicios externos.

Los tiempos de ejecución pueden variar dependiendo del hardware y del sistema operativo.

Los archivos intermedios de gran tamaño de la red vial se excluyen mediante .gitignore.


### Verificación de reproducibilidad

Se realizó una clonación limpia del repositorio en un
directorio independiente, creando un nuevo entorno virtual
e instalando las dependencias desde requirements.txt.

La demostración rápida reprodujo los resultados del
proyecto original.

- Sistema operativo: Windows 10.
- Procesador: AMD A10-9600P.
- Memoria RAM: 12 GB.
- Python: 3.14.4.
- Tiempo de ejecución: 12.73 segundos.
- Tiempo máximo permitido: 120 segundos.
- Resultado: satisfactorio.

Esta prueba se realizó en un directorio independiente del mismo computador, antes de incorporar las animaciones geográficas del TSP. Queda pendiente verificar la versión final mediante una clonación limpia en otro computador.


## Reconstrucción de la red vial

Este procedimiento es opcional para ejecutar los experimentos de optimización.

La descarga original de la red vial ocupa aproximadamente 1.5 GB.

Fuente:

https://download.geofabrik.de/europe/spain-latest.osm.pbf

La descarga original utilizada corresponde a una instantánea de OpenStreetMap del 4 de diciembre de 2026.

El archivo latest cambia con el tiempo, por lo que una descarga posterior puede producir resultados diferentes.

Una vez disponibles los datos originales y las matrices de referencia, los módulos principales de procesamiento son:

```cmd
py -m parte_2.extraer_red_vial
py -m parte_2.construir_grafo
py -m parte_2.validar_red_vial
py -m parte_2.calcular_trayectos
py -m parte_2.comparar_matrices
py -m parte_2.calibrar_tiempos
py -m parte_2.identificar_peajes
py -m parte_2.localizar_peajes
py -m parte_2.generar_matriz_peajes
```

La generación monetaria de peajes utiliza la tabla de asignaciones previamente elaborada.

Esta tabla debe corresponder a la misma red vial y a los mismos identificadores de nodos.

## Fuentes de datos

- OpenStreetMap: https://www.openstreetmap.org/
- Geofabrik: https://download.geofabrik.de/
- OSRM: https://project-osrm.org/
- Nominatim: https://nominatim.org/
- Overpass API: https://overpass-api.de/
- Toyota España: https://www.toyota.es/
- Ministerio para la Transición Ecológica y el Reto Demográfico: https://www.miteco.gob.es/
- Boletín Oficial del Estado: https://www.boe.es/
- Natural Earth (cartografía 1:50 millones): https://www.naturalearthdata.com/

Los datos cartográficos de Natural Earth son de dominio público.

Los datos cartográficos de OpenStreetMap se encuentran sujetos a la licencia Open Database License (ODbL).

© OpenStreetMap contributors.

https://www.openstreetmap.org/copyright

Las referencias específicas y la metodología de estimación se desarrollan en el informe técnico.

## Limitaciones

- La red vial local constituye una representación simplificada de la red real.
- Los tiempos de desplazamiento son estimaciones calibradas mediante OSRM.
- No se consideran condiciones de tráfico en tiempo real.
- No se incorporan todas las restricciones de giro ni restricciones condicionales.
- Los costos de peajes son estimados y no corresponden necesariamente a las tarifas exactas cobradas.
- Parte de los tramos utiliza aproximaciones monetarias por kilómetro.
- El consumo del vehículo se considera constante.
- Los trayectos entre ciudades permanecen fijos durante la optimización.
- El análisis de sensibilidad modifica el orden de visita, pero no recalcula carreteras alternativas.
- Los algoritmos metaheurísticos no garantizan encontrar el óptimo global.

Los resultados deben interpretarse dentro del alcance académico y experimental del proyecto.

## Uso de inteligencia artificial

Durante el desarrollo se utilizaron herramientas de inteligencia artificial como apoyo para:

- Comprensión de conceptos matemáticos.
- Implementación de algoritmos.
- Depuración de errores.
- Diseño de experimentos.
- Procesamiento de datos geográficos.
- Optimización del rendimiento computacional.
- Elaboración de documentación.

Las propuestas generadas por IA se sometieron a verificaciones matemáticas, pruebas de código y comparaciones experimentales.

Los errores identificados, sus evidencias y las correcciones se documentarán en la sección Cacería de la alucinación del informe técnico.

## Autor

Brayan Laverde Florez.

Universidad Nacional de Colombia – Sede Medellín.

2026.
