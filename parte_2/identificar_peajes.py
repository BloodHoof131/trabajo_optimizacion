import csv
import json
import re
from collections import defaultdict, Counter
from pathlib import Path
import numpy as np

DATOS = Path(__file__).resolve().parent.parent / 'datos' / 'parte_2'
GRAFO = DATOS / 'grafo_vial'
LOCAL = DATOS / 'trayectos_locales'
DTYPE = np.dtype([('origen','<i4'),('destino','<i4'),('km','<f8'),('horas','<f8'),('via','<i8')])

def referencia(texto):
    return re.sub(r'\s+', '', texto.upper()).replace('–','-') or 'SIN REFERENCIA'

def main():
    a = np.fromfile(GRAFO/'aristas.bin', dtype=DTYPE)
    meta = json.loads((GRAFO/'metadatos.json').read_text(encoding='utf-8'))
    if len(a) != meta['aristas']:
        raise ValueError('Cantidad de aristas incorrecta')
    ids = set()
    pares = set()
    with (LOCAL/'rutas.jsonl').open(encoding='utf-8') as f:
        for linea in f:
            r = json.loads(linea)
            idx = np.asarray(r['indices_aristas'], dtype=np.int64)
            if not len(idx) or np.any(idx<0) or np.any(idx>=len(a)):
                raise ValueError('Indices invalidos')
            par = (r['origen'], r['destino'])
            if par in pares or par[0]==par[1]: raise ValueError('Par invalido')
            pares.add(par)
            ids.update(a['via'][idx].tolist())
    ciudades = {x for p in pares for x in p}
    if len(ciudades)!=47 or len(pares)!=2162: raise ValueError('Pares incompletos')
    attrs = {}
    with (GRAFO/'atributos_vias.jsonl').open(encoding='utf-8') as f:
        for linea in f:
            v = json.loads(linea)
            if v['osm_id'] in ids:
                attrs[v['osm_id']] = (referencia(v.get('referencia','')), v.get('toll',''), v.get('toll_conditional',''))
    if ids != set(attrs): raise ValueError('Faltan atributos de vias')
    resumen = []
    detalle = []
    tramos = []
    frecuencias = Counter()
    with (LOCAL/'rutas.jsonl').open(encoding='utf-8') as f:
        for linea in f:
            r = json.loads(linea)
            idx = np.asarray(r['indices_aristas'], dtype=np.int64)
            ar = a[idx]
            if not np.isclose(ar['km'].sum(),r['distancia_km']) or np.any(ar['destino'][:-1]!=ar['origen'][1:]):
                raise ValueError('Ruta inconsistente')
            base = {'origen':r['origen'],'destino':r['destino']}
            tot = defaultdict(float)
            actual = None
            def cerrar():
                if actual is not None: tramos.append({**base, **actual})
            for k,e in enumerate(ar):
                ref,toll,cond = attrs[int(e['via'])]
                estado = 'condicional' if cond else ('si' if toll=='yes' else ('no' if toll in ('','no') else 'revisar'))
                if estado=='no':
                    cerrar(); actual=None; continue
                km=float(e['km'])
                tot[(ref,estado,cond)] += km
                clave=(ref,estado,cond)
                if actual is None or (actual['referencia'],actual['estado'],actual['condicion'])!=clave:
                    cerrar()
                    actual={'referencia':ref,'estado':estado,'condicion':cond,'km':0.,'primera_arista':int(idx[k]),'ultima_arista':int(idx[k]),'nodo_entrada':int(e['origen']),'nodo_salida':int(e['destino'])}
                actual['km']+=km; actual['ultima_arista']=int(idx[k]); actual['nodo_salida']=int(e['destino'])
            cerrar()
            for (ref,estado,cond),km in sorted(tot.items()):
                detalle.append({**base,'referencia':ref,'estado':estado,'condicion':cond,'km':km})
            frecuencias.update({ref for ref,estado,cond in tot if estado=='si'})
            resumen.append({**base,'distancia_km':float(r['distancia_km']),'km_peaje_etiquetado':sum(km for (_,s,_),km in tot.items() if s=='si'),'km_condicional':sum(km for (_,s,_),km in tot.items() if s=='condicional'),'km_revisar':sum(km for (_,s,_),km in tot.items() if s=='revisar')})
    def guardar(nombre, filas, campos):
        with (LOCAL/nombre).open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=campos); w.writeheader(); w.writerows(filas)
    guardar('resumen_peajes_locales.csv',resumen,list(resumen[0]))
    guardar('detalle_peajes_locales.csv',detalle,['origen','destino','referencia','estado','condicion','km'])
    guardar('tramos_peajes_locales.csv',tramos,['origen','destino','referencia','estado','condicion','km','primera_arista','ultima_arista','nodo_entrada','nodo_salida'])
    print('Trayectos:',len(resumen))
    print('Con peaje etiquetado:',sum(r['km_peaje_etiquetado']>0 for r in resumen))
    print('Con peaje condicional:',sum(r['km_condicional']>0 for r in resumen))
    print('Con otras etiquetas por revisar:',sum(r['km_revisar']>0 for r in resumen))
    print('Referencias con toll=yes y sin condicion:')
    for ref,n in frecuencias.most_common(): print(ref,':',n,'trayectos')
    print('Archivos generados en',LOCAL)
    print('No se han calculado importes monetarios.')

if __name__=='__main__': main()
