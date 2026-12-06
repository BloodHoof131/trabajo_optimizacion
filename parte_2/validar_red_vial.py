import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

DATOS = Path(__file__).resolve().parent.parent / 'datos' / 'parte_2'
GRAFO = DATOS / 'grafo_vial'
DTYPE = np.dtype([('origen','<i4'),('destino','<i4'),('km','<f8'),('horas','<f8'),('via','<i8')])

def esfera(lat, lon):
    a,b = np.radians(lat),np.radians(lon)
    return np.column_stack((np.cos(a)*np.cos(b),np.cos(a)*np.sin(b),np.sin(a)))

def main():
    meta = json.loads((GRAFO/'metadatos.json').read_text(encoding='utf-8'))
    with np.load(GRAFO/'nodos.npz') as d:
        ids,lat,lon = d['osm_id'],d['latitud'],d['longitud']
    n = len(ids)
    if n != meta['nodos_grafo'] or len(lat)!=n or len(lon)!=n or len(np.unique(ids))!=n:
        raise ValueError('Nodos inconsistentes')
    if not np.isfinite(lat).all() or not np.isfinite(lon).all() or np.any(abs(lat)>90) or np.any(abs(lon)>180):
        raise ValueError('Coordenadas invalidas')
    if (GRAFO/'aristas.bin').stat().st_size != meta['aristas']*DTYPE.itemsize:
        raise ValueError('Tamano binario incorrecto')
    a = np.fromfile(GRAFO/'aristas.bin',dtype=DTYPE)
    for campo in ('origen','destino'):
        if np.any(a[campo]<0) or np.any(a[campo]>=n): raise ValueError('Indice invalido')
    for campo in ('km','horas'):
        if not np.isfinite(a[campo]).all() or np.any(a[campo]<=0): raise ValueError('Peso invalido')
    print('Integridad de nodos y aristas: correcta',flush=True)
    # Solo conectividad: sumar aristas paralelas no cambia la existencia de conexiones.
    g = csr_matrix((np.ones(len(a),dtype=np.int32),(a['origen'],a['destino'])),shape=(n,n))
    del a
    cantidad, etiquetas = connected_components(g,directed=True,connection='strong')
    del g
    tamanos = np.bincount(etiquetas)
    mayor = int(tamanos.argmax())
    candidatos = np.flatnonzero(etiquetas==mayor)
    print(f'Componentes fuertes: {cantidad:,}')
    print(f'Componente mayor: {len(candidatos):,} de {n:,} ({100*len(candidatos)/n:.2f}%)')
    ciudades = pd.read_csv(DATOS/'coordenadas.csv')
    if len(ciudades)!=47 or ciudades.ciudad.nunique()!=47: raise ValueError('Se esperaban 47 capitales distintas')
    puntos = esfera(ciudades.latitud.to_numpy(),ciudades.longitud.to_numpy())
    xyz = esfera(lat,lon)
    dist0, cerca = cKDTree(xyz).query(puntos)
    dist, local = cKDTree(xyz[candidatos]).query(puntos)
    elegidos = candidatos[local]
    km = lambda x: 12742*np.arcsin(np.clip(x/2,0,1))
    salida = pd.DataFrame({'ciudad':ciudades.ciudad,'indice_nodo':elegidos,'osm_id':ids[elegidos],'latitud_nodo':lat[elegidos],'longitud_nodo':lon[elegidos],'distancia_enlace_km':km(dist),'distancia_nodo_mas_cercano_km':km(dist0),'componente_nodo_mas_cercano':etiquetas[cerca],'componente_elegido':mayor})
    salida.to_csv(GRAFO/'capitales_conectadas.csv',index=False)
    print(salida[['ciudad','indice_nodo','distancia_enlace_km']].to_string(index=False))
    print('Capitales con nodo mas cercano fuera del componente mayor:',int(np.sum(etiquetas[cerca]!=mayor)))
    print('Distancia maxima de enlace (km):',float(km(dist).max()))
    print('Capitales con enlace superior a 2 km:',int(np.sum(km(dist)>2)))
    if len(np.unique(elegidos))!=47: raise ValueError('Dos capitales comparten nodo; revisar asignacion')
    print('47 nodos distintos mutuamente alcanzables: SI')
    print('Asignacion provisional guardada. Revisar distancias antes de calcular rutas.')

if __name__=='__main__': main()
