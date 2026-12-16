/* Fonte Itaparica · permite instalar o app na tela inicial. Não guarda páginas: sempre abre a versão mais nova. */
self.addEventListener("install",()=>self.skipWaiting());
self.addEventListener("activate",e=>e.waitUntil(self.clients.claim()));
self.addEventListener("fetch",()=>{});
