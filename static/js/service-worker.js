const CACHE_NAME = 'rpi-pwa-cache-v1';
const urlsToCache = [
  '/', // Главная страница
  '/offline', // <--- добавляем оффлайн-страницу
  '/static/manifest.json',
  '/static/css/style.css', // Ваш CSS
  '/static/js/main.js',    // Ваш JS
  '/static/js/index.js',    // Ваш JS
  '/static/images/icon-192x192.png'
  // Добавьте все критически важные статические ресурсы
];

// Установка: Кэширование статических ресурсов
self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => {
        console.log('Opened cache');
        return cache.addAll(urlsToCache);
      })
  );
});


self.addEventListener('fetch', event => {
  event.respondWith(
    caches.match(event.request)
      .then(response => {
        if (response) {
          return response;
        }
        return fetch(event.request)
          .catch(() => {
            return caches.match('/offline');
          });
      })
  );
});

// Активация: Очистка старых кэшей
self.addEventListener('activate', event => {
  const cacheWhitelist = [CACHE_NAME];
  event.waitUntil(
    caches.keys().then(cacheNames => {
      return Promise.all(
        cacheNames.map(cacheName => {
          if (cacheWhitelist.indexOf(cacheName) === -1) {
            return caches.delete(cacheName);
          }
        })
      );
    })
  );
});