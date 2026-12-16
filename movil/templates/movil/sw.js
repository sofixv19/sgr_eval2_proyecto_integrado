/* SGR Móvil v{{ version }} - service worker.
   Guarda en el teléfono solo archivos estáticos y la pantalla "sin conexión".
   Las páginas con datos (compromisos, evidencias) siempre se piden al servidor
   y nunca se guardan en el teléfono (confidencialidad, Ley 21.719). */
const CACHE = 'sgr-movil-{{ version }}';
const ARCHIVOS = [{% for a in archivos %}'{{ a|escapejs }}'{% if not forloop.last %}, {% endif %}{% endfor %}];
const SIN_CONEXION = '{{ sin_conexion|escapejs }}';
const ESTATICOS = '{{ estaticos|escapejs }}';

self.addEventListener('install', (evento) => {
  evento.waitUntil(caches.open(CACHE).then((cache) => cache.addAll(ARCHIVOS)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (evento) => {
  evento.waitUntil(
    caches.keys()
      .then((nombres) => Promise.all(nombres.filter((n) => n.startsWith('sgr-movil-') && n !== CACHE).map((n) => caches.delete(n))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (evento) => {
  const pedido = evento.request;
  if (pedido.method !== 'GET') return;
  const url = new URL(pedido.url);
  if (url.origin !== self.location.origin) return;
  if (pedido.mode === 'navigate') {
    evento.respondWith(fetch(pedido).catch(() => caches.match(SIN_CONEXION)));
    return;
  }
  if (url.pathname.startsWith(ESTATICOS)) {
    evento.respondWith(caches.match(pedido, { ignoreSearch: true }).then((guardado) => guardado || fetch(pedido)));
  }
});
