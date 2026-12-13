---
description: Arma la MAQUETA (contenido sin diseño) de una lista de discos nuevos de Zoom Musical
argument-hint: banda, disco, año, carpeta (uno por línea)
---

Trabajas en el proyecto "Zoom Musical", una página web de una sola hoja. El visitante elige un disco y toda la página cambia al estilo de ese disco. Los discos ya publicados sirven de modelo; usa Help! como referencia.

Discos a procesar (banda, disco, año, carpeta):

$ARGUMENTS

## Objetivo

Armar la MAQUETA de cada disco: contenido cargado, sin diseño. El diseño se agrega después, en otra pasada.

## Herramientas (ya existen, úsalas)

- `discos.json`: lista de todos los discos en orden, con `id`, `banda`, `disco`, `anio`, `carpeta` y `estado` (pendiente, maqueta, con-diseno, publicado). Si un disco de la lista no está, agrégalo con `python maqueta.py agregar` (queda en su lugar cronológico con estado `pendiente`; la `carpeta` es una ruta relativa y el último tramo basta con su comienzo).
- `python maqueta.py <comando>`: partes mecánicas. Comandos: `estado`, `agregar <id> <banda> <disco> <anio> <carpeta>` (suma un disco a `discos.json` en orden por año), `solodatos <id>` (maqueta de un disco sin carpeta ni revista, solo con los datos de la lista), `buscar <id>`, `marcar <id> <estado>`, `portada <id> <archivo>`, `tema <id> [#acento]`, `datos <id> <archivo.js>`, `faltantes <id> "texto" ...`. Ejecútalo sin argumentos para ver el detalle.
- `build_assets.py` encuentra las carpetas por el comienzo de su nombre. `python build_assets.py <id>` prepara solo ese disco.
- La lectura de la revista y la redacción de los textos las haces tú.

## Proceso por disco

1. `python maqueta.py buscar <id>`. Si no hay carpeta, usa `python maqueta.py solodatos <id>`: el disco queda con los datos de la lista y anotado en `FALTANTES.md`. Pasa al siguiente. Si hay varias carpetas que calzan, pregúntame cuál.
2. Necesitas como mínimo la imagen de la página de la revista y la portada. Si falta la imagen de la revista, deja el disco solo con los datos de la lista y anótalo. Si hay ambigüedad (varias fotos, portada ausente, imagen de baja resolución), pregúntame antes de decidir. Los nombres de archivo no siempre dicen qué es cada imagen: mira las que no queden clasificadas.
3. Lee la imagen de la revista con la herramienta de lectura de imágenes.
4. Portada: `python maqueta.py portada <id> "<archivo>"` (la registra en `build_assets.py` y la copia a `assets/covers/<id>.jpg`).
5. Escribe el objeto del disco en un archivo temporal (fuera del repo, en el directorio scratchpad de la sesión) y cárgalo con `python maqueta.py datos <id> <archivo>`. Va en su lugar cronológico.
6. Tema neutro: `python maqueta.py tema <id>`.
7. `python maqueta.py faltantes <id> ...` con cada dato o material que falte.
8. `python maqueta.py marcar <id> maqueta`.

## Qué carga la maqueta

- Portada.
- Banda, nombre del disco y año (`artist`, `title`, `year`; `id` y `navLabel` también son obligatorios).
- `issue` (línea de edición, por ejemplo "N.º 27 · Julio 1965"), `genre` y `length`, solo si la revista los trae.
- `resena`: resumida con palabras propias, nunca copia literal.
- `tracks`: tracklist completo, tal como lo trae la revista (grupos con `side`, y `start` para continuar la numeración).
- `picks`: los 3 de La Selección, con su descripción breve, también con palabras propias.
- Los nombres antes de los dos puntos (`resena`, `picks`, `tracks`, etc.) son estructura y no se cambian. En el HTML de `data.js` se usan entidades (`&middot;`, `&ordm;`) como en los demás discos.

## Qué NO lleva la maqueta

Foto de fondo (`--fondo`), velos, texturas, grano, sombras, decoración, la foto del recuadro de la reseña con su pie, y paleta o tipografías propias del disco. Eso es la segunda pasada. En el objeto, `photo` y `photoCaption` van como `''`.

## Datos que faltan

Si la revista no trae un dato (género, duración, edición), el campo queda `''` y lo anotas en `FALTANTES.md`, junto con los materiales que falten de cada disco (fondo, foto, etc.). Nunca completes datos de memoria.

## Reglas

- No uses raya (em dash) ni guion con espacios como inciso en ningún texto de la página ni en lo que me escribas. Usa coma o paréntesis.
- No afirmes como hecho lo que no esté verificado.
- Las mejoras al código existente que yo no pedí, propónmelas aparte en vez de hacerlas.
- Ante la duda, pregunta antes de agregar.
- Los discos en maqueta no se publican: no subas el número `?v=N`, no toques `ASSET_V` ni hagas `git push` por una maqueta. Las herramientas nuevas las commiteas solo cuando yo te lo confirme. (La regla de push automático vale solo para discos terminados.)
- Mira el resultado en el servidor de prueba (`python -m http.server 4173`) antes de dar un disco por listo.
- Al terminar cada pasada, muéstrame la lista de discos procesados y el contenido de `FALTANTES.md`.
