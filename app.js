/* ===========================================================
   Zoom Musical - logica de la pagina
   Cambiar de album = cambiar body[data-theme] + repintar la ficha.
   =========================================================== */

const $  = (s) => document.querySelector(s);
const el = (id) => document.getElementById(id);

const byId = (id) => ALBUMS.find(a => a.id === id);

/* Version de las imagenes. Subir este numero cuando se reemplace una
   portada o una foto, si no el navegador sigue mostrando la vieja.
   En el archivo portable las rutas son data: y no se les agrega nada. */
const ASSET_V = 20;
const conVersion = (ruta) =>
  ruta.startsWith('data:') ? ruta : ruta + '?v=' + ASSET_V;

/* portada: una sola fuente de verdad para home y ficha */
const coverHTML = (a) =>
  `<img src="${conVersion(a.cover)}" alt="Portada de ${a.title}, de ${a.artist}">`;
let current = null;              // id del album abierto (null = home)
const SWITCH_MS = 300;           // debe calzar con el fade de styles.css

/* ------------------------------------------------ home: grilla */
function buildGrid(){
  el('grid').innerHTML = ALBUMS.map(a => `
    <button class="card" type="button" data-album="${a.id}">
      <div class="cover">${coverHTML(a)}</div>
      <p class="card-artist">${a.artist}</p>
      <p class="card-title">${a.title}</p>
      <p class="card-year">${a.year} &middot; ${a.length}</p>
    </button>`).join('');
}


/* ------------------------------------------- home: carrusel de fondo
   Elige discos al azar entre los que ya tienen portada y fondo. Cada
   carga de la pagina mezcla distinto. Se corre con las flechas, los
   puntos, arrastrando o solo cada pocos segundos. */
const HERO_SLIDES = 6;
const HERO_MS = 6500;
let hero = { i: 0, n: 0, timer: null, ids: [] };

const existe = (url) => fetch(url, { method: 'HEAD' }).then(r => r.ok).catch(() => false);

async function buildHero(){
  const mezcla = [...ALBUMS].sort(() => Math.random() - 0.5).slice(0, 16);
  const ok = await Promise.all(mezcla.map(async a =>
    (await existe(a.cover)) && (await existe(`assets/backgrounds/${a.id}.jpg`)) ? a : null));
  const elegidos = ok.filter(Boolean).slice(0, HERO_SLIDES);
  if (elegidos.length < 2) return;                 // sin material suficiente, no se muestra
  hero.n = elegidos.length; hero.ids = elegidos.map(a => a.id);
  el('heroTrack').innerHTML = elegidos.map((a, k) => `
    <div class="hero-slide" role="group" aria-roledescription="diapositiva" aria-label="${k + 1} de ${elegidos.length}">
      <img class="hero-bg" src="${conVersion('assets/backgrounds/' + a.id + '.jpg')}" alt="" ${k ? 'loading="lazy"' : ''}>
      <div class="hero-shade"></div>
      <div class="hero-inner">
        <button class="hero-card" type="button" data-album="${a.id}" aria-label="Abrir ${a.title}, de ${a.artist}">
          <span class="hero-cover"><img src="${conVersion(a.cover)}" alt="" ${k ? 'loading="lazy"' : ''}></span>
          <span class="hero-cap"><b>${a.artist}</b>${a.title} &middot; ${a.year}</span>
        </button>
      </div>
    </div>`).join('');
  el('heroDots').innerHTML = elegidos.map((a, k) =>
    `<button type="button" data-hero="${k}" aria-label="Ir al disco ${k + 1}"></button>`).join('');
  el('heroSlider').hidden = false;
  heroGo(0);
  heroPlay();
}

function heroGo(k){
  hero.i = (k + hero.n) % hero.n;
  el('heroTrack').style.transform = `translateX(${-100 * hero.i}%)`;
  el('heroDots').querySelectorAll('button').forEach((b, j) =>
    b.setAttribute('aria-current', String(j === hero.i)));
}
function heroPlay(){
  clearInterval(hero.timer);
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  hero.timer = setInterval(() => { if (current === null && !document.hidden) heroGo(hero.i + 1); }, HERO_MS);
}

/* arrastrar con el dedo o el mouse */
(function(){
  const s = () => el('heroSlider');
  let x0 = null, moved = false;
  document.addEventListener('pointerdown', (e) => {
    if (!e.target.closest('#heroSlider') || e.target.closest('.hero-arrow, .hero-dots')) return;
    x0 = e.clientX; moved = false;
  });
  document.addEventListener('pointerup', (e) => {
    if (x0 === null) return;
    const dx = e.clientX - x0; x0 = null;
    if (Math.abs(dx) > 50){ moved = true; heroGo(hero.i + (dx < 0 ? 1 : -1)); heroPlay(); }
  });
  /* si fue un arrastre, no abre el disco */
  document.addEventListener('click', (e) => {
    if (moved && e.target.closest('#heroSlider')){ e.stopPropagation(); e.preventDefault(); moved = false; }
  }, true);
  document.addEventListener('keydown', (e) => {
    if (current !== null || !s() || s().hidden) return;
    if (e.target.closest('input, textarea')) return;
    if (e.key === 'ArrowRight'){ heroGo(hero.i + 1); heroPlay(); }
    if (e.key === 'ArrowLeft'){ heroGo(hero.i - 1); heroPlay(); }
  });
})();

/* ------------------------------------------- nav superior
   Barra de cabecera: Grupos y Decadas abren un panel con chips (bandas o
   decadas) y la lista de discos; las demas secciones todavia no tienen
   contenido y muestran "Próximamente". */
const ICONO = {
  lupa: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 21 21"/></svg>',
  instagram: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4.2"/><circle cx="17.3" cy="6.7" r="1" fill="currentColor" stroke="none"/></svg>'
};
const MENU = [
  { id: 'inicio',    label: 'Inicio',    tipo: 'inicio' },
  { id: 'grupos',    label: 'Grupos',    tipo: 'panel' },
  { id: 'solistas',  label: 'Solistas',  tipo: 'pendiente' },
  { id: 'decadas',   label: 'Décadas',   tipo: 'panel' },
  { id: 'generos',   label: 'Géneros',   tipo: 'pendiente' },
  { id: 'ranking',   label: 'Ranking',   tipo: 'pendiente' },
  { id: 'buscar',    label: 'Buscar',    tipo: 'buscar',    icono: 'lupa' },
  { id: 'instagram', label: 'Instagram', tipo: 'pendiente', icono: 'instagram' }
];
const sinTildes = (s) => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const grupos  = () => [...new Set(ALBUMS.map(a => a.artist))];
const decadaDe = (a) => Math.floor(a.year / 10) * 10;
const decadas = () => [...new Set(ALBUMS.map(decadaDe))].sort((x, y) => x - y);
const etiquetaDecada = (d) => 'Años ' + (d >= 2000 ? d : d % 100);

let menuAbierto = null;          // id de MENU abierto, o null
let chipActivo = { grupos: null, decadas: null };

function buildSwitcher(){
  el('switcher').innerHTML = `
    <button type="button" class="sw-burger" aria-label="Menú" aria-expanded="false"><span></span><span></span><span></span></button>
    <ul class="sw-menu">${MENU.map(m =>
      `<li><button type="button" class="sw-item${m.icono ? ' sw-icon' : ''}"${m.icono ? ` aria-label="${m.label}"` : ''} ${m.tipo === 'inicio' ? 'data-go-home' : `data-menu="${m.id}"`} aria-expanded="false">${m.icono ? `${ICONO[m.icono]}<span class="sw-text">${m.label}</span>` : m.label}${m.tipo === 'panel' ? '<span class="sw-caret" aria-hidden="true">&#9662;</span>' : ''}</button></li>`
    ).join('')}</ul>
    <div class="sw-panel" id="swPanel" hidden></div>`;
}

function renderPanel(){
  const panel = el('swPanel');
  const m = MENU.find(x => x.id === menuAbierto);
  if (!m){ panel.hidden = true; return; }
  if (m.tipo === 'pendiente'){
    panel.innerHTML = `<p class="sw-title">${m.label}</p><p class="sw-pending">Próximamente</p>`;
    panel.hidden = false;
    return;
  }
  if (m.tipo === 'buscar'){
    panel.innerHTML = `<input type="search" id="swSearch" class="sw-search" placeholder="Buscar disco o artista" autocomplete="off" aria-label="Buscar disco o artista"><div class="sw-albums" id="swResults"></div>`;
    panel.hidden = false;
    renderResultados('');
    el('swSearch').focus();
    return;
  }
  const esGrupos = m.id === 'grupos';
  const chips = esGrupos ? grupos() : decadas();
  const chip = chipActivo[m.id];
  const lista = ALBUMS.filter(a => esGrupos ? a.artist === chip : decadaDe(a) === chip);
  panel.innerHTML = `
    <div class="sw-chips" role="tablist">${chips.map(c => `
      <button type="button" class="sw-chip" data-chip="${c}" aria-pressed="${c === chip}">${esGrupos ? c : etiquetaDecada(c)}</button>`
    ).join('')}</div>
    <div class="sw-albums">${lista.map(a => `
      <button type="button" data-album="${a.id}">${a.navLabel}<small>${esGrupos ? a.year : a.artist + ' · ' + a.year}</small></button>`
    ).join('')}</div>`;
  panel.hidden = false;
}

function renderResultados(q){
  const t = sinTildes(q.trim());
  const lista = t ? ALBUMS.filter(a => sinTildes(a.title + ' ' + a.artist + ' ' + a.navLabel).includes(t)) : [];
  el('swResults').innerHTML = !t ? '' : lista.length
    ? lista.map(a => `<button type="button" data-album="${a.id}">${a.navLabel}<small>${a.artist} · ${a.year}</small></button>`).join('')
    : '<p class="sw-pending">Sin resultados</p>';
  markSwitcher();
}

function abrirMenu(id){
  if (id === null || id === menuAbierto){
    menuAbierto = null;
  } else {
    menuAbierto = id;
    /* al abrir, el chip parte en el del disco que se esta viendo */
    const actual = current ? byId(current) : null;
    if (id === 'grupos' && chipActivo.grupos === null)
      chipActivo.grupos = actual ? actual.artist : grupos()[0];
    if (id === 'decadas' && chipActivo.decadas === null)
      chipActivo.decadas = actual ? decadaDe(actual) : decadas()[0];
    if (actual && id === 'grupos') chipActivo.grupos = actual.artist;
    if (actual && id === 'decadas') chipActivo.decadas = decadaDe(actual);
  }
  renderPanel();
  markSwitcher();
}

function markSwitcher(){
  el('switcher').querySelectorAll('.sw-item').forEach(b => {
    b.setAttribute('aria-expanded', String(b.dataset.menu === menuAbierto));
  });
  el('swPanel').querySelectorAll('[data-album]').forEach(b => {
    b.setAttribute('aria-current', String(b.dataset.album === current));
  });
}

function cerrarBurger(){
  const b = el('switcher').querySelector('.sw-burger');
  el('switcher').classList.remove('is-open');
  b.setAttribute('aria-expanded', 'false');
}

/* ------------------------------------------- pintar la ficha */
function paint(a){
  el('cover').innerHTML  = coverHTML(a);
  el('artist').innerHTML = a.artist;
  el('title').innerHTML  = a.title;
  el('year').innerHTML   = a.released || a.year;  /* fecha exacta en su pais de origen, si se conoce */
  /* hay paginas que no traen genero o duracion: se arma solo con lo que hay */
  const meta = [a.genre, a.length].filter(Boolean).join(' &middot; ');
  el('meta').innerHTML   = meta;
  el('meta').hidden      = !meta;
  el('photo').innerHTML  = a.photo
    ? `<img src="${conVersion(a.photo)}" alt="${a.photoCaption}">` : '';
  el('photoCaption').innerHTML = a.photoCaption;

  el('resena').innerHTML = a.resena.map(p => `<p>${p}</p>`).join('');

  el('tracks').innerHTML = a.tracks.map(group => `
    ${group.side ? `<p class="side-label">${group.side}</p>` : ''}
    <ol class="tl" style="counter-reset:t ${(group.start || 1) - 1}">
      ${group.items.map(([name, dur]) => `
        <li><span class="tl-name">${name}</span>${dur ? `<span class="tl-dur">${dur}</span>` : ''}</li>
      `).join('')}
    </ol>`).join('');

  el('picks').innerHTML = a.picks.map(([t, d]) =>
    `<li><b>${t}</b><span>${d}</span></li>`
  ).join('');

  /* anterior / siguiente, en orden cronologico */
  const i = ALBUMS.indexOf(a);
  const prev = ALBUMS[(i - 1 + ALBUMS.length) % ALBUMS.length];
  const next = ALBUMS[(i + 1) % ALBUMS.length];
  el('prev').innerHTML = `<small>&#8592; Anterior</small><strong>${prev.title}</strong>`;
  el('next').innerHTML = `<small>Siguiente &#8594;</small><strong>${next.title}</strong>`;
  el('prev').dataset.album = prev.id;
  el('next').dataset.album = next.id;
}

/* ------------------------------------------- cambios de vista */

/* El tema manda: si en el CSS declaro --fondo para este album, marco el
   body para que se aplique la foto de fondo. Asi la lista de albumes con
   foto vive en un solo lugar (styles.css) y no hay que repetirla aca. */
function setTheme(id){
  document.body.dataset.theme = id;
  const fondo = getComputedStyle(document.body).getPropertyValue('--fondo').trim();
  document.body.dataset.fondo = fondo && fondo !== 'none' ? 'si' : 'no';
  /* tono del fondo del tema: decide si "Zoom" va en negro o en blanco */
  const bg = getComputedStyle(document.body).getPropertyValue('--bg').trim();
  const px = document.createElement('canvas').getContext('2d');
  px.fillStyle = '#000'; px.fillStyle = bg;
  const n = parseInt(px.fillStyle.slice(1), 16);
  const lin = v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); };
  const lum = .2126 * lin(n >> 16 & 255) + .7152 * lin(n >> 8 & 255) + .0722 * lin(n & 255);
  document.body.dataset.tone = lum > .18 ? 'light' : 'dark';
}

function transition(fn){
  document.body.classList.add('is-switching');
  setTimeout(() => {
    fn();
    window.scrollTo({ top: 0, behavior: 'instant' in window ? 'instant' : 'auto' });
    document.body.classList.remove('is-switching');
  }, SWITCH_MS);
}

function openAlbum(id, push = true){
  const a = byId(id);
  if (!a || id === current) return;
  transition(() => {
    current = id;
    setTheme(id);
    paint(a);
    el('home').hidden = true;
    el('album').hidden = false;
    markSwitcher();
    document.title = `${a.artist} - ${a.title} | Zoom Musical`;
  });
  if (push) history.pushState({ id }, '', '#' + id);
}

function goHome(push = true){
  if (current === null) return;
  transition(() => {
    current = null;
    setTheme('home');
    el('album').hidden = true;
    el('home').hidden = false;
    markSwitcher();
    document.title = 'Zoom Musical - Discos que marcaron una época';
  });
  if (push) history.pushState({ id: null }, '', '#');
}

/* ------------------------------------------- eventos */
document.addEventListener('input', (e) => {
  if (e.target.id === 'swSearch') renderResultados(e.target.value);
});

document.addEventListener('click', (e) => {
  const home = e.target.closest('[data-go-home]');
  if (home){ e.preventDefault(); abrirMenu(null); cerrarBurger(); goHome(); return; }

  const hp = e.target.closest('.hero-prev'), hn = e.target.closest('.hero-next'), hd = e.target.closest('[data-hero]');
  if (hp || hn || hd){ heroGo(hd ? Number(hd.dataset.hero) : hero.i + (hn ? 1 : -1)); heroPlay(); return; }

  const burger = e.target.closest('.sw-burger');
  if (burger){
    const abierto = el('switcher').classList.toggle('is-open');
    burger.setAttribute('aria-expanded', String(abierto));
    if (!abierto) abrirMenu(null);
    return;
  }

  const item = e.target.closest('[data-menu]');
  if (item){ abrirMenu(item.dataset.menu); return; }

  const chip = e.target.closest('[data-chip]');
  if (chip){
    const v = menuAbierto === 'decadas' ? Number(chip.dataset.chip) : chip.dataset.chip;
    chipActivo[menuAbierto] = v;
    renderPanel(); markSwitcher();
    return;
  }

  const pick = e.target.closest('[data-album]');
  if (pick){
    if (pick.closest('#swPanel')){ abrirMenu(null); cerrarBurger(); }   // elegir un disco cierra el panel
    openAlbum(pick.dataset.album);
    return;
  }

  /* un clic fuera de la barra cierra el panel */
  if (menuAbierto !== null && !e.target.closest('#switcher')) abrirMenu(null);
});

document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape' && menuAbierto !== null){ abrirMenu(null); return; }
  if (current === null) return;
  if (e.key === 'Escape') goHome();
  if (e.key === 'ArrowRight') el('next').click();
  if (e.key === 'ArrowLeft')  el('prev').click();
});

window.addEventListener('popstate', () => {
  const id = location.hash.slice(1);
  byId(id) ? openAlbum(id, false) : goHome(false);
});

/* ------------------------------------------- textos que dependen del catalogo */
const NUMEROS = ['cero', 'un', 'dos', 'tres', 'cuatro', 'cinco', 'seis',
                 'siete', 'ocho', 'nueve', 'diez', 'once', 'doce', 'trece',
                 'catorce', 'quince', 'dieciseis', 'diecisiete', 'dieciocho',
                 'diecinueve', 'veinte'];

function buildCatalogTexts(){
  const anos = ALBUMS.map(a => a.year);
  const n = ALBUMS.length;
  /* "once" en vez de "11"; pasado el final de la lista usa el numero,
     pero como texto: si queda numero, poner la mayuscula tira error */
  const palabra = NUMEROS[n] || String(n);

  el('kicker').textContent = Math.min(...anos) + ' - ' + Math.max(...anos);
  el('footCount').textContent = n + ' álbumes';
  el('lead').textContent =
    palabra[0].toUpperCase() + palabra.slice(1) + ' álbumes, ' + palabra +
    ' mundos. Elige uno y la revista entera se vuelve de su color.';
}

/* ------------------------------------------- arranque */
buildCatalogTexts();
buildGrid();
buildSwitcher();
buildHero();
markSwitcher();

const start = location.hash.slice(1);
if (byId(start)) openAlbum(start, false);

/* precarga: deja las portadas listas para que el cambio sea instantaneo */
