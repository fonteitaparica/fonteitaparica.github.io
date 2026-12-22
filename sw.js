/* Fonte Itaparica · permite instalar o app e receber avisos no celular.
   Não guarda páginas: sempre abre a versão mais nova. */
self.addEventListener("install",()=>self.skipWaiting());
self.addEventListener("activate",e=>e.waitUntil(self.clients.claim()));
self.addEventListener("fetch",()=>{});

self.addEventListener("push",e=>{
  let d={};try{d=e.data?e.data.json():{}}catch(x){d={title:"Fonte Itaparica",body:e.data?e.data.text():""}}
  const titulo=d.title||"Fonte Itaparica";
  e.waitUntil(self.registration.showNotification(titulo,{
    body:d.body||"",icon:"icone-v2-192.png",badge:"icone-v2-192.png",tag:d.tag||undefined,renotify:!!d.tag,
    data:{url:d.url||"./"},vibrate:[80,40,80]
  }));
});

self.addEventListener("notificationclick",e=>{
  e.notification.close();
  const alvo=new URL((e.notification.data&&e.notification.data.url)||"./",self.registration.scope).href;
  e.waitUntil(self.clients.matchAll({type:"window",includeUncontrolled:true}).then(ws=>{
    for(const w of ws){if(w.url===alvo&&"focus" in w)return w.focus()}
    return self.clients.openWindow(alvo);
  }));
});
