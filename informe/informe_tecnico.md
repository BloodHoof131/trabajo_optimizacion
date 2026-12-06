---
layout: default
title: Informe técnico
---

# Del descenso por gradiente al problema del viajero: estudio comparativo de algoritmos de optimización

**Brayan Laverde Florez** — Universidad Nacional de Colombia, Sede Medellín, Facultad de Minas, Departamento de Ciencias de la Computación y de la Decisión.

Redes neuronales y algoritmos bioinspirados · Trabajo 1 · Semestre 2026-02. Profesor: Juan David Ospina Arango. Monitor: Andrés Mauricio Zapata Rincón.

[Repositorio del proyecto](https://github.com/BloodHoof131/trabajo_optimizacion)

## 1. Resumen

Se compararon cuatro métodos de optimización continua sobre Rosenbrock y Rastrigin en dos y tres dimensiones mediante 480 corridas con presupuesto equivalente de evaluaciones. Evolución diferencial (DE) alcanzó 96,67 % de éxito global y PSO 76,67 %. Se formuló además un problema del viajero asimétrico para 47 capitales peninsulares españolas, con distancias de una red vial dirigida, tiempos calibrados frente a OSRM y peajes estimados. En 60 corridas principales, ACO obtuvo menor costo medio (2248,23 EUR frente a 2256,86 EUR), mientras el genético encontró la mejor solución individual (2171,67 EUR). Se estudiaron nueve valoraciones horarias con 180 resultados, incluidos 20 reutilizados. Los resultados son aproximaciones experimentales, no certificados de optimalidad ni cotizaciones de viaje.

**Palabras clave:** optimización, metaheurísticas, Rosenbrock, Rastrigin, TSP, PSO, DE, ACO.

## 2. Introducción y objetivos

La optimización permite seleccionar decisiones según un criterio cuantitativo. Los métodos de gradiente aprovechan información local, mientras las poblaciones de candidatos permiten explorar regiones distintas. Se comparan ambos enfoques en funciones con geometrías contrastantes y después en un problema discreto donde no existe un gradiente ordinario sobre las permutaciones.

El objetivo general es implementar, comparar y comprender seis aplicaciones algorítmicas bajo condiciones reproducibles. Los objetivos específicos son verificar gradientes, controlar evaluaciones, medir precisión y dispersión, construir una red vial dirigida, formular costos de desplazamiento, estudiar sensibilidad al valor del tiempo y evaluar críticamente las propuestas de IA.

## 3. Fundamentos matemáticos de la optimización continua

Se busca minimizar $f(x)$ para $x\in [l,u]^n$, con $n\in\{2,3\}$. Se utilizan las funciones clásicas de prueba descritas en el catálogo de Surjanovic y Bingham (s. f.).

### 3.1. Rosenbrock

$$
f(x)=\sum_{i=1}^{n-1}[100(x_{i+1}-x_i^2)^2+(1-x_i)^2].
$$

Dominio experimental: $[-5,10]^n$. El mínimo global es cero en $x=(1,\ldots,1)$, pues cada sumando es no negativo y todos se anulan allí. El gradiente tiene componentes:

$$
g_1=-400x_1(x_2-x_1^2)+2(x_1-1),
$$

$$
g_i=200(x_i-x_{i-1}^2)-400x_i(x_{i+1}-x_i^2)+2(x_i-1),\quad 1<i<n,
$$

$$
g_n=200(x_n-x_{n-1}^2).
$$

En dos dimensiones, la Hessiana en el mínimo es:

$$
H=\begin{pmatrix}802 & -400 \\ -400 & 200\end{pmatrix}
$$

Es definida positiva, pero sus autovalores son aproximadamente 1001,6 y 0,399, con condición cercana a 2508. La curvatura desigual explica el avance lento a lo largo del valle y la necesidad de controlar el paso. La convexidad local no implica convexidad global.

### 3.2. Rastrigin

$$
f(x)=10n+\sum_{i=1}^n[x_i^2-10\cos(2\pi x_i)].
$$

Dominio: $[-5.12,5.12]^n$. Cada término $x_i^2+10(1-\cos(2\pi x_i))$ es no negativo; el mínimo global único es cero en el origen.

$$
g_i=2x_i+20\pi\sin(2\pi x_i).
$$

La Hessiana diagonal tiene entradas $2+40\pi^2\cos(2\pi x_i)$, que cambian de signo. La función es separable y multimodal; los mínimos locales pueden atraer al descenso aun cuando el gradiente sea casi cero. No se presupone un conteo exacto de mínimos locales sin resolver las raíces de cada componente.

### 3.3. Verificación y costo equivalente

Se contrastaron los gradientes analíticos con diferencias centrales, $g_i\approx[f(x+he_i)-f(x-he_i)]/(2h)$, con $h=10^{-6}$. El costo de referencia es $C=N_f+2nN_g$. Se contabilizan las evaluaciones de función y gradiente por separado, incluyendo las pruebas de paso. Esta equivalencia es una convención experimental, no una medición del costo real del gradiente analítico.

### 3.4. Descenso de gradiente

$$
x_{k+1}=\Pi_{[l,u]^n}(x_k-\alpha_k\nabla f(x_k)).
$$

La proyección limita cada coordenada al dominio. La búsqueda de Armijo reduce el paso hasta obtener descenso suficiente; en forma proyectada se expresa como $f(y)\le f(x)+c\nabla f(x)^T(y-x)$, con $y$ el candidato proyectado. El paso inicial se configura por función (0,001 Rosenbrock y 0,01 Rastrigin). Se detiene por tolerancia, presupuesto o límite de iteraciones. La búsqueda de paso reduce el riesgo de divergencia, pero no garantiza alcanzar el mínimo global (Nocedal & Wright, 2006).

### 3.5. Algoritmo genético continuo

La población contiene 50 vectores. Se seleccionan padres por torneo de tres individuos; el cruzamiento aritmético combina coordenadas mediante $z=\lambda x+(1-\lambda)y$, y la mutación gaussiana perturba genes mediante $z_i\leftarrow z_i+\epsilon_i$, con $\epsilon_i\sim N(0,0.1^2)$. Las probabilidades de cruzamiento y mutación por gen son 0,9 y 0,1. Se recortan candidatos al dominio y se conserva un individuo élite. El método se relaciona con la selección y variación de los algoritmos genéticos (Holland, 1975).

### 3.6. Enjambre de partículas

$$
v_i^{k+1}=wv_i^k+c_1r_1\odot(p_i-x_i^k)+c_2r_2\odot(g-x_i^k),
$$

$$
x_i^{k+1}=\Pi(x_i^k+v_i^{k+1}).
$$

$p_i$ es la mejor posición individual y $g$ la mejor global del enjambre; los factores aleatorios son uniformes. Se usan 50 partículas, $w=0.729$, $c_1=c_2=1.49445$, y velocidades limitadas al 20 % de la amplitud del dominio. El intercambio de información acelera la explotación, pero puede reducir diversidad (Kennedy & Eberhart, 1995).

### 3.7. Evolución diferencial

Se usa DE/rand/1/bin con 50 individuos:

$$
v_i=x_{r_1}+F(x_{r_2}-x_{r_3}),\qquad F=0.8.
$$

$$
u_{ij}=\begin{cases}v_{ij}&r_j\le CR\text{ o }j=j_{rand}\\x_{ij}&\text{en otro caso}\end{cases},\quad CR=0.9.
$$

Se eligen tres índices distintos entre sí y del objetivo, se fuerza al menos una coordenada del mutante y se aplica selección voraz entre candidato y objetivo. Las diferencias de población adaptan la escala de búsqueda (Storn & Price, 1997).

## 4. Diseño experimental de la parte 1

Se realizaron 30 corridas por combinación de función, dimensión y algoritmo, con semillas 0–29: $2\times2\times4\times30=480$. El presupuesto máximo equivalente es 10000, la tolerancia interna es $10^{-6}$ y el éxito se define por $|f(x)-0|\le10^{-3}$. Las corridas pueden terminar antes del presupuesto. Se reporta desviación estándar muestral y tiempo de ejecución, que depende del hardware.

## 5. Resultados y discusión de la parte 1

La Tabla 1 presenta los resultados de las 16 configuraciones. La Tabla 2 separa las evaluaciones y permite comparar el esfuerzo efectivo. DE y PSO dominan en tasa de éxito global, aunque no en todas las configuraciones.

**Tabla 1. Estadísticas del valor objetivo (30 corridas por fila).**

| Función | n | Método | Media | DE estándar | Mediana | Mejor | Peor | Éxito % |
|---|---|---|---|---|---|---|---|---|
| rastrigin | 2 | DE | 4.678e-07 | 2.666e-07 | 4.2685e-07 | 2.9993e-08 | 9.7081e-07 | 100.00 |
| rastrigin | 2 | GA | 0.59698 | 0.88992 | 5.9566e-06 | 5.8819e-11 | 3.9798 | 56.67 |
| rastrigin | 2 | GD | 16.782 | 10.645 | 16.417 | 1.9899 | 33.828 | 0.00 |
| rastrigin | 2 | PSO | 4.4275e-07 | 2.8718e-07 | 4.2759e-07 | 1.3933e-08 | 9.3853e-07 | 100.00 |
| rastrigin | 3 | DE | 0.00063514 | 0.0024683 | 7.6476e-07 | 2.234e-07 | 0.013388 | 86.67 |
| rastrigin | 3 | GA | 1.3266 | 1.1489 | 0.99497 | 3.8629e-09 | 3.9798 | 30.00 |
| rastrigin | 3 | GD | 25.504 | 11.901 | 24.376 | 4.9748 | 49.747 | 0.00 |
| rastrigin | 3 | PSO | 0.066333 | 0.25243 | 7.7574e-07 | 9.2663e-08 | 0.99501 | 93.33 |
| rosenbrock | 2 | DE | 5.3481e-07 | 3.0628e-07 | 4.9133e-07 | 1.0555e-08 | 9.758e-07 | 100.00 |
| rosenbrock | 2 | GA | 0.26019 | 0.71219 | 0.023967 | 1.044e-07 | 3.7246 | 30.00 |
| rosenbrock | 2 | GD | 3.5619 | 3.9798 | 4.1783 | 0.0015028 | 14.408 | 0.00 |
| rosenbrock | 2 | PSO | 5.2036e-07 | 2.4529e-07 | 4.7219e-07 | 4.3692e-08 | 9.9468e-07 | 100.00 |
| rosenbrock | 3 | DE | 5.4896e-07 | 2.7513e-07 | 5.9809e-07 | 2.5182e-08 | 9.6702e-07 | 100.00 |
| rosenbrock | 3 | GA | 1.3396 | 1.8008 | 0.575 | 9.1495e-05 | 6.1144 | 3.33 |
| rosenbrock | 3 | GD | 1.8225 | 3.1432 | 0.091283 | 0.028579 | 11.879 | 0.00 |
| rosenbrock | 3 | PSO | 0.060248 | 0.16084 | 0.012624 | 7.2343e-06 | 0.65348 | 13.33 |

*Fuente: resultados/parte_1/resumen_estadistico.csv.*

**Tabla 2. Evaluaciones y tiempo medios.**

| Función | n | Método | Nf | Ng | Costo equivalente | Segundos |
|---|---|---|---|---|---|---|
| rastrigin | 2 | DE | 4125.00 | 0.00 | 4125.00 | 0.51 |
| rastrigin | 2 | GA | 6852.83 | 0.00 | 6852.83 | 0.91 |
| rastrigin | 2 | GD | 1504.93 | 752.87 | 4516.40 | 0.13 |
| rastrigin | 2 | PSO | 3250.00 | 0.00 | 3250.00 | 0.10 |
| rastrigin | 3 | DE | 9463.33 | 0.00 | 9463.33 | 1.17 |
| rastrigin | 3 | GA | 8620.10 | 0.00 | 8620.10 | 1.10 |
| rastrigin | 3 | GD | 1564.20 | 782.47 | 6259.00 | 0.13 |
| rastrigin | 3 | PSO | 5826.67 | 0.00 | 5826.67 | 0.18 |
| rosenbrock | 2 | DE | 3485.00 | 0.00 | 3485.00 | 0.46 |
| rosenbrock | 2 | GA | 9074.17 | 0.00 | 9074.17 | 1.35 |
| rosenbrock | 2 | GD | 3262.90 | 1684.13 | 9999.43 | 0.34 |
| rosenbrock | 2 | PSO | 4906.67 | 0.00 | 4906.67 | 0.16 |
| rosenbrock | 3 | DE | 6821.67 | 0.00 | 6821.67 | 0.88 |
| rosenbrock | 3 | GA | 9997.00 | 0.00 | 9997.00 | 1.32 |
| rosenbrock | 3 | GD | 1819.67 | 1363.17 | 9998.67 | 0.22 |
| rosenbrock | 3 | PSO | 10000.00 | 0.00 | 10000.00 | 0.28 |

*Fuente: resultados/parte_1/resumen_estadistico.csv.*

En Rosenbrock 2D, PSO y DE lograron 100 % de éxito; DE necesitó en promedio 3485 evaluaciones frente a 4906,67 de PSO. En 3D, DE conservó el 100 %, mientras PSO cayó a 13,33 % y agotó el presupuesto. El valle curvado exige coordinación entre variables; el gradiente local puede progresar sin llegar al umbral dentro del presupuesto. En Rastrigin 2D ambos métodos lograron 100 %, pero PSO utilizó menos evaluaciones. En 3D PSO obtuvo 93,33 % y DE 86,67 %: no existe un ganador universal. El GA mostró menor éxito, compatible con pérdida de diversidad y una mutación de escala fija; esta explicación es una hipótesis, no una medición directa de diversidad.

GD obtuvo cero éxitos en estas condiciones, lo que no implica que el método sea inútil: su tiempo medio fue bajo y su comportamiento depende de la inicialización, paso y condicionamiento. En Rastrigin, terminar por gradiente pequeño puede indicar un mínimo local. En Rosenbrock, el presupuesto equivalente penaliza las evaluaciones de gradiente. No se puede extrapolar a otros presupuestos o ajustes.

Las Figuras 1–4 ilustran las trayectorias de GD y PSO en ambas funciones (semilla 42). Las curvas de nivel permiten interpretar la búsqueda local frente a la poblacional.

**Figura 1. Evolución de gradiente en rosenbrock 2D.**

![Evolución de gradiente en rosenbrock 2D](../animaciones/parte_1/gradiente_rosenbrock_2d.gif)

*Fuente: elaboración propia a partir de los experimentos del repositorio.*

**Figura 2. Evolución de gradiente en rastrigin 2D.**

![Evolución de gradiente en rastrigin 2D](../animaciones/parte_1/gradiente_rastrigin_2d.gif)

*Fuente: elaboración propia a partir de los experimentos del repositorio.*

**Figura 3. Evolución de pso en rosenbrock 2D.**

![Evolución de pso en rosenbrock 2D](../animaciones/parte_1/pso_rosenbrock_2d.gif)

*Fuente: elaboración propia a partir de los experimentos del repositorio.*

**Figura 4. Evolución de pso en rastrigin 2D.**

![Evolución de pso en rastrigin 2D](../animaciones/parte_1/pso_rastrigin_2d.gif)

*Fuente: elaboración propia a partir de los experimentos del repositorio.*

## 6. Formulación del problema del viajero

Se consideran 47 capitales peninsulares, excluyendo las insulares y las ciudades autónomas. Madrid se fija como origen sin restringir los ciclos posibles, pues cualquier ciclo puede rotarse. Para una permutación $\pi$ de las ciudades con $\pi_0=\text{Madrid}$ y $\pi_{47}=\pi_0$:

$$
\min_\pi Z(\pi;H)=\sum_{k=0}^{46} C_{\pi_k,\pi_{k+1}}(H),
$$

$$
C_{ij}(H)=HT_{ij}+\frac{qp}{100}D_{ij}+P_{ij}.
$$

$T$ está en horas, $D$ en km, $q$ en L/100 km, $p$ en EUR/L y $P$ en EUR. El costo es dirigido: $C_{ij}$ no necesariamente coincide con $C_{ji}$. El espacio contiene $46!$ órdenes posibles; los algoritmos heurísticos no certifican el óptimo global.

## 7. Datos, red vial y modelo económico

La Tabla 3 resume los insumos. Las coordenadas se obtuvieron mediante Nominatim y las matrices de referencia mediante OSRM (OpenStreetMap contributors, s. f.; Project OSRM, s. f.; Nominatim, s. f.). La instantánea de Geofabrik (s. f.) tiene fecha 4 de diciembre de 2026. Los datos de consulta individuales están en `coordenadas.csv` y los metadatos OSRM. Las fechas exactas de las consultas web de tarifas y combustible deben cotejarse con los archivos originales antes de publicar.

**Tabla 3. Parámetros económicos y fuentes.**

| Insumo | Valor | Procedencia |
|---|---|---|
| Vehículo | Toyota Corolla Hatchback Hybrid 140 | Toyota España (s. f.); consulta registrada 05/12/2026 |
| Consumo | 4,7 L/100 km | Parámetro registrado; homologación específica por comprobar |
| Combustible | Gasolina 95; 1,773 EUR/L | MITECO; referencia octubre 2026, consulta registrada 05/12/2026; cifra por cotejar |
| Valor horario | 20 EUR/h | Supuesto experimental |
| Peajes | Estimados | Etiquetas OSM y asignación monetaria provisional |

*Fuente: configuración y documentación del proyecto. Las cifras de consumo y combustible son las usadas en los cálculos, no una verificación independiente de las publicaciones originales.*

### 7.1. Construcción del grafo

Se extrajeron carreteras motorway, trunk, primary, secondary, tertiary y sus enlaces, respetando sentidos y restricciones básicas de acceso. Se conservaron intersecciones y extremos, agregando segmentos intermedios mediante distancias de Haversine. El tiempo de cada arista es longitud dividida por velocidad etiquetada o velocidad supuesta por categoría. El grafo dirigido resultante se resume en la Tabla 4.

**Tabla 4. Tamaño y conectividad de la red.**

| Indicador | Cantidad |
|---|---|
| Vías extraídas | 725584 |
| Nodos originales | 7101508 |
| Nodos reducidos | 683899 |
| Aristas | 1165746 |
| Mayor componente fuertemente conexa | 652492 |
| Capitales conectadas | 47 |
| Pares dirigidos | 2162 |
| Pares con peaje estimado positivo | 968 |

*Fuente: registros de ejecución y README del proyecto.*

Cada capital se asoció al nodo más cercano dentro de la mayor componente fuertemente conexa; el máximo desplazamiento de asociación registrado fue 1,164 km. Este enlace geométrico no representa un trayecto urbano incluido en los costos. Dijkstra (1959) obtiene caminos de tiempo mínimo estimado sobre aristas no negativas mediante la relajación $d(v)\leftarrow\min(d(v),d(u)+w_{uv})$. Se guardaron las aristas de cada camino para identificar peajes. No se optimizan alternativas viales según el valor horario: solo se optimiza la permutación de capitales.

### 7.2. Calibración

La comparación de 2162 pares frente a OSRM produjo un error porcentual absoluto medio de distancia de 1,36 %, con casos extremos de 41,88 %. Las diferencias pueden deberse a cobertura y elección de ruta; no se verificó la causa de cada caso. Los tiempos locales subestimaban la referencia en aproximadamente 20,92 %. Se separaron pares no ordenados en entrenamiento (1728 direcciones) y prueba (434), con semilla 42. El factor de calibración fue la mediana de $T_{OSRM}/T_{local}$ en entrenamiento: 1,26176189. El MAPE de prueba pasó de 20,87 % a 1,83 %, y el MAE de 1,240 a 0,090 horas. La calibración aproxima OSRM, no tiempos observados en carretera; un factor uniforme no cambia los caminos seleccionados.

### 7.3. Peajes

Se identificaron tramos con `toll=yes` mediante los identificadores de las vías realmente recorridas en el grafo. Se agruparon 139 tramos dirigidos únicos. Para 54 se emplearon asignaciones provisionales por carretera o prorrateos; para los 85 restantes se utilizó una tasa experimental uniforme de 0,154906 EUR/km derivada de las asignaciones previas. La tabla `asignacion_tramos_peajes_final.csv` conserva método y observaciones. No se trata de tarifas verificadas entrada–salida; pueden existir rampas duplicadas, vías liberadas o etiquetas desactualizadas. Los 968 pares positivos y el máximo de 51,69 EUR describen la matriz estimada, no los cobros reales. La Agencia Estatal Boletín Oficial del Estado (s. f.) y el Ministerio para la Transición Ecológica y el Reto Demográfico (s. f.) son portales de referencia; no se atribuye una tarifa concreta a una resolución sin cotejarla.

Con los parámetros de la Tabla 3, $C_{ij}=20T_{ij}+0.083331D_{ij}+P_{ij}$. El consumo es constante y no incorpora tráfico, pendientes, paradas ni variaciones de precio.

## 8. Algoritmos combinatorios

### 8.1. Genético para TSP

Cada individuo es una permutación con Madrid fijo. Se selecciona el ganador de un torneo de cinco por menor costo. El cruzamiento OX conserva un segmento del primer padre y rellena las posiciones restantes siguiendo el orden circular del segundo, omitiendo ciudades usadas. La mutación invierte un segmento $[a,b]$ de posiciones distintas de Madrid. El elitismo conserva el mejor individuo. Se emplean 100 individuos, probabilidad de cruzamiento 0,9 y de mutación 0,2. Se valida la permutación y se contabiliza cada evaluación nueva, sin reevaluar el élite. El último lote puede ser parcial para respetar el presupuesto.

### 8.2. Colonia de hormigas

El algoritmo Ant System utiliza feromonas dirigidas y heurística inversa al costo (Dorigo et al., 1996). Para una hormiga en $i$ con conjunto de ciudades no visitadas $U$:

$$
p_{ij}=\frac{\tau_{ij}^{\alpha}\eta_{ij}^{\beta}}{\sum_{k\in U}\tau_{ik}^{\alpha}\eta_{ik}^{\beta}},\qquad \eta_{ij}=1/\max(C_{ij},10^{-12}).
$$

$$
\tau_{ij}\leftarrow(1-\rho)\tau_{ij}+\sum_{a:(i,j)\in\pi_a}\frac{Q}{\max(Z(\pi_a),10^{-12})}.
$$

Se usan 50 hormigas, $\alpha=1$, $\beta=3$, $\rho=0.2$, $Q=100$. Se incluye la arista de regreso a Madrid y no se deposita automáticamente en el sentido inverso. Se vectoriza la construcción de rutas mediante máscaras de disponibilidad y muestreo acumulado. La vectorización reduce sobrecarga, sin garantizar la misma secuencia aleatoria que la versión escalar.

## 9. Diseño experimental y resultados del TSP

Se ejecutaron 30 semillas (0–29) por algoritmo con 50000 evaluaciones cada una: tres millones de evaluaciones en el escenario principal. El escenario preliminar sin peajes usa matrices OSRM; el definitivo usa distancias locales, tiempos calibrados y peajes estimados. Por tanto, no es válido atribuir toda diferencia entre escenarios al peaje.

La Tabla 5 presenta los resultados definitivos. La Figura 5 muestra la convergencia media y dispersión; la Figura 6 muestra la distribución final. La Figura 7 compara la composición económica de las mejores soluciones.

**Tabla 5. Resultados principales del TSP (30 corridas por algoritmo).**

| Método | Media EUR | DE estándar | Mediana | Mejor | Peor | km medios | h medias | s medios |
|---|---|---|---|---|---|---|---|---|
| ACO | 2248.23 | 29.07 | 2248.62 | 2176.76 | 2310.55 | 6667.19 | 81.57 | 19.45 |
| GA | 2256.86 | 65.19 | 2235.12 | 2171.67 | 2451.75 | 6621.33 | 81.92 | 20.03 |

*Fuente: resultados/parte_2/con_peajes/resumen_estadistico.csv.*

**Figura 5. Convergencia por evaluaciones.**

![Convergencia por evaluaciones](../resultados/parte_2/graficas/01_convergencia.png)

*Fuente: elaboración propia a partir de los experimentos del repositorio.*

**Figura 6. Distribución de costos finales.**

![Distribución de costos finales](../resultados/parte_2/graficas/02_boxplot_costos.png)

*Fuente: elaboración propia a partir de los experimentos del repositorio.*

**Figura 7. Composición del costo.**

![Composición del costo](../resultados/parte_2/graficas/04_composicion_costos.png)

*Fuente: elaboración propia a partir de los experimentos del repositorio.*

La Tabla 6 desglosa las mejores corridas. ACO obtuvo un costo medio 8,63 EUR menor y una desviación estándar aproximadamente 55,4 % inferior, pero GA obtuvo el mínimo observado. La mediana de GA también fue menor; no se establece superioridad estadística ni optimalidad global.

**Tabla 6. Mejores soluciones observadas.**

| Método | Semilla | km | h | Litros | Combustible EUR | Tiempo EUR | Peajes EUR | Total EUR |
|---|---|---|---|---|---|---|---|---|
| aco | 28 | 6466.22 | 79.40 | 303.91 | 538.84 | 1588.02 | 49.91 | 2176.76 |
| genetico | 13 | 6340.81 | 79.16 | 298.02 | 528.39 | 1583.28 | 60.01 | 2171.67 |

*Fuente: resultados individuales del escenario definitivo.*

La Figura 8 compara las rutas esquemáticas. Las Figuras 9 y 10 muestran la evolución con semilla 42; no corresponden necesariamente a las mejores semillas de la Tabla 6. Los costos finales de estas animaciones son 2223,29 y 2278,49 EUR, respectivamente.

**Figura 8. Comparación de mejores recorridos.**

![Comparación de mejores recorridos](../resultados/parte_2/graficas/09_comparacion_rutas.png)

*Fuente: elaboración propia a partir de los experimentos del repositorio.*

**Figura 9. Evolución geográfica del genético.**

![Evolución geográfica del genético](../animaciones/parte_2/evolucion_genetico.gif)

*Fuente: elaboración propia a partir de los experimentos del repositorio.*

**Figura 10. Evolución geográfica de ACO.**

![Evolución geográfica de ACO](../animaciones/parte_2/evolucion_aco.gif)

*Fuente: elaboración propia a partir de los experimentos del repositorio.*

Cartografía de las Figuras 9 y 10: Natural Earth (s. f.), escala 1:50 millones. Las líneas muestran el orden de visita, no el trazado exacto de las carreteras.

## 10. Análisis de sensibilidad

Se utilizaron diez semillas por algoritmo para cada valor de H (0, 5, 10, 15, 20, 30, 50, 75 y 100 EUR/h). De los 180 resultados, 20 se reutilizaron del escenario base. La Tabla 7 muestra costos, tiempos, distancias y peajes medios. Las Figuras 11–14 ilustran las tendencias.

**Tabla 7. Sensibilidad al valor horario.**

| H EUR/h | Método | Costo medio EUR | DE estándar | Mejor EUR | km medios | h medias | Peaje medio EUR |
|---|---|---|---|---|---|---|---|
| 0 | aco | 579.23 | 3.29 | 572.10 | 6404.87 | 79.34 | 45.51 |
| 0 | genetico | 598.29 | 12.64 | 578.04 | 6952.60 | 86.87 | 18.92 |
| 5 | aco | 995.02 | 7.65 | 983.80 | 6520.60 | 80.49 | 49.22 |
| 5 | genetico | 1006.17 | 22.69 | 973.82 | 6604.11 | 82.25 | 44.58 |
| 10 | aco | 1413.95 | 14.68 | 1382.89 | 6588.95 | 81.02 | 54.64 |
| 10 | genetico | 1422.77 | 54.62 | 1354.76 | 6620.43 | 82.24 | 48.70 |
| 15 | aco | 1834.61 | 19.17 | 1809.72 | 6631.19 | 81.50 | 59.59 |
| 15 | genetico | 1834.12 | 50.21 | 1750.61 | 6601.47 | 81.59 | 60.15 |
| 20 | aco | 2263.95 | 24.82 | 2234.17 | 6711.08 | 82.15 | 61.62 |
| 20 | genetico | 2253.02 | 71.44 | 2210.47 | 6598.84 | 81.93 | 64.50 |
| 30 | aco | 3092.76 | 38.55 | 3009.14 | 6724.65 | 82.19 | 66.71 |
| 30 | genetico | 3062.51 | 108.30 | 2914.85 | 6575.23 | 81.42 | 72.07 |
| 50 | aco | 4726.13 | 48.17 | 4650.43 | 6712.44 | 81.94 | 69.72 |
| 50 | genetico | 4608.66 | 28.73 | 4576.79 | 6439.61 | 79.89 | 77.46 |
| 75 | aco | 6728.54 | 88.49 | 6571.90 | 6657.86 | 81.24 | 80.53 |
| 75 | genetico | 6648.96 | 170.31 | 6471.11 | 6467.24 | 80.42 | 78.85 |
| 100 | aco | 8786.97 | 88.81 | 8581.71 | 6693.03 | 81.44 | 85.10 |
| 100 | genetico | 8720.79 | 227.35 | 8299.44 | 6541.98 | 80.95 | 80.19 |

*Fuente: resultados/parte_2/sensibilidad/resumen_sensibilidad.csv.*

**Figura 11. Sensibilidad del costo.**

![Sensibilidad del costo](../resultados/parte_2/graficas/05_sensibilidad_costos.png)

*Fuente: elaboración propia a partir de los experimentos del repositorio.*

**Figura 12. Sensibilidad de la distancia.**

![Sensibilidad de la distancia](../resultados/parte_2/graficas/06_sensibilidad_distancia.png)

*Fuente: elaboración propia a partir de los experimentos del repositorio.*

**Figura 13. Sensibilidad del tiempo.**

![Sensibilidad del tiempo](../resultados/parte_2/graficas/07_sensibilidad_tiempo.png)

*Fuente: elaboración propia a partir de los experimentos del repositorio.*

**Figura 14. Sensibilidad de los peajes.**

![Sensibilidad de los peajes](../resultados/parte_2/graficas/08_sensibilidad_peajes.png)

*Fuente: elaboración propia a partir de los experimentos del repositorio.*

Para una ruta fija, $Z(H)=B+HT$, donde $B$ suma combustible y peajes. Dos rutas con tiempos distintos se cruzan en $H^*=(B_2-B_1)/(T_1-T_2)$. El óptimo exacto sobre un conjunto fijo sería la envolvente inferior de rectas, no decreciente y cóncava para tiempos positivos. El tiempo de una solución óptima no aumentaría al incrementar H. Las medias experimentales no tienen esa garantía, pues las metaheurísticas encuentran aproximaciones distintas.

El orden de visita cambia entre las soluciones encontradas al variar H. La primera transición observada se estudia entre 0 y 5 EUR/h; no se puede afirmar que 5 sea el umbral exacto del óptimo global, pues no se exploró todo el intervalo ni se certificaron las soluciones. A valores altos el tiempo domina el costo; los peajes medios aumentan en general. La selección de carreteras permanece fija, por lo que el análisis no demuestra que el vendedor elija autopistas alternativas al modificar H.

## 11. Reproducibilidad

El repositorio contiene código, dependencias fijadas, semillas, coordenadas y matrices de componentes. En Windows CMD:

```cmd
 git clone https://github.com/BloodHoof131/trabajo_optimizacion.git
 cd trabajo_optimizacion
 py -3.14 -m venv .venv
 .venv\Scripts\activate
 py -m pip install -r requirements.txt
 py -m pip check
 py main.py demo
```

La demostración se ejecutó en un clon limpio en el mismo equipo (Windows 10, AMD A10-9600P, 12 GB RAM, Python 3.14.4) en 12,73 segundos, inferior al límite de 120. Falta la prueba en una máquina distinta y la comprobación del clon posterior al último commit. Los comandos `py main.py parte1`, `py main.py parte2` y `py main.py todo` ejecutan las etapas documentadas. Los parámetros se modifican en los archivos de configuración. La parte 2 reutiliza resultados existentes; para repetir con parámetros distintos se deben respaldar los resultados y usar directorios limpios. La optimización no requiere internet; los mapas HTML sí requieren teselas externas. Los GIF usan cartografía local. La reconstrucción vial completa requiere la instantánea original y no es necesaria para reproducir la optimización.

## 12. Uso de inteligencia artificial

Se utilizó IA conversacional para comprender conceptos, proponer código, depurar, diseñar pruebas y redactar documentación. Las propuestas se contrastaron mediante diferencias finitas, pruebas de permutaciones, presupuestos, consistencia de costos y comparaciones de matrices. La IA no constituye una fuente primaria de tarifas ni una prueba de convergencia. El autor debe poder explicar y modificar cada algoritmo durante la sustentación.

Los principales tipos de solicitudes fueron implementación de algoritmos, diagnóstico de errores de ejecución, procesamiento de datos viales y generación de visualizaciones. Estas son descripciones temáticas, no transcripciones literales de prompts.

## 13. Cacería de la alucinación

El enunciado exige cinco hallazgos genuinos de al menos tres categorías y seis campos por hallazgo. Se documentan a continuación incidentes registrados; cuando no se dispone de la conversación original se indica expresamente. No se presentan reconstrucciones como citas literales.

### Hallazgo 1. Paso fijo inestable (código / método numérico)

**Prompt literal y respuesta original:** pendientes de recuperar del historial inicial. **Incidente:** la primera implementación con paso fijo produjo posición `[nan nan]`, valor `nan` y 10000 iteraciones en Rosenbrock 2D. **Sospecha:** el objetivo debía ser finito y no negativo. **Evidencia:** salida de ejecución registrada; el gradiente puede crecer rápidamente fuera del valle. **Corrección:** búsqueda de paso, proyección y control del presupuesto. **Lección:** comprobar finitud, descenso y dominio en cada actualización.

### Hallazgo 2. Doble conteo de segmentos de peaje (datos / código)

**Prompt literal y respuesta original:** pendientes de recuperar. **Incidente:** la suma de coincidencias geométricas de vías paralelas estimó 155,02 km de peaje para A Coruña–Pontevedra, sobre un trayecto de 138,34 km. **Sospecha y evidencia:** la longitud de la unión de subtramos no puede superar la longitud total. **Corrección:** unión de geometrías y posteriormente identificación por aristas del grafo local. **Lección:** verificar invariantes y evitar sumar intersecciones superpuestas.

### Hallazgo 3. Exclusión de peajes no soportada por el servidor (datos / código)

**Prompt literal y respuesta original:** pendientes de recuperar. **Incidente:** se propuso usar `exclude=toll` en el servicio público OSRM. **Evidencia:** HTTP 400, `Exclude flag combination is not supported.` **Corrección:** abandonar esa dependencia y construir una red local. **Lección:** comprobar capacidades de la instancia concreta antes de diseñar el flujo de datos.

### Hallazgo 4. Error aritmético en una tasa provisional (matemáticas)

**Prompt literal y respuesta original:** pendientes de recuperar. **Incidente:** se indicó 0,11440914 EUR/km al aplicar factores 1,02 y 1,21 a 0,0927. **Evidencia:** $0.0927\times1.02\times1.21=0.11441034$. **Corrección:** utilizar el producto correcto. **Lección:** reproducir cálculos con código y verificar por separado la validez de las tarifas de partida; el cálculo correcto no valida la fuente.

### Hallazgo 5. Diagnóstico de historial de rutas (código)

**Prompt literal:** `Escenario: red vial local, tiempos calibrados y peajes estimados.` seguido de la traza que termina en `KeyError: 'historial_rutas'`. **Respuesta relevante:** «Acabo de comprobar los archivos corregidos y ambos contienen `historial_rutas`. Por tanto, lo más probable es que estés ejecutando alguna versión anterior.» **Sospecha:** la traza demuestra que la clave no llegó al generador, pero no demuestra por sí sola qué versión se ejecutó. **Evidencia:** al inspeccionar el código pegado después, se observó que faltaba la inicialización de `historial_costos` y que ACO aún no registraba rutas. **Corrección:** conservar los tres historiales sincronizados y devolverlos; la ejecución posterior generó ambos GIF con 78 y 10 cuadros. **Lección:** inspeccionar la implementación realmente ejecutada antes de atribuir la causa. El prompt completo con traza debe adjuntarse desde el historial para cumplir el requisito literal.

### Verificaciones adicionales y alcance de la evidencia

Se verificaron gradientes, presupuesto, rutas válidas, consistencia de costos, monotonía del mejor valor y calibración con pares reservados. Los incidentes anteriores son registros de desarrollo, pero los cuatro primeros todavía carecen de transcripciones originales en este documento. No deben presentarse como cinco fichas completas verificadas hasta recuperar dichas evidencias. Si no se recuperan, se conservarán como verificaciones documentadas, tal como permite el enunciado.

## 14. Conclusiones

DE fue el método más robusto globalmente en las funciones y presupuestos evaluados; PSO fue competitivo y obtuvo mejores tasas en Rastrigin 3D. El descenso de gradiente mostró las limitaciones de la búsqueda local y del condicionamiento bajo el presupuesto elegido. En el TSP, ACO ofreció menor media y dispersión, mientras GA produjo el menor costo individual. El valor horario modifica las preferencias entre recorridos, pero los umbrales exactos no se certificaron. La red vial local mejora la trazabilidad respecto a una matriz puramente euclidiana, aunque las simplificaciones, tiempos calibrados y peajes estimados limitan la interpretación económica. La reproducibilidad y las verificaciones son indispensables para distinguir resultados experimentales de afirmaciones no comprobadas.

## 15. Referencias

Dijkstra, E. W. (1959). A note on two problems in connexion with graphs. *Numerische Mathematik, 1*, 269–271. https://doi.org/10.1007/BF01386390

Dorigo, M., Maniezzo, V., & Colorni, A. (1996). Ant system: Optimization by a colony of cooperating agents. *IEEE Transactions on Systems, Man, and Cybernetics, Part B (Cybernetics), 26*(1), 29–41. https://doi.org/10.1109/3477.484436

Geofabrik. (s. f.). *Spain: OpenStreetMap data extracts*. https://download.geofabrik.de/europe/spain.html

Holland, J. H. (1975). *Adaptation in natural and artificial systems*. University of Michigan Press.

Kennedy, J., & Eberhart, R. (1995). Particle swarm optimization. En *Proceedings of ICNN'95—International Conference on Neural Networks* (Vol. 4, pp. 1942–1948). IEEE. https://doi.org/10.1109/ICNN.1995.488968

Natural Earth. (s. f.). *Admin 0 – Countries, 1:50m*. https://www.naturalearthdata.com/

Nocedal, J., & Wright, S. J. (2006). *Numerical optimization* (2.ª ed.). Springer. https://doi.org/10.1007/978-0-387-40065-5

Nominatim. (s. f.). *Nominatim*. https://nominatim.org/

OpenStreetMap contributors. (s. f.). *OpenStreetMap*. https://www.openstreetmap.org/ — © OpenStreetMap contributors; ODbL: https://www.openstreetmap.org/copyright

Project OSRM. (s. f.). *Open Source Routing Machine*. https://project-osrm.org/

Storn, R., & Price, K. (1997). Differential evolution – A simple and efficient heuristic for global optimization over continuous spaces. *Journal of Global Optimization, 11*, 341–359. https://doi.org/10.1023/A:1008202821328

Surjanovic, S., & Bingham, D. (s. f.). *Virtual library of simulation experiments: Test functions and datasets*. Simon Fraser University. https://www.sfu.ca/~ssurjano/optimization.html

Toyota España. (s. f.). *Toyota Corolla*. https://www.toyota.es/coches/corolla

Ministerio para la Transición Ecológica y el Reto Demográfico. (s. f.). *Portal institucional*. https://www.miteco.gob.es/

Agencia Estatal Boletín Oficial del Estado. (s. f.). *Boletín Oficial del Estado*. https://www.boe.es/

<!-- NOTA EDITORIAL: antes de publicar, comprobar DOI y datos bibliográficos, sustituir portales genéricos de Toyota/MITECO/BOE por documentos específicos consultados y fechas verificadas, recuperar prompts literales y evidencias, verificar rutas de imágenes en el repositorio y habilitar renderizado matemático en GitHub Pages. Confirmar autorización de modalidad individual y prueba en otro computador. -->
