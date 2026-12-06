import json
import time
from pathlib import Path
import numpy as np
import pandas as pd

DATOS = Path(__file__).resolve().parent.parent / 'datos' / 'parte_2'
VIAS = DATOS / 'red_vial_vias.jsonl'
NODOS = DATOS / 'red_vial_nodos.csv'
SALIDA = DATOS / 'grafo_vial'
VELOCIDADES = {'motorway': 120, 'trunk': 90, 'primary': 80, 'secondary': 70, 'tertiary': 60}

def vias():
    with VIAS.open(encoding='utf-8') as f:
        for linea in f:
            v = json.loads(linea)
            acceso = next((v.get(k) for k in ('motorcar','motor_vehicle','vehicle','access') if v.get(k)), '')
            if acceso in ('no','private','agricultural','forestry'):
                continue
            yield v

def indices(ids, referencias):
    r = np.asarray(referencias, dtype=np.int64)
    i = np.searchsorted(ids, r)
    if np.any(i >= len(ids)) or np.any(ids[i] != r):
        raise ValueError('Nodo no encontrado')
    return i

def velocidad(v, sentido):
    base = v['highway']
    defecto = 40 if base.endswith('_link') else VELOCIDADES[base]
    texto = v.get('maxspeed_'+sentido) or v.get('maxspeed','')
    try:
        x = float(texto)
        return x if 0 < x <= 160 else defecto
    except (ValueError, TypeError):
        return defecto

def distancias(lat, lon):
    a = np.radians(lat.astype(np.float64)); b = np.radians(lon.astype(np.float64))
    h = np.sin(np.diff(a)/2)**2 + np.cos(a[:-1])*np.cos(a[1:])*np.sin(np.diff(b)/2)**2
    return 12742 * np.arcsin(np.sqrt(np.clip(h,0,1)))

def main():
    inicio = time.perf_counter()
    SALIDA.mkdir(exist_ok=True)
    print('Cargando coordenadas...', flush=True)
    df = pd.read_csv(NODOS, dtype={'osm_id':'int64','latitud':'float64','longitud':'float64'})
    df = df.sort_values('osm_id')
    ids = df.osm_id.to_numpy(copy=True)
    lat = df.latitud.to_numpy(copy=True); lon = df.longitud.to_numpy(copy=True)
    del df
    if np.any(ids[1:] <= ids[:-1]): raise ValueError('IDs duplicados')
    conteo = np.zeros(len(ids), dtype=np.uint32)
    extremos = np.zeros(len(ids), dtype=bool)
    print('Identificando intersecciones...', flush=True)
    for k,v in enumerate(vias(),1):
        i = indices(ids,v['nodos'])
        np.add.at(conteo,i,1)
        extremos[i[[0,-1]]] = True
        if k%100000==0: print('Vias:',k,flush=True)
    conservar = extremos | (conteo>1)
    del conteo, extremos
    seleccion = np.flatnonzero(conservar)
    mapa = np.full(len(ids),-1,dtype=np.int32)
    mapa[seleccion] = np.arange(len(seleccion),dtype=np.int32)
    np.savez(SALIDA/'nodos.npz', osm_id=ids[seleccion],latitud=lat[seleccion],longitud=lon[seleccion])
    print('Nodos conservados:',len(seleccion),flush=True)
    # Registro binario compacto; conserva aristas paralelas y atributos por via.
    dtype = np.dtype([('origen','<i4'),('destino','<i4'),('km','<f8'),('horas','<f8'),('via','<i8')])
    total = 0
    print('Construyendo conexiones dirigidas...',flush=True)
    with (SALIDA/'aristas.bin').open('wb') as f, (SALIDA/'atributos_vias.jsonl').open('w',encoding='utf-8') as attrs:
        for k,v in enumerate(vias(),1):
            i = indices(ids,v['nodos'])
            cortes = np.flatnonzero(conservar[i])
            acumulada = np.r_[0.,np.cumsum(distancias(lat[i],lon[i]))]
            km = np.diff(acumulada[cortes]); nod = mapa[i[cortes]]
            valido = (nod[:-1]!=nod[1:]) & (km>0)
            u,w,d = nod[:-1][valido],nod[1:][valido],km[valido]
            sentido = v.get('oneway','').lower()
            if not sentido and (v['highway']=='motorway' or v.get('junction') in ('roundabout','circular')): sentido='yes'
            for adelante in (True,False):
                if adelante and sentido=='-1': continue
                if not adelante and sentido in ('yes','1','true'): continue
                a = np.empty(len(d),dtype=dtype)
                a['origen'],a['destino'] = (u,w) if adelante else (w,u)
                a['km']=d; a['horas']=d/velocidad(v,'forward' if adelante else 'backward'); a['via']=v['osm_id']
                a.tofile(f); total += len(a)
            attrs.write(json.dumps({key:val for key,val in v.items() if key!='nodos'},ensure_ascii=False)+'\n')
            if k%100000==0: print('Vias:',k,'| Aristas:',total,flush=True)
    meta={'nodos_originales':len(ids),'nodos_grafo':len(seleccion),'aristas':total,'dtype':dtype.descr,'tiempo_segundos':time.perf_counter()-inicio}
    (SALIDA/'metadatos.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
    print(json.dumps(meta,indent=2)); print('Construccion completada')

if __name__=='__main__': main()
