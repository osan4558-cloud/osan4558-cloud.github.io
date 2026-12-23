/* N버스 — 알림 전용 Service Worker (2026-12-12 · 캐시 태그 nbus4 2026-12-23)
   · fetch 를 가로채지 않는다 → index.html·앱 코드·아이콘이 새로 배포되면 그대로 바로 받아 온다(캐시에 막히지 않음).
   · 캐시(CacheStorage)를 두지 않는다 → 올려 둔 캐시 버전이 없다. 2026-12-23 새 흰 바탕 'N버스' 아이콘은
     HTML·매니페스트의 아이콘 주소 ?v=nbus4 로 브라우저·홈 화면 캐시를 바로 갱신한다.
   · 하는 일은 하나뿐: 기사 앱이 띄우는 폰 상단 알림(showNotification) 표시와,
     그 알림을 누르면 열려 있는 기사 앱을 앞으로 가져오는 것.
   · 화면이 꺼져 있을 때 울리는 백그라운드 푸시는 플레이스토어 네이티브 앱 단계에서 붙인다. */
self.addEventListener('install', function(){
  self.skipWaiting();          /* 새 worker 가 바로 대기열을 건너뛰고 활성화된다 */
});

self.addEventListener('activate', function(event){
  event.waitUntil(self.clients.claim());
});

self.addEventListener('notificationclick', function(event){
  event.notification.close();
  var url = (event.notification.data && event.notification.data.url) || '/n3-bus/driver/';
  event.waitUntil(
    self.clients.matchAll({type:'window', includeUncontrolled:true}).then(function(list){
      for(var i=0;i<list.length;i++){
        var c = list[i];
        try{ if(c.url && c.url.indexOf('/n3-bus/') >= 0){ return c.focus(); } }catch(e){}
      }
      if(list.length){ try{ return list[0].focus(); }catch(e){} }
      if(self.clients.openWindow) return self.clients.openWindow(url);
    })
  );
});
