
CIUDADES = [
    "A Coruña",
    "Albacete",
    "Alicante",
    "Almería",
    "Ávila",
    "Badajoz",
    "Barcelona",
    "Bilbao",
    "Burgos",
    "Cáceres",
    "Cádiz",
    "Castellón de la Plana",
    "Ciudad Real",
    "Córdoba",
    "Cuenca",
    "Donostia-San Sebastián",
    "Girona",
    "Granada",
    "Guadalajara",
    "Huelva",
    "Huesca",
    "Jaén",
    "León",
    "Lleida",
    "Logroño",
    "Lugo",
    "Madrid",
    "Málaga",
    "Murcia",
    "Ourense",
    "Oviedo",
    "Palencia",
    "Pamplona",
    "Pontevedra",
    "Salamanca",
    "Santander",
    "Segovia",
    "Sevilla",
    "Soria",
    "Tarragona",
    "Teruel",
    "Toledo",
    "Valencia",
    "Valladolid",
    "Vitoria-Gasteiz",
    "Zamora",
    "Zaragoza"
]

NUMERO_CIUDADES = len(CIUDADES)

CIUDAD_INICIAL = "Madrid"

INDICE_INICIAL = CIUDADES.index(CIUDAD_INICIAL)


if __name__ == "__main__":

    assert NUMERO_CIUDADES == 47

    assert len(set(CIUDADES)) == 47

    print("Numero de ciudades:", NUMERO_CIUDADES)
    print("Ciudad inicial:", CIUDAD_INICIAL)

    for indice, ciudad in enumerate(CIUDADES):
        print(f"{indice:02d} - {ciudad}")

    print("\nVerificacion exitosa.")
