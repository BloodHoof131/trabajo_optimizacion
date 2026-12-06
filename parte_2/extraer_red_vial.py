
import osmium
import csv
import json
import time

from pathlib import Path


RUTA_DATOS = (
    Path(__file__).resolve().parent.parent
    / "datos"
    / "parte_2"
)

ARCHIVO_PBF = RUTA_DATOS / "spain-latest.osm.pbf"

ARCHIVO_VIAS = RUTA_DATOS / "red_vial_vias.jsonl"

ARCHIVO_NODOS = RUTA_DATOS / "red_vial_nodos.csv"

ARCHIVO_METADATA = RUTA_DATOS / "metadatos_red_vial.json"


TIPOS_CARRETERAS = {
    "motorway",
    "motorway_link",
    "trunk",
    "trunk_link",
    "primary",
    "primary_link",
    "secondary",
    "secondary_link",
    "tertiary",
    "tertiary_link"
}


class ExtractorVias(osmium.SimpleHandler):

    def __init__(self, archivo):

        super().__init__()

        self.archivo = archivo

        self.nodos_necesarios = set()

        self.total_vias = 0

        self.vias_seleccionadas = 0

        self.vias_peaje = 0

        self.tipos = {}

    def way(self, w):

        self.total_vias += 1

        if self.total_vias % 1000000 == 0:

            print(
                f"Vias examinadas: {self.total_vias:,} | "
                f"Seleccionadas: {self.vias_seleccionadas:,}",
                flush=True
            )

        tipo = w.tags.get("highway", "")

        if tipo not in TIPOS_CARRETERAS:
            return

        if w.tags.get("area", "") == "yes":
            return

        nodos = [n.ref for n in w.nodes]

        if len(nodos) < 2:
            return

        registro = {
            "osm_id": w.id,
            "highway": tipo,
            "nombre": w.tags.get("name", ""),
            "referencia": w.tags.get("ref", ""),
            "oneway": w.tags.get("oneway", ""),
            "junction": w.tags.get("junction", ""),
            "maxspeed": w.tags.get("maxspeed", ""),
            "maxspeed_forward": w.tags.get(
                "maxspeed:forward", ""
            ),
            "maxspeed_backward": w.tags.get(
                "maxspeed:backward", ""
            ),
            "toll": w.tags.get("toll", ""),
            "toll_conditional": w.tags.get(
                "toll:conditional", ""
            ),
            "access": w.tags.get("access", ""),
            "vehicle": w.tags.get("vehicle", ""),
            "motor_vehicle": w.tags.get(
                "motor_vehicle", ""
            ),
            "motorcar": w.tags.get("motorcar", ""),
            "nodos": nodos
        }

        self.archivo.write(
            json.dumps(
                registro,
                ensure_ascii=False
            ) + "\n"
        )

        self.nodos_necesarios.update(nodos)

        self.vias_seleccionadas += 1

        self.tipos[tipo] = (
            self.tipos.get(tipo, 0) + 1
        )

        if registro["toll"] == "yes":

            self.vias_peaje += 1


class ExtractorNodos(osmium.SimpleHandler):

    def __init__(self, nodos_necesarios, escritor):

        super().__init__()

        self.nodos_necesarios = nodos_necesarios

        self.escritor = escritor

        self.total_nodos = 0

        self.nodos_guardados = 0

    def node(self, n):

        self.total_nodos += 1

        if self.total_nodos % 5000000 == 0:

            print(
                f"Nodos examinados: {self.total_nodos:,} | "
                f"Guardados: {self.nodos_guardados:,}",
                flush=True
            )

        if n.id not in self.nodos_necesarios:
            return

        if not n.location.valid():
            return

        self.escritor.writerow([
            n.id,
            n.location.lat,
            n.location.lon
        ])

        self.nodos_guardados += 1

        self.nodos_necesarios.remove(n.id)


def main():

    if not ARCHIVO_PBF.exists():

        raise FileNotFoundError(
            f"No se encontro: {ARCHIVO_PBF}"
        )

    inicio = time.perf_counter()

    print("=" * 60)
    print("EXTRACCION DE LA RED VIAL")
    print("=" * 60)

    reader = osmium.io.Reader(str(ARCHIVO_PBF))

    fecha_datos = reader.header().get(
        "osmosis_replication_timestamp"
    )

    reader.close()

    print("Fecha de los datos:", fecha_datos)

    print("\nFASE 1: Extraccion de carreteras")

    with open(
        ARCHIVO_VIAS,
        "w",
        encoding="utf-8"
    ) as archivo:

        extractor_vias = ExtractorVias(archivo)

        extractor_vias.apply_file(
            str(ARCHIVO_PBF),
            locations=False
        )

    cantidad_nodos = len(
        extractor_vias.nodos_necesarios
    )

    print("\nRESULTADOS DE LA FASE 1")

    print(
        "Vias examinadas:",
        extractor_vias.total_vias
    )

    print(
        "Vias seleccionadas:",
        extractor_vias.vias_seleccionadas
    )

    print(
        "Vias con peaje:",
        extractor_vias.vias_peaje
    )

    print(
        "Nodos necesarios:",
        cantidad_nodos
    )

    print("\nFASE 2: Extraccion de coordenadas")

    with open(
        ARCHIVO_NODOS,
        "w",
        newline="",
        encoding="utf-8"
    ) as archivo:

        escritor = csv.writer(archivo)

        escritor.writerow([
            "osm_id",
            "latitud",
            "longitud"
        ])

        extractor_nodos = ExtractorNodos(
            extractor_vias.nodos_necesarios,
            escritor
        )

        extractor_nodos.apply_file(
            str(ARCHIVO_PBF),
            locations=False
        )

    faltantes = len(
        extractor_nodos.nodos_necesarios
    )

    tiempo_total = time.perf_counter() - inicio

    metadatos = {
        "fuente": (
            "https://download.geofabrik.de/europe/spain.html"
        ),
        "licencia": "ODbL 1.0",
        "fecha_datos": fecha_datos,
        "archivo_original": ARCHIVO_PBF.name,
        "tamano_original_bytes": (
            ARCHIVO_PBF.stat().st_size
        ),
        "tipos_carreteras": sorted(TIPOS_CARRETERAS),
        "vias_examinadas": extractor_vias.total_vias,
        "vias_seleccionadas": (
            extractor_vias.vias_seleccionadas
        ),
        "vias_peaje": extractor_vias.vias_peaje,
        "distribucion_tipos": extractor_vias.tipos,
        "nodos_necesarios": cantidad_nodos,
        "nodos_guardados": (
            extractor_nodos.nodos_guardados
        ),
        "nodos_faltantes": faltantes,
        "tiempo_segundos": tiempo_total
    }

    with open(
        ARCHIVO_METADATA,
        "w",
        encoding="utf-8"
    ) as archivo:

        json.dump(
            metadatos,
            archivo,
            indent=4,
            ensure_ascii=False
        )

    print("\n" + "=" * 60)
    print("RESULTADOS FINALES")
    print("=" * 60)

    print(
        "Vias seleccionadas:",
        extractor_vias.vias_seleccionadas
    )

    print(
        "Nodos guardados:",
        extractor_nodos.nodos_guardados
    )

    print("Nodos faltantes:", faltantes)

    print(
        f"Tiempo total: {tiempo_total:.2f} segundos"
    )

    print("\nDistribucion de carreteras:")

    for tipo, cantidad in sorted(
        extractor_vias.tipos.items()
    ):

        print(f"{tipo}: {cantidad:,}")

    print("\nArchivos generados:")

    print(ARCHIVO_VIAS)
    print(ARCHIVO_NODOS)
    print(ARCHIVO_METADATA)

    if faltantes:

        raise RuntimeError(
            "Existen nodos sin coordenadas. "
            "Revisar antes de construir el grafo."
        )

    print("\nExtraccion completada correctamente.")


if __name__ == "__main__":

    main()
