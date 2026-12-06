
# Configuracion del vehiculo

VEHICULO = {
    "marca": "Toyota",
    "modelo": "Corolla Hatchback Hybrid 140",
    "anio": 2026,
    "combustible": "Gasolina 95",
    "consumo_l_100km": 4.7,
    "capacidad_deposito_l": 43,
    "fuente": (
        "https://www.toyota.es/coches/corolla"
    ),
    "fecha_consulta": "2026-12-05"
}


# Configuracion del combustible

COMBUSTIBLE = {
    "tipo": "Gasolina 95",
    "precio_eur_litro": 1.773,
    "periodo_referencia": "2026-10",
    "fecha_consulta": "2026-12-05",
    "fuente": (
        "Ministerio para la Transicion Ecologica "
        "y el Reto Demografico de Espana"
    ),
    "url": (
        "https://www.miteco.gob.es/content/dam/"
        "miteco/es/energia/files-1/petroleo/"
        "Informes/InformesMensuales/"
        "DatosBibliotecaConsumer/2026/"
        "Octubre%202026.pdf"
    )
}


# Valor economico del tiempo

VALOR_HORA_BASE = 20.0

VALORES_HORA_SENSIBILIDAD = [
    0,
    5,
    10,
    15,
    20,
    30,
    50,
    75,
    100
]


# Configuracion experimental

SEMILLAS = list(range(30))

PRESUPUESTO_MAXIMO = 50000


# Algoritmo genetico

PARAMETROS_GENETICO = {
    "tamano_poblacion": 100,
    "prob_cruzamiento": 0.9,
    "prob_mutacion": 0.2,
    "tamano_torneo": 5
}


# Colonia de hormigas

PARAMETROS_ACO = {
    "numero_hormigas": 50,
    "alpha": 1.0,
    "beta": 3.0,
    "rho": 0.2,
    "Q": 100.0
}
