import json
import time
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

DATOS = Path(__file__).resolve().parent.parent / 'datos' / 'parte_2'
GRAFO = DATOS / 'grafo_vial'
SALIDA = DATOS / 'trayectos_locales'
DTYPE = np.dtype([('origen','<i4'),('destino','<i4'),('km','<f8'),('horas','<f8'),('via','<i8')])

def main():
    inicio = time.perf_counter()
    SALIDA.mkdir(exist_ok=True)
    meta = json.loads((GRAFO/'metadatos.json').read_text(encoding='utf-8'))
    n = meta['nodos_grafo']
    a = np.fromfile(GRAFO/'aristas.bin',dtype=DTYPE)
    c = pd.read_csv(GRAFO/'capitales_conectadas.csv')
    nombres = c.ciudad.tolist()
    nodos = c.indice_nodo.to_numpy(dtype=np.int32)
    if len(nodos)!=47 or len(set(nombres))!=47 or len(np.unique(nodos))!=47 or np.any(nodos<0) or np.any(nodos>=n):
        raise ValueError('Capitales invalidas')
    if len(a)!=meta['aristas'] or np.any(a['origen']<0) or np.any(a['origen']>=n) or np.any(a['destino']<0) or np.any(a['destino']>=n):
        raise ValueError('Aristas invalidas')
    for campo in ('km','horas'):
        if not np.isfinite(a[campo]).all() or np.any(a[campo]<=0): raise ValueError('Peso invalido')
    # Elegir una sola arista por par dirigido: menor tiempo, luego menor distancia.
    orden = np.lexsort((np.arange(len(a)),a['km'],a['horas'],a['destino'],a['origen']))
    u,v = a['origen'][orden],a['destino'][orden]
    primero = np.r_[True,(u[1:]!=u[:-1]) | (v[1:]!=v[:-1])]
    elegidas = orden[primero]
    u,v = a['origen'][elegidas],a['destino'][elegidas]
    ptr = np.r_[0,np.cumsum(np.bincount(u,minlength=n))].astype(np.int32)
    g = csr_matrix((a['horas'][elegidas],v,ptr),shape=(n,n))
    claves = u.astype(np.int64)*n+v
    print('Aristas paralelas descartadas:',len(a)-len(elegidas),flush=True)
    D,T = np.zeros((47,47)),np.zeros((47,47))
    temporal = SALIDA/'rutas.jsonl.tmp'
    with temporal.open('w',encoding='utf-8') as f:
        for i,origen in enumerate(nodos):
            dist,pred = dijkstra(g,directed=True,indices=int(origen),return_predecessors=True)
            for j,destino in enumerate(nodos):
                if i==j: continue
                if not np.isfinite(dist[destino]): raise RuntimeError('Capital inalcanzable')
                camino = [int(destino)]
                while camino[-1]!=origen:
                    p = int(pred[camino[-1]])
                    if p<0 or len(camino)>n: raise RuntimeError('Predecesor invalido')
                    camino.append(p)
                camino = np.array(camino[::-1],dtype=np.int64)
                k = camino[:-1]*n+camino[1:]
                pos = np.searchsorted(claves,k)
                if np.any(pos>=len(claves)) or np.any(claves[pos]!=k): raise RuntimeError('Arista no encontrada')
                idx = elegidas[pos]
                D[i,j] = a['km'][idx].sum()
                T[i,j] = a['horas'][idx].sum()
                if not np.isclose(T[i,j],dist[destino],rtol=1e-9,atol=1e-9): raise RuntimeError('Tiempo inconsistente')
                f.write(json.dumps({'origen':nombres[i],'destino':nombres[j],'distancia_km':D[i,j],'tiempo_horas':T[i,j],'indices_aristas':idx.tolist()},ensure_ascii=False)+'\n')
            print(f'{i+1}/47: {nombres[i]} | {time.perf_counter()-inicio:.1f} s',flush=True)
    temporal.replace(SALIDA/'rutas.jsonl')
    for matriz,nombre in [(D,'distancias_km.csv'),(T,'tiempos_horas.csv')]:
        pd.DataFrame(matriz,index=nombres,columns=nombres).to_csv(SALIDA/nombre)
    resumen={'trayectos':47*46,'criterio':'menor tiempo estimado','incluye_enlaces_urbanos':False,'incluye_peajes_monetarios':False,'tiempo_segundos':time.perf_counter()-inicio}
    (SALIDA/'metadatos.json').write_text(json.dumps(resumen,indent=2),encoding='utf-8')
    print(json.dumps(resumen,indent=2))
    for o,d in [('Madrid','Barcelona'),('Madrid','Valencia'),('Madrid','Sevilla'),('Barcelona','Bilbao'),('A Coruña','Almería')]:
        i,j=nombres.index(o),nombres.index(d)
        print(f'{o} -> {d}: {D[i,j]:.2f} km | {T[i,j]:.2f} h')
    print('Calculo completado:',SALIDA)

if __name__=='__main__': main()
