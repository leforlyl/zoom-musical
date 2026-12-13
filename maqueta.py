# -*- coding: utf-8 -*-
"""
Partes mecanicas del proceso de maqueta (ver .claude/commands/maqueta.md).
La lectura de la revista y la redaccion de los textos NO se hacen aqui.

Uso:
  python maqueta.py estado                       tabla de discos.json
  python maqueta.py agregar <id> <banda> <disco> <anio> <carpeta>
                                                 suma un disco a discos.json (pendiente), en orden por anio
  python maqueta.py buscar <id>                  carpeta (por prefijo) y archivos
  python maqueta.py marcar <id> <estado>         pendiente|maqueta|con-diseno|publicado
  python maqueta.py portada <id> <archivo>       registra la portada y la copia a assets/
  python maqueta.py tema <id> [#acento]          agrega el tema neutro /* MAQUETA */
  python maqueta.py datos <id> <archivo.js>      inserta el objeto del disco en data.js
  python maqueta.py faltantes <id> "texto" ...   reemplaza la seccion del disco en FALTANTES.md
  python maqueta.py solodatos <id>               maqueta de un disco SIN carpeta ni revista: solo los
                                                 datos de la lista (datos + tema + faltantes + marcar)

No toca Zoom_Musical.html (?v=N), no hace commit ni push.
"""

import json
import os
import re
import subprocess
import sys

import pymupdf

import build_assets as ba

RAIZ = ba.RAIZ
JSON = os.path.join(RAIZ, 'discos.json')
FALTANTES = os.path.join(RAIZ, 'FALTANTES.md')
DATA = os.path.join(RAIZ, 'data.js')
CSS = os.path.join(RAIZ, 'styles.css')
BUILD = os.path.join(RAIZ, 'build_assets.py')

ESTADOS = ('pendiente', 'maqueta', 'con-diseno', 'publicado')
MARCA_FIN = '    # (fin de maquetas)'
MARCA_CSS = '/* =========================== BASE'


def leer(ruta):
    with open(ruta, encoding='utf-8') as f:
        return f.read()


def escribir(ruta, texto):
    with open(ruta, 'w', encoding='utf-8', newline='\n') as f:
        f.write(texto)


def cargar():
    return json.loads(leer(JSON))


def guardar(lista):
    escribir(JSON, json.dumps(lista, ensure_ascii=False, indent=2) + '\n')


def disco(lista, id_):
    for d in lista:
        if d['id'] == id_:
            return d
    sys.exit('No existe el id "%s" en discos.json' % id_)


# ------------------------------------------------------------------ estado
def cmd_estado():
    lista = cargar()
    for d in lista:
        print('%-16s %-12s %4d  %-28s %s' % (
            d['id'], d['estado'], d['anio'], d['disco'][:28], d['banda']))
    cuenta = {}
    for d in lista:
        cuenta[d['estado']] = cuenta.get(d['estado'], 0) + 1
    print(', '.join('%s: %d' % kv for kv in sorted(cuenta.items())))


def cmd_marcar(id_, estado):
    if estado not in ESTADOS:
        sys.exit('Estado invalido. Usa: ' + ', '.join(ESTADOS))
    lista = cargar()
    disco(lista, id_)['estado'] = estado
    guardar(lista)
    print('%s -> %s' % (id_, estado))


# ------------------------------------------------------------------ buscar
CLAVES = (
    ('portada', ('portada', 'cover', 'tapa')),
    ('fondo', ('fondo', 'background')),
    ('foto', ('foto', 'photo')),
    ('revista', ('revista', 'magazine')),
)


def clasificar(nombre):
    n = ba._norm(nombre)
    for tipo, claves in CLAVES:
        if any(c in n for c in claves):
            return tipo
    return 'sin clasificar'


def cmd_buscar(id_):
    d = disco(cargar(), id_)
    try:
        rel = ba.carpeta(d['carpeta'])
    except ValueError as e:
        sys.exit('AMBIGUO: %s\nDime cual es y la fijo en discos.json.' % e)
    ruta = os.path.join(RAIZ, rel.replace('/', os.sep))
    if not os.path.isdir(ruta):
        print('NO HAY CARPETA para "%s" (se buscaba "%s")' % (id_, d['carpeta']))
        return
    print('carpeta: %s' % rel)
    hallados = {}
    for nombre in sorted(os.listdir(ruta)):
        p = os.path.join(ruta, nombre)
        if not os.path.isfile(p) or not nombre.lower().endswith(ba.IMAGENES):
            continue
        try:
            px = pymupdf.Pixmap(p)
            dim = '%dx%d' % (px.width, px.height)
        except Exception:
            dim = '?'
        tipo = clasificar(nombre)
        hallados.setdefault(tipo, []).append(nombre)
        print('  %-14s %-10s %s' % (tipo, dim, nombre))
    for tipo in ('revista', 'portada', 'fondo', 'foto'):
        if tipo not in hallados:
            print('  FALTA por nombre: %s (revisar a mano, el nombre puede no decirlo)' % tipo)
    otros = [n for n in os.listdir(ruta)
             if os.path.isfile(os.path.join(ruta, n)) and not n.lower().endswith(ba.IMAGENES)]
    if otros:
        print('  otros archivos: ' + ', '.join(otros))


# ----------------------------------------------------------------- portada
def cmd_portada(id_, archivo):
    d = disco(cargar(), id_)
    rel = ba.carpeta(d['carpeta'])
    if not os.path.exists(os.path.join(RAIZ, rel.replace('/', os.sep), archivo)):
        sys.exit('No existe %s en %s' % (archivo, rel))
    texto = leer(BUILD)
    if re.search(r"^    '%s': \{" % re.escape(id_), texto, re.M):
        sys.exit('"%s" ya tiene fila en build_assets.py' % id_)
    # la carpeta se busca por prefijo tambien aqui
    fila = ("    '%s': {\n"
            "        'cover': carpeta(%r) + %r,\n"
            "    },\n" % (id_, d['carpeta'], '/' + archivo))
    if MARCA_FIN not in texto:
        sys.exit('No encuentro la marca "(fin de maquetas)" en build_assets.py')
    escribir(BUILD, texto.replace(MARCA_FIN, fila + MARCA_FIN))
    subprocess.check_call([sys.executable, BUILD, id_], cwd=RAIZ)


# -------------------------------------------------------------------- tema
def cmd_tema(id_, acento='#8a2f1d'):
    d = disco(cargar(), id_)
    if not re.fullmatch(r'#[0-9a-fA-F]{6}', acento):
        sys.exit('El acento va como #rrggbb')
    css = leer(CSS)
    if 'body[data-theme="%s"]{' % id_ in css:
        sys.exit('"%s" ya tiene tema en styles.css' % id_)
    bloque = '''/* ---------- TEMA: %s (MAQUETA) ---------- */
/* MAQUETA: fondo liso y claro, solo para que la pagina se lea.
   Sin --fondo, velos, grano ni sombras: eso va en la segunda pasada. */
body[data-theme="%s"]{
  --bg:#f1ede4; --bg2:#f7f4ee;
  --ink:#1f1d1a; --ink-dim:#4d483f;
  --paper:#fbf9f4; --paper-ink:#1f1d1a; --paper-dim:#625c52;
  --accent:%s; --accent2:%s;
  --line:rgba(31,29,26,.22);
  --font-display:'Archivo Black', sans-serif;
  --font-title:'Abril Fatface', serif;
  --title-style:normal;
  --cover-radius:2px;
}

''' % (d['disco'].upper(), id_, acento, acento)
    if MARCA_CSS not in css:
        sys.exit('No encuentro el bloque BASE en styles.css')
    escribir(CSS, css.replace(MARCA_CSS, bloque + MARCA_CSS, 1))
    print('tema MAQUETA agregado: ' + id_)


# ------------------------------------------------------------------- datos
def cmd_datos(id_, archivo):
    lista = cargar()
    d = disco(lista, id_)
    objeto = leer(archivo).strip().rstrip(',')
    if not (objeto.startswith('{') and objeto.endswith('}')):
        sys.exit('El archivo debe contener un solo objeto { ... }')
    if not re.search(r"id:\s*'%s'" % re.escape(id_), objeto):
        sys.exit("El objeto no tiene id: '%s'" % id_)
    for clave in ('resena', 'tracks', 'picks', 'cover'):
        if clave + ':' not in objeto:
            sys.exit('Falta el campo "%s" en el objeto' % clave)
    if '—' in objeto:
        sys.exit('El objeto lleva raya (em dash). Cambiala por coma o parentesis.')
    data = leer(DATA)
    if re.search(r"id:\s*'%s'" % re.escape(id_), data):
        sys.exit('"%s" ya esta en data.js' % id_)

    # va antes del siguiente disco (segun discos.json) que ya este en data.js
    ids = [x['id'] for x in lista]
    destino = None
    for sig in ids[ids.index(id_) + 1:]:
        m = re.search(r"^/\* -+ [^\n]*\*/\n\{\n  id: '%s'," % sig, data, re.M)
        if m:
            destino = m.start()
            break
    titulo = '%s (MAQUETA)' % d['disco'].upper()
    cabecera = '/* ' + '-' * 10 + ' ' + titulo + ' */\n'
    if destino is None:
        fin = data.rindex('];')
        antes = data[:fin].rstrip()
        # el ultimo disco de la lista va sin coma final: se la ponemos
        if antes.endswith('}'):
            antes += ','
        nuevo = antes + '\n\n' + cabecera + objeto + ',\n\n' + data[fin:]
    else:
        nuevo = data[:destino] + cabecera + objeto + ',\n\n' + data[destino:]
    escribir(DATA, nuevo)
    print('insertado en data.js: ' + id_)


# --------------------------------------------------------------- faltantes
def cmd_faltantes(id_, items):
    d = disco(cargar(), id_)
    seccion = '## %s (%s, %s)\n\n' % (d['disco'], d['banda'], d['anio'])
    if items:
        seccion += ''.join('- %s\n' % i for i in items)
    else:
        seccion += '- Nada faltante.\n'
    texto = leer(FALTANTES) if os.path.exists(FALTANTES) else (
        '# Faltantes de las maquetas\n\n'
        'Datos y materiales que la revista o la carpeta no traen. '
        'Los campos quedan vacios, nada se completa de memoria.\n\n')
    patron = re.compile(r'## %s \(.*?(?=\n## |\Z)' % re.escape(d['disco']), re.S)
    if patron.search(texto):
        texto = patron.sub(lambda m: seccion.rstrip('\n') + '\n', texto)
    else:
        texto = texto.rstrip('\n') + '\n\n' + seccion
    escribir(FALTANTES, texto)
    print('FALTANTES.md actualizado: ' + id_)


# ----------------------------------------------------------------- agregar
def cmd_agregar(id_, banda, nombre, anio, ruta):
    lista = cargar()
    if not re.fullmatch(r'[a-z0-9]+', id_):
        sys.exit('El id va en minusculas y sin espacios ni signos')
    if any(d['id'] == id_ for d in lista):
        sys.exit('El id "%s" ya existe en discos.json' % id_)
    anio = int(anio)
    nuevo = dict(id=id_, banda=banda, disco=nombre, anio=anio,
                 carpeta=ruta, estado='pendiente')
    # despues del ultimo disco de ese anio o anterior: los ya existentes
    # quedan primero y los empates entre nuevos siguen el orden de entrada
    pos = 0
    for i, d in enumerate(lista):
        if d['anio'] <= anio:
            pos = i + 1
    lista.insert(pos, nuevo)
    guardar(lista)
    print('%s agregado en la posicion %d (despues de %s)' % (
        id_, pos + 1, lista[pos - 1]['id'] if pos else 'nadie'))


# --------------------------------------------------------------- solodatos
def cmd_solodatos(id_):
    d = disco(cargar(), id_)
    titulo = d['disco']
    q = '"' if "'" in titulo else "'"
    objeto = (
        "{\n  id: '%s',\n  artist: %s,\n  title: %s,\n  year: %d,\n"
        "  genre: '',\n  length: '',\n  issue: '',\n  navLabel: %s,\n"
        "  photo: '',\n  photoCaption: '',\n  resena: [],\n  tracks: [],\n"
        "  picks: [],\n  cover: 'assets/covers/%s.jpg'\n}"
    ) % (id_, _js(d['banda']), _js(titulo), d['anio'], _js(titulo), id_)
    tmp = os.path.join(os.environ.get('TEMP', RAIZ), 'maqueta_%s.js' % id_)
    escribir(tmp, objeto)
    try:
        cmd_datos(id_, tmp)
    finally:
        os.remove(tmp)
    cmd_tema(id_)
    cmd_faltantes(id_, [
        'Carpeta del disco: no existe (sin imagen de la revista ni portada)',
        'Portada',
        'Edicion, genero y duracion',
        'Resena, tracklist y La Seleccion'])
    cmd_marcar(id_, 'maqueta')


def _js(texto):
    """cadena JS entre comillas simples o dobles segun lleve apostrofe"""
    return '"%s"' % texto if "'" in texto else "'%s'" % texto


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    c, r = a[0], a[1:]
    try:
        if c == 'estado' and not r:
            cmd_estado()
        elif c == 'buscar' and len(r) == 1:
            cmd_buscar(*r)
        elif c == 'marcar' and len(r) == 2:
            cmd_marcar(*r)
        elif c == 'portada' and len(r) == 2:
            cmd_portada(*r)
        elif c == 'tema' and len(r) in (1, 2):
            cmd_tema(*r)
        elif c == 'datos' and len(r) == 2:
            cmd_datos(*r)
        elif c == 'agregar' and len(r) == 5:
            cmd_agregar(*r)
        elif c == 'solodatos' and len(r) == 1:
            cmd_solodatos(*r)
        elif c == 'faltantes' and len(r) >= 1:
            cmd_faltantes(r[0], r[1:])
        else:
            sys.exit(__doc__)
    except ValueError as e:
        sys.exit('AMBIGUO: %s' % e)


if __name__ == '__main__':
    main()
