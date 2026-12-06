
FECHA_CONSULTA = "2026-12-06"
ANIO_TARIFAS = 2026

IVA = 0.21
INCREMENTO_SEITT = 0.02
TARIFA_SEITT_2025 = 0.0927

TARIFA_SEITT_2026 = (
    TARIFA_SEITT_2025
    * (1 + INCREMENTO_SEITT)
    * (1 + IVA)
)

TARIFAS_POR_KM = {
    "R-2": TARIFA_SEITT_2026,
    "R-3": TARIFA_SEITT_2026,
    "R-4": TARIFA_SEITT_2026,
    "AP-36": TARIFA_SEITT_2026
}

TARIFAS_AP66 = {
    ("Campomanes", "Oblanca"): 5.90,
    ("Campomanes", "La Magdalena"): 10.20,
    ("Campomanes", "Leon"): 16.20,
    ("Oblanca", "La Magdalena"): 4.30,
    ("Oblanca", "Leon"): 10.30,
    ("La Magdalena", "Leon"): 6.30
}

TARIFAS_AP51 = {
    ("Villacastin", "Vicolozano"): 1.75
}

TARIFAS_AP61 = {
    ("El Espinar", "Segovia"): 2.95,
    ("El Espinar", "Otero de Herreros"): 0.85,
    ("El Espinar", "Ortigosa"): 1.45,
    ("El Espinar", "Hontoria"): 2.95
}

FUENTES = {
    "SEITT": (
        "https://www.boe.es/diario_boe/"
        "txt.php?id=BOE-A-2025-25961"
    ),
    "SEITT_BASE": (
        "https://www.boe.es/diario_boe/"
        "txt.php?id=BOE-A-2024-26469"
    ),
    "AP-66": (
        "https://cdnfomento.blob.core.windows.net/"
        "portal-web-transportes/carreteras/"
        "nuestrared/autopistaspeaje/peajes-actuales/"
        "autopista-ap-66%2C-campomanes---leon-2026.pdf"
    ),
    "AP-51": (
        "https://cdnfomento.blob.core.windows.net/"
        "portal-web-transportes/carreteras/"
        "nuestrared/autopistaspeaje/peajes-actuales/"
        "autopista-ap-51%2C-conexion-ap-6---avila-2026.pdf"
    ),
    "AP-61": (
        "https://cdnfomento.blob.core.windows.net/"
        "portal-web-transportes/carreteras/"
        "nuestrared/autopistaspeaje/peajes-actuales/"
        "autopista-ap-61%2C-conexion-ap-6---segovia-2026.pdf"
    )
}


def obtener_tarifa_seitt(referencia, distancia_km):

    if distancia_km < 0:
        raise ValueError("Distancia negativa")

    if referencia not in TARIFAS_POR_KM:
        raise ValueError(
            f"Tarifa no disponible: {referencia}"
        )

    return distancia_km * TARIFAS_POR_KM[referencia]


TARIFAS_AP6 = {
    ("Villalba", "San Rafael"): 5.65,
    ("Villalba", "Villacastin"): 10.10,
    ("Villalba", "Adanero"): 15.70,
    ("San Rafael", "Villacastin"): 3.20,
    ("San Rafael", "Adanero"): 9.05,
    ("Villacastin", "Adanero"): 4.65
}

TARIFAS_AP15 = {
    ("Irurzun", "Pamplona"): 2.65,
    ("Irurzun", "Tafalla"): 7.20,
    ("Irurzun", "Marcilla"): 10.65,
    ("Irurzun", "AP-68"): 14.05,
    ("Pamplona", "Tafalla"): 4.55,
    ("Pamplona", "Marcilla"): 8.00,
    ("Pamplona", "AP-68"): 11.40,
    ("Tafalla", "Marcilla"): 3.45,
    ("Tafalla", "AP-68"): 6.85,
    ("Marcilla", "AP-68"): 3.45
}

FUENTES.update({
    "AP-6": (
        "https://cdn.transportes.gob.es/"
        "portal-web-transportes/carreteras/"
        "nuestrared/autopistaspeaje/peajes-actuales/"
        "autopista-ap-6%2C-villalba---adanero-2026.pdf"
    ),
    "AP-15": (
        "https://www.audenasa.es/storage/"
        "Tarifas-2026-Recorrido.pdf"
    )
})


def consultar_tarifa(tabla, origen, destino):

    if origen == destino:
        return 0.0

    if (origen, destino) in tabla:
        return tabla[(origen, destino)]

    if (destino, origen) in tabla:
        return tabla[(destino, origen)]

    raise ValueError(
        f"Tarifa desconocida: {origen} - {destino}"
    )


FUENTES.update({
    "AP-9": (
        "https://cdn.transportes.gob.es/"
        "portal-web-transportes/carreteras/"
        "nuestrared/autopistaspeaje/peajes-actuales/"
        "autopista-ap-9%2C-ferrol---frontera-portuguesa-2026.pdf"
    ),
    "AP-53": (
        "https://cdn.transportes.gob.es/"
        "portal-web-transportes/carreteras/"
        "nuestrared/autopistaspeaje/peajes-actuales/"
        "autopista-ap-53%2C-santiago---alto-de-santo-domingo-2026.pdf"
    ),
    "AP-71": (
        "https://www.autopistas.com/"
        "tarifas-y-descuentos/tarifas/"
    ),
    "C-32": (
        "https://www.autopistas.com/"
        "tarifas-y-descuentos/tarifas/"
    )
})

TARIFAS_AP9 = {
    ("Fene", "Cabanas"): 1.15,
    ("Fene", "Mino"): 2.60,
    ("Fene", "Guisamo"): 4.10,
    ("Fene", "A Coruna"): 6.15,
    ("Cabanas", "Mino"): 1.45,
    ("Cabanas", "Guisamo"): 2.60,
    ("Cabanas", "A Coruna"): 4.65,
    ("Mino", "Guisamo"): 1.45,
    ("Mino", "A Coruna"): 3.50
}

ESTADO_TARIFAS = {
    "R-2": "estimacion_por_km",
    "R-3": "estimacion_por_km",
    "R-4": "estimacion_por_km",
    "AP-36": "estimacion_por_km",
    "AP-6": "tabla_parcial",
    "AP-15": "tabla_parcial",
    "AP-51": "tabla_parcial",
    "AP-61": "tabla_parcial",
    "AP-66": "tabla_disponible",
    "AP-9": "tabla_parcial",
    "AP-68": "revision_vigencia",
    "AP-53": "pendiente",
    "AP-71": "pendiente",
    "C-32": "pendiente",
    "AP-7": "pendiente",
    "AP-8": "pendiente",
    "AP-1": "pendiente",
    "M-12": "pendiente"
}


if __name__ == "__main__":

    print("=" * 60)
    print("TARIFAS DE PEAJES 2026")
    print("=" * 60)

    for referencia, tarifa in TARIFAS_POR_KM.items():
        print(f"{referencia}: {tarifa:.8f} EUR/km")

    print("\nEjemplo de estimacion:")

    costo = obtener_tarifa_seitt("AP-36", 100)

    print(f"AP-36, 100 km: {costo:.2f} EUR")
