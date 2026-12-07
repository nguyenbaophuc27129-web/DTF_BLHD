/* STEG-SHIELD PWA Service Worker — hỗ trợ Cài đặt 1 chạm & Thông báo đẩy PCCC */
const CACHE_NAME = 'steg-shield-pwa-v1';

self.addEventListener('install', (event) => {
  self.skipWaiting();
});

self.addEventListener('activate', (event) => {
  event.waitUntil(self.clients.claim());
});

self.addEventListener('push', (event) => {
  let payload = {
    title: '🚨 BÁO ĐỘNG KHẨN CẤP PCCC — STEG-SHIELD',
    body: 'Có tín hiệu khẩn cấp trong khuôn viên trường. Chạm để mở Bảng Điều Phối ngay.',
    url: '/giao-vien.html'
  };
  try {
    if (event.data) {
      const parsed = event.data.json();
      payload = { ...payload, ...parsed };
    }
  } catch (_) {}
  event.waitUntil(
    self.registration.showNotification(payload.title, {
      body: payload.body,
      icon: '/assets/shield-icon.svg',
      badge: '/assets/shield-icon.svg',
      vibrate: [300, 100, 300, 100, 500],
      requireInteraction: true,
      data: { url: payload.url || '/giao-vien.html' }
    })
  );
});

self.addEventListener('notificationclick', (event) => {
  event.notification.close();
  const targetUrl = (event.notification.data && event.notification.data.url) || '/giao-vien.html';
  event.waitUntil(
    self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then((clients) => {
      for (const c of clients) {
        if (c.url.includes('/giao-vien') && 'focus' in c) return c.focus();
      }
      if (self.clients.openWindow) return self.clients.openWindow(targetUrl);
    })
  );
});
