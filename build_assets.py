# -*- coding: utf-8 -*-
"""
Prepara TODAS las imagenes de la pagina a partir de los archivos
originales, y las deja en assets/ con el nombre que usa cada album.

  portada  ->  assets/covers/<album>.jpg        (se copia tal cual)
  fondo    ->  assets/backgrounds/<album>.jpg   (max 1600 de ancho)
  foto     ->  assets/photos/<album>.jpg        (max  900 de ancho)

Uso:   python build_assets.py

Reemplaza a build_fondos.py y build_portadas.py, que hacian esto
mismo por separado.

Si agregan un disco: copien su carpeta al proyecto y sumen una fila
a la tabla de abajo. Lo que no tenga foto o fondo, se deja sin poner.

Las carpetas se buscan por el comienzo de su nombre (ver carpeta()), asi
que si cambian un "(1971)" o mueven el disco un nivel mas adentro, no hay
que corregir rutas. Los nombres de ARCHIVO de cada fila si van completos.

Tambien se puede preparar solo algunos discos:
    python build_assets.py revolver help
"""

import os
import shutil
import sys
import unicodedata

import pymupdf

RAIZ = os.path.dirname(os.path.abspath(__file__))

ANCHO_FONDO = 1600.0
ANCHO_FOTO = 900.0
CALIDAD = 85

IMAGENES = ('.jpg', '.jpeg', '.png', '.webp', '.avif')


def _norm(texto):
    """minusculas y sin tildes, para comparar nombres de carpeta"""
    t = unicodedata.normalize('NFKD', texto)
    return ''.join(c for c in t if not unicodedata.combining(c)).lower()


def _paso(base, nombre):
    """Subcarpeta de `base` que se llama `nombre`, o que empieza con el.
    Devuelve None si no hay ninguna. Si hay varias que empiezan igual,
    corta con un error que las nombra (no adivina)."""
    try:
        hijas = [d for d in os.listdir(base)
                 if os.path.isdir(os.path.join(base, d))]
    except OSError:
        return None
    if nombre in hijas:
        return nombre
    n = _norm(nombre)
    cand = [d for d in hijas if _norm(d) == n]
    if not cand:
        cand = [d for d in hijas if _norm(d).startswith(n)]
    if len(cand) > 1:
        raise ValueError('"%s" es ambiguo en %s: %s' % (
            nombre, os.path.relpath(base, RAIZ), ', '.join(sorted(cand))))
    return cand[0] if cand else None


def carpeta(ruta):
    """Resuelve una ruta relativa a esta carpeta, buscando cada tramo por
    el comienzo de su nombre. Ej: carpeta('Pink Floyd/Meddle') encuentra
    'Pink Floyd/Meddle (1971)'. Si la carpeta resultante no tiene archivos
    y solo contiene otra carpeta, baja a ella (asi 'White Album' llega a
    'White Album/The Beatles (Disco Blanco)'). Si no la encuentra,
    devuelve la ruta tal cual y el disco sale como FALTA al correr."""
    actual = RAIZ
    partes = []
    for tramo in ruta.replace('\\', '/').split('/'):
        if not tramo:
            continue
        hallado = _paso(actual, tramo)
        if hallado is None:
            return ruta
        actual = os.path.join(actual, hallado)
        partes.append(hallado)
    while True:
        contenido = os.listdir(actual)
        carpetas = [c for c in contenido if os.path.isdir(os.path.join(actual, c))]
        if len(carpetas) == 1 and len(contenido) == 1:
            actual = os.path.join(actual, carpetas[0])
            partes.append(carpetas[0])
        else:
            break
    return '/'.join(partes)


# una carpeta por disco, agrupadas por banda
SODA84 = carpeta('Soda Stereo/1-')
NADA = carpeta('Soda Stereo/2-')
SIGNOS = carpeta('Soda Stereo/3-')
DOBLEVIDA = carpeta('Soda Stereo/4-')
CANCION = carpeta('Soda Stereo/5-')
DYNAMO = carpeta('Soda Stereo/6-')
SUENOSTEREO = carpeta('Soda Stereo/7-')
ABBEY = carpeta('The Beatles/Abbey Road')
SGT = carpeta('The Beatles/Sgt')
REVOLVER = carpeta('The Beatles/Revolver')
LETITBE = carpeta('The Beatles/Let It Be')
HELP = carpeta('The Beatles/Help')
WHITE = carpeta('The Beatles/White Album')
MMT = carpeta('The Beatles/Magical M')
MEDDLE = carpeta('Pink Floyd/Meddle')
DARKSIDE = carpeta('Pink Floyd/Dark side')
WYWH = carpeta('Pink Floyd/Wish you')
ANIMALS = carpeta('Pink Floyd/Animals')
WALL = carpeta('Pink Floyd/The Wall')
FINALCUT = carpeta('Pink Floyd/The Final Cut')
PIPER = carpeta('Pink Floyd/The Piper')
SAUCER = carpeta('Pink Floyd/A Saucerful')
ATOMH = carpeta('Pink Floyd/Atom Heart')
OBSCURED = carpeta('Pink Floyd/Obscured')
MOMENT = carpeta('Pink Floyd/A Momentary')
DIVBELL = carpeta('Pink Floyd/The Division')
SONGS = carpeta('Stevie Wonder/Songs')
LZ1 = carpeta('Led Zeppelin/Led Zeppelin I (')
LZ2 = carpeta('Led Zeppelin/Led Zeppelin II (')
LZ3 = carpeta('Led Zeppelin/Led Zeppelin III (')
LZ4 = carpeta('Led Zeppelin/Led Zeppelin IV (')
HOUSES = carpeta('Led Zeppelin/Houses of the Holy')
PHYSG = carpeta('Led Zeppelin/Physical Graffiti')
PRESENCE = carpeta('Led Zeppelin/Presence')
ITTOD = carpeta('Led Zeppelin/In Through')
CODA = carpeta('Led Zeppelin/Coda')
PRIS1 = carpeta('Los Prisioneros/La Voz')
PRIS2 = carpeta('Los Prisioneros/Pateando')
PRIS3 = carpeta('Los Prisioneros/La Cultura')
PRIS4 = carpeta('Los Prisioneros/Corazones')

# album -> de donde sale cada imagen (rutas relativas a esta carpeta)
ALBUMES = {
    'revolver': {
        'cover': REVOLVER + '/Revolver portada.jpeg',
        'fondo': REVOLVER + '/Fondo Revolver.jpeg',
        'foto': REVOLVER + '/Revolver foto 1.jpg',
    },
    'sgtpepper': {
        'cover': SGT + '/Sgt Pepper portada.jpeg',
        'fondo': SGT + '/Fondo Sgt Pepper.jpeg',
        # de las dos fotos, la 1 es apaisada y entra mejor en la polaroid
        'foto': SGT + '/Sgt pepper foto 1.jpg',
    },
    'mmt': {
        'cover': MMT + '/magical mistery portada.jpeg',
        'fondo': MMT + '/Fondo Magical Mistery Tour.jpeg',
        # la foto 2 es la del piano blanco, la misma que usa la revista, y
        # viene en alta resolucion; la 1 es mas chica (717 px)
        'foto': MMT + '/magical mistery foto 2.jpg',
    },
    'whitealbum': {
        'cover': WHITE + '/disco blanco portada.jpg',
        'fondo': WHITE + '/Fondo White Album.jpeg',
        # la foto 1 es el cuarteto de cuerpo entero, apaisada; la 2 es de
        # solo 259x392 (Lennon con Yoko), muy chica para la polaroid
        'foto': WHITE + '/disco blanco foto.jpeg',
    },
    'abbeyroad': {
        'cover': ABBEY + '/Abbey Road portada.jpeg',
        'fondo': ABBEY + '/avenida_londinense_vintage_bajo__C3_A1rboles_E0_B2_A8__E0_B2_A8_E0_B2_A1.png',
        # la foto 1 es vertical y el marco la cortaria mucho; la 2 es apaisada
        'foto': ABBEY + '/Abbey road foto 2.jpg',
    },
    'letitbe': {
        'cover': LETITBE + '/Let it be portada.jpeg',
        'fondo': LETITBE + '/fondo let it be.jpeg',
        # la 1 es la azotea y es apaisada; la 2 es el estudio, mas cerrada
        'foto': LETITBE + '/Let it be foto 1.png',
    },
    'help': {
        'cover': HELP + '/help portada.jpg',
        'fondo': HELP + '/Zoom_Musical_Help_1965_Fondo_Web.jpg',
        # la foto 1 es la sesion a color del estudio de espejos, apaisada
        # y de mayor resolucion que la 2 (la de las medallas, en la revista)
        'foto': HELP + '/Help foto 1.jpg',
    },
    'meddle': {
        'cover': MEDDLE + '/Portada_Pink_Floyd_Meddle_1971.jpg',
        'fondo': MEDDLE + '/Fondo Meddle.jpeg',
        'foto': MEDDLE + '/Foto_Pink_Floyd_Meddle.jpg',
    },
    'darkside': {
        'cover': DARKSIDE + '/Portada_Pink_Floyd_The_Dark_Side_of_the_Moon_1973.jpg',
        'fondo': DARKSIDE + '/Fondo_Dark_side_of_the_moon.jpeg',
        'foto': DARKSIDE + '/Foto_Pink_Floyd_Dark_side_of_the_moon.jpg',
    },
    'wywh': {
        'cover': WYWH + '/Portada_Pink_Floyd_Wish_You_Were_Here_1975.jpg',
        'fondo': WYWH + '/Fondo Wish you were here.jpeg',
        'foto': WYWH + '/Foto_Pink_Floyd_Wish_You_Were_Here_poster.jpg',
    },
    'songs': {
        'cover': SONGS + '/Portada_Stevie_Wonder_Songs_in_the_Key_of_Life_1976.jpg',
        'fondo': SONGS + '/Fondo Songs in the key of life.jpeg',
        'foto': SONGS + '/Foto_Stevie_Wonder_Songs_in_the_key_of_life.jpg',
    },
    'animals': {
        'cover': ANIMALS + '/Portada_Pink_Floyd_Animals_1977.jpg',
        'fondo': ANIMALS + '/Fondo Animals.jpeg',
        'foto': ANIMALS + '/Foto_Pink_Floyd_Animals.jpg',
    },
    # el fondo trae nombre generico (exec-...): se tomo por ser la imagen apaisada de 1672x941
    'pipergates': {
        'cover': PIPER + '/gates of dawn portada.jpeg',
        'fondo': PIPER + '/exec-aebed971-c05f-4b75-932c-49dd48a1cc20.png',
        'foto': PIPER + '/gates of dawn foto.jpg',
    },
    'saucerful': {
        'cover': SAUCER + '/saucerful of secrets portada.jpeg',
        'fondo': SAUCER + '/exec-df27fb21-7e97-4121-ac98-16171abf4b76.png',
        'foto': SAUCER + '/saucerful of secrets foto 1.webp',
    },
    'atomheart': {
        'cover': ATOMH + '/atom heart mother portada.jpeg',
        'fondo': ATOMH + '/exec-135166a4-3b44-4a76-82cc-add90b91d3c0.png',
        'foto': ATOMH + '/atom heart mother foto.jpg',
    },
    'obscured': {
        'cover': OBSCURED + '/obscured by cloud portada.jpg',
        'fondo': OBSCURED + '/exec-a0006391-8529-40d3-8cad-01d31b27153e.png',
        'foto': OBSCURED + '/obscured by cloud foto 1.webp',
    },
    'momentary': {
        'cover': MOMENT + '/a momentary lapse portada.jpeg',
        'fondo': MOMENT + '/exec-e6a45103-50dc-48f5-8404-eef255084ac9.png',
        'foto': MOMENT + '/a momentary lapse foto.jpeg',
    },
    'divisionbell': {
        'cover': DIVBELL + '/the division bell portada.jpeg',
        'fondo': DIVBELL + '/exec-f8fa0ca7-a9a2-4b8d-96a6-b0c0d249eba7.png',
        'foto': DIVBELL + '/the division bell foto.webp',
    },
    'wall': {
        'cover': WALL + '/Portada_Pink_Floyd_The_Wall_1979.jpg',
    },
    'finalcut': {
        # PROVISORIO: no llego archivo de portada, esto es un recorte de la
        # pagina de la revista. Cuando haya una portada de verdad en la
        # carpeta, cambiar esta linea por el nombre de ese archivo.
        'cover': FINALCUT + '/Portada_The_Final_Cut_RECORTE_PROVISORIO.jpg',
        'fondo': FINALCUT + '/Fondo The Final Cut.png',
        'foto': FINALCUT + '/The Final Cut Foto.png',
    },
    'soda84': {
        'cover': SODA84 + '/Soda stereo 1984 Portada.jpeg',
        'fondo': SODA84 + '/Fondo soda 1984.png',
        'foto': SODA84 + '/Soda Stereo 1984 foto.jpg',
    },
    'nadapersonal': {
        'cover': NADA + '/Nada Personal.jpeg',
        'fondo': NADA + '/Zoom_Musical_Nada_Personal_1985_Fondo_Web.png',
        'foto': NADA + '/Nada Personal foto.jpg',
    },
    'signos': {
        'cover': SIGNOS + '/signos portada.jpeg',
        'fondo': SIGNOS + '/Fondo Signos.jpeg',
        # la foto 1 es la misma que usa la revista (mayor resolucion
        # que la 2, que es la de la sesion casual en el jardin)
        'foto': SIGNOS + '/signos foto 1.jpg',
    },
    'doblevida': {
        'cover': DOBLEVIDA + '/doble vida portada.jpeg',
        'fondo': DOBLEVIDA + '/Fondo Doble vida.jpeg',
        # la foto 1 es en blanco y negro, la misma que usa la revista;
        # la 2 es a color pero igual de vertical, no mejora el encuadre
        'foto': DOBLEVIDA + '/doble vida foto 1.jpeg',
    },
    'cancionanimal': {
        # OJO: el nombre del archivo lleva tilde, por eso arriba va
        # declarada la codificacion utf-8
        'cover': CANCION + '/Canción animal portada.jpg',
        'fondo': CANCION + '/Fondo Cancion Animal.jpeg',
        # la foto 1 es apaisada y entra en la polaroid; la 2 es vertical
        'foto': CANCION + '/Cancion animal foto 1.jpeg',
    },
    'dynamo': {
        'cover': DYNAMO + '/Portada_Soda_Stereo_Dynamo_1992.jpg',
        'fondo': DYNAMO + '/Fondo Dynamo.jpeg',
        'foto': DYNAMO + '/Foto_Dynamo.jpg',
    },
    'suenostereo': {
        # OJO: el nombre de la carpeta y los archivos llevan tilde, por eso
        # arriba va declarada la codificacion utf-8
        'cover': SUENOSTEREO + '/sueño stereo portada.jpeg',
        'fondo': SUENOSTEREO + '/Zoom_Musical_Sueno_Stereo_1995_Fondo_Web.jpg',
        # la foto 3 es la de la sesion con el revolver gigante, apaisada y
        # en alta resolucion; entra mejor en la polaroid que la 1 y la 2
        'foto': SUENOSTEREO + '/sueño stereo foto 3.jpg',
    },

    'ledzeppelin1': {
        'cover': LZ1 + '/led zeppelin I portada.jpg',
        'fondo': LZ1 + '/Led Zeppelin I fondo.png',
        # unica foto: es vertical (1280x1580), el recuadro la recorta desde
        # arriba para no cortar las caras (ver styles.css)
        'foto': LZ1 + '/Led zeppelin I foto.jpg',
    },
    'ledzeppelin2': {
        'cover': LZ2 + '/led zeppelin II portada.jpeg',
        'fondo': LZ2 + '/Led Zeppelin II fondo.png',
        'foto': LZ2 + '/led zeppelin II foto.jpg',
    },
    'ledzeppelin3': {
        'cover': LZ3 + '/led zeppelin III portada.jpeg',
        'fondo': LZ3 + '/Led Zeppelin III fondo.png',
        'foto': LZ3 + '/Led zeppelin III foto.jpg',
    },
    'ledzeppelin4': {
        'cover': LZ4 + '/led zeppelin iv portada.jpg',
        'fondo': LZ4 + '/Led Zeppelin IV fondo.png',
        'foto': LZ4 + '/led zeppelin iv foto.png',
    },
    # los fondos traen nombre generico (exec-...): se tomaron por ser la imagen apaisada de 1672x941
    # presence: la foto original trae abajo una franja con texto de copyright; se uso una copia recortada
    'housesoftheholy': {
        'cover': HOUSES + '/houses of the holy portada.png',
        'fondo': HOUSES + '/exec-27a0a01a-e8ae-48b8-8d20-3e74409f9c7d.png',
        'foto': HOUSES + '/houses of the holy foto.png',
    },
    'physicalgraffiti': {
        'cover': PHYSG + '/physical graffiti portada.jpeg',
        'fondo': PHYSG + '/exec-6bc2f7bc-d662-4acf-94bf-baae2ae3e2ca.png',
        'foto': PHYSG + '/physical graffiti foto.webp',
    },
    'presence': {
        'cover': PRESENCE + '/presence portada.jpeg',
        'fondo': PRESENCE + '/exec-2a93e567-869d-4837-869e-fb1db4040717.png',
        'foto': PRESENCE + '/presence foto recortada.jpg',
    },
    'inthroughtheoutdoor': {
        'cover': ITTOD + '/in through the out door portada.jpeg',
        'fondo': ITTOD + '/exec-9e3f38a9-74e0-4a9b-a458-3250fd96c4f1.png',
        'foto': ITTOD + '/in through the out door foto.jpg',
    },
    'coda': {
        'cover': CODA + '/coda portada.jpeg',
        'fondo': CODA + '/exec-536e8c96-6ae4-4a9f-86cf-7917fcdcbf96.png',
        'foto': CODA + '/coda foto.jpeg',
    },

    'lavozdelos80': {
        'cover': PRIS1 + '/La voz de los 80 portada.jpg',
        'fondo': PRIS1 + '/Zoom_Musical_Los_Prisioneros_La_voz_de_los_80_Fondo_Web.jpg',
        'foto': PRIS1 + '/la voz de los 80 foto.avif',
    },
    'pateandopiedras': {
        'cover': PRIS2 + '/pateando piedras portada.jpeg',
        'fondo': PRIS2 + '/Zoom_Musical_Los_Prisioneros_Pateando_Piedras_Fondo_Web.jpg',
        'foto': PRIS2 + '/pateando piedras foto.avif',
    },
    'culturabasura': {
        'cover': PRIS3 + '/la cultura de la basura portada.jpeg',
        'fondo': PRIS3 + '/Zoom_Musical_Los_Prisioneros_La_cultura_de_la_basura_Fondo_Web.jpg',
        'foto': PRIS3 + '/la cultura de la basura foto.jpg',
    },
    'corazones': {
        'cover': PRIS4 + '/corazones portada.jpeg',
        # el archivo del fondo trae un nombre generico (exec-...), no dice
        # que sea el fondo: se tomo por ser la unica imagen apaisada de 1672x941
        'fondo': PRIS4 + '/exec-39700563-55c0-4587-a822-1ce3b95df3e8.png',
        'foto': PRIS4 + '/corazones foto.jpg',
    },

    'pleasepleaseme': {
        'cover': carpeta('The Beatles/Please Please Me') + '/please please me portada.jpeg',
        # fondo: png de nombre generico (exec-...), unica imagen apaisada de 1672x941
        'fondo': carpeta('The Beatles/Please Please Me') + '/exec-693508c1-581e-4b75-b5b3-833c73389d22.png',
        'foto': carpeta('The Beatles/Please Please Me') + '/please please me foto 1.avif',
    },
    'withthebeatles': {
        'cover': carpeta('The Beatles/With The Beatles') + '/with the beatles portada.jpeg',
        'fondo': carpeta('The Beatles/With The Beatles') + '/exec-4e7f071c-0d25-455f-b417-febf9ae96c08.png',
        'foto': carpeta('The Beatles/With The Beatles') + '/with the beatles foto 1.jpeg',
    },
    'harddaysnight': {
        'cover': carpeta('The Beatles/A Hard Day') + '/a hard days night portada.jpeg',
        'fondo': carpeta('The Beatles/A Hard Day') + '/exec-6438324c-e242-4894-8de8-56e7c3faa242.png',
        'foto': carpeta('The Beatles/A Hard Day') + '/a hard days night foto 1.jpg',
    },
    'beatlesforsale': {
        'cover': carpeta('The Beatles/Beatles For Sale') + '/beatles for sale portada.jpeg',
        'fondo': carpeta('The Beatles/Beatles For Sale') + '/exec-56a82faa-2c3b-4faf-a3f4-2aa994ef7a94.png',
        'foto': carpeta('The Beatles/Beatles For Sale') + '/beatles for sale foto 1.jpg',
    },
    'rubbersoul': {
        'cover': carpeta('The Beatles/Rubber Soul') + '/rubber soul portada.jpeg',
        'fondo': carpeta('The Beatles/Rubber Soul') + '/exec-2d41f42d-eb7c-44e3-93e1-7ccc026a55e5.png',
        'foto': carpeta('The Beatles/Rubber Soul') + '/rubber soul foto 1.jpg',
    },

    # --- MAQUETAS: las agrega maqueta.py, solo con la portada ---
    # (fin de maquetas)
}

DESTINOS = {
    'cover': ('covers', None),            # None = copiar sin tocar
    'fondo': ('backgrounds', ANCHO_FONDO),
    'foto': ('photos', ANCHO_FOTO),
}


def redimensionar(origen, destino, ancho_max):
    # pymupdf no abre .avif ni .webp: esos archivos se pasan por Pillow
    if origen.lower().endswith(('.avif', '.webp')):
        from PIL import Image
        im = Image.open(origen).convert('RGB')
        if im.width > ancho_max:
            alto = round(im.height * ancho_max / im.width)
            im = im.resize((int(ancho_max), alto), Image.LANCZOS)
        im.save(destino, 'JPEG', quality=CALIDAD)
        return im.width, im.height
    # OJO: p.rect viene en puntos, no en pixeles. Para un png a 96 dpi son
    # tres cuartos del ancho real, asi que calcular la escala contra rect
    # achicaba todo un 25% de mas. La escala se saca del ancho REAL.
    ancho_real = pymupdf.Pixmap(origen).width
    d = pymupdf.open(origen)
    p = d[0]
    objetivo = min(ancho_real, ancho_max)
    escala = objetivo / p.rect.width
    pix = p.get_pixmap(matrix=pymupdf.Matrix(escala, escala))
    pix.save(destino, jpg_quality=CALIDAD)
    return pix.width, pix.height


def main():
    for carpeta, _ in DESTINOS.values():
        os.makedirs(os.path.join(RAIZ, 'assets', carpeta), exist_ok=True)

    pedidos = sys.argv[1:]
    desconocidos = [a for a in pedidos if a not in ALBUMES]
    if desconocidos:
        sys.exit('No hay fila para: ' + ', '.join(desconocidos))

    for album in sorted(pedidos or ALBUMES):
        for tipo, origen_rel in sorted(ALBUMES[album].items()):
            carpeta, ancho = DESTINOS[tipo]
            origen = os.path.join(RAIZ, origen_rel.replace('/', os.sep))
            destino = os.path.join(RAIZ, 'assets', carpeta, album + '.jpg')

            if not os.path.exists(origen):
                print('%-13s %-7s FALTA  %s' % (album, tipo, origen_rel))
                continue

            if ancho is None and origen.lower().endswith(('.png', '.webp', '.avif')):
                # portada en otro formato: se pasa a JPEG sin cambiar el tamano
                from PIL import Image
                Image.open(origen).convert('RGB').save(destino, 'JPEG', quality=92)
                pix = pymupdf.Pixmap(destino)
                w, h = pix.width, pix.height
            elif ancho is None:
                shutil.copyfile(origen, destino)
                pix = pymupdf.Pixmap(destino)
                w, h = pix.width, pix.height
            else:
                w, h = redimensionar(origen, destino, ancho)

            aviso = ''
            if tipo == 'cover' and abs(w - h) > 8:
                aviso = '  <- NO es cuadrada'
            print('%-13s %-7s %4dx%-4d  %3d KB%s' % (
                album, tipo, w, h, os.path.getsize(destino) // 1024, aviso))


if __name__ == '__main__':
    main()
