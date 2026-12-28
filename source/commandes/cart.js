/* ---------- commandes ----------
   SHEET_URL : adresse du script Google Sheet (tools/commandes/commandes-nervina.gs), vide tant qu'il n'est pas installé.
   Web3Forms sert d'envoi principal en attendant, puis de secours si le script ne répond pas. */
const SHEET_URL='https://script.google.com/macros/s/AKfycbysx6KaUqIyaMgpS2NEDGcH-Leh8DYf60wB5FL_taELUM29Gi8DXo_dQtp6-j1mV8YO2A/exec';
const ORDER_URL='https://api.web3forms.com/submit';
const ORDER_KEY='90bf39e5-352f-40ee-9511-8b1587f67681';
const PEND={get(){try{return JSON.parse(localStorage.getItem('nv_pending')||'[]')}catch(_){return[]}},set(q){try{q.length?localStorage.setItem('nv_pending',JSON.stringify(q.slice(-5))):localStorage.removeItem('nv_pending')}catch(_){}},
 add(o){this.set([...this.get().filter(x=>x.ref!==o.ref),o])},del(r){this.set(this.get().filter(x=>x.ref!==r))}};
const artTxt=o=>o.articles.map(a=>`${a.qte} × ${a.nom} – ${MAD(a.prix*a.qte)}`).join('\n');
const waTel=t=>'https://wa.me/'+t.replace(/\D/g,'').replace(/^00/,'').replace(/^0/,'212');
const orderMsg=o=>`Bonjour Nervina, je souhaite commander${o.ref?` (réf. ${o.ref})`:''} :\n${artTxt(o)}\n\nTotal : ${MAD(o.total)}\nAcompte (30 %) : ${MAD(o.acompte)}\nReste à la livraison : ${MAD(o.reste)}\n\nNom : ${o.nom}\nTéléphone : ${o.tel}\nVille : ${o.ville}\nAdresse : ${o.adresse}${o.remarque?`\nRemarque : ${o.remarque}`:''}`;
async function postOrder(url,body,ms){const ac=new AbortController(),t=setTimeout(()=>ac.abort(),ms);
 try{const r=await fetch(url,{method:'POST',body,signal:ac.signal});return{http:r.status,j:await r.json().catch(()=>null)}}finally{clearTimeout(t)}}
/* renvoie {ok} seulement quand le service a confirmé avoir reçu la commande */
async function sendOrder(o){
 PEND.add(o);let why='';
 if(SHEET_URL){try{const{http,j}=await postOrder(SHEET_URL,JSON.stringify(o),20000);if(j&&j.ok&&j.mail!==false){PEND.del(o.ref);return{ok:true}}if(j&&j.ok)why='S-mail';else why='S'+http}catch(e){why='S-'+(e.name==='AbortError'?'lent':'réseau')}}
 try{const f=new FormData(),d={access_key:ORDER_KEY,from_name:'Boutique Nervina',subject:`Nouvelle commande ${o.ref} – ${o.articles[0].nom}${o.articles.length>1?` + ${o.articles.length-1}`:''} – acompte ${MAD(o.acompte)}`,
   'Produits':artTxt(o),'Total':MAD(o.total),'Acompte à recevoir (30 %)':MAD(o.acompte),'Reste à la livraison':MAD(o.reste),'Client':o.nom,'Téléphone':o.tel,'WhatsApp client':waTel(o.tel),'Ville':o.ville,'Adresse':o.adresse,'Remarque':o.remarque||'—','Référence':o.ref};
  if(o.email)d.email=o.email;for(const k in d)f.append(k,d[k]);
  const{http,j}=await postOrder(ORDER_URL,f,15000);if(j&&j.success===true){PEND.del(o.ref);return{ok:true}}why+=' W'+http}catch(e){why+=' W-'+(e.name==='AbortError'?'lent':'réseau')}
 if(why.startsWith('S-mail')){PEND.del(o.ref);return{ok:true}}
 return{ok:false,why:why.trim()}}
/* commandes restées sur l'appareil après une coupure : nouvel essai à la visite suivante */
setTimeout(()=>{const q=PEND.get();PEND.set(q.filter(o=>o.ref&&o.articles&&Date.now()-Date.parse(o.date)<12096e5));PEND.get().forEach(o=>sendOrder(o))},3000);

const WA_ICON='<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" style="flex:none"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.4.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.5-.3Z"/></svg>';
const RLOGO='<div class="rc-logo"><svg width="34" height="34" viewBox="0 0 30 30" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M5 27V13a10 10 0 0 1 20 0v14"/><path d="M9 25v-6h12v6M8 21h14" stroke-width="1.4"/></svg><div><b>NERVINA</b><small>MAROC</small></div></div>';
const rcTotals=(t,a)=>`<div class="rc-tot"><span>Total</span><span>${MAD(t)}</span></div></div>
 <div class="rc-stub"><div class="rc-ac"><span>Acompte à verser<small>30 %, pour lancer la fabrication</small></span><b>${MAD(a)}</b></div><div class="rc-re"><span>Reste à la livraison</span><span>${MAD(t-a)}</span></div>`;
const cof={on:'',ot:'',ov:'',oa:'',oe2:'',om:''};
function openCart(){
  const items=Object.entries(cart).filter(([id])=>CP(id)),tt=total(),ac=Math.round(tt*.3);
  const inp=(i,l,x)=>`<label for="${i}">${l}<input id="${i}" value="${esc(cof[i])}" ${x}></label>`;
  layer.innerHTML=`<div class="veil" id="vl"></div><aside class="drawer co" role="dialog" aria-modal="true" aria-label="Votre commande"><div class="dh"><h2>Votre commande</h2><button class="ib" id="cx">Fermer</button></div>
  <div class="db" id="cob">${items.length?`<div class="rc"><div class="rc-main">
   ${items.map(([id,n])=>{const p=CP(id);return `<div class="rc-li">${ph(p)}<div class="rc-n"><b>${esc(CT(id))}</b><div class="qty"><button data-q="${esc(id)}" data-d="-1" aria-label="Moins">−</button><span>${n}</span><button data-q="${esc(id)}" data-d="1" aria-label="Plus">+</button></div></div><div class="rc-p"><span>${MAD(CPR(id)*n)}</span><button class="rm" data-r="${esc(id)}">Retirer</button></div></div>`}).join('')}
   ${rcTotals(tt,ac)}</div></div>
  <form class="cof" id="ofm" novalidate><h3>Vos coordonnées</h3><p class="note">Rien à payer maintenant. Nous vous appelons sous 24 h pour confirmer la commande et l’acompte.</p>
   ${inp('on','Nom et prénom','autocomplete="name"')}${inp('ot','Téléphone','type="tel" inputmode="tel" autocomplete="tel" placeholder="06 12 34 56 78"')}${inp('ov','Ville','autocomplete="address-level2"')}${inp('oa','Adresse de livraison','autocomplete="street-address"')}${inp('oe2','E-mail (facultatif)','type="email" inputmode="email" autocomplete="email"')}${inp('om','Remarque (facultatif)','placeholder="Finition, dimensions, étage…"')}
   <p class="oerr" id="oe" role="alert"></p><button class="btn wide" id="os" type="submit">Valider la commande</button>
   <a class="btn ghost wide owa" id="ow" href="#" target="_blank" rel="noopener">${WA_ICON}Commander par WhatsApp</a></form>`
   :'<p class="empty">Votre panier est vide.</p><a class="btn wide" href="#catalogue" id="cc">Voir le catalogue</a>'}</div></aside>`;
  const close=()=>{layer.innerHTML='';document.removeEventListener('keydown',k)};const k=e=>{if(e.key==='Escape')close()};document.addEventListener('keydown',k);
  $('#vl').onclick=close;$('#cx').onclick=close;$('#cx').focus();if($('#cc'))$('#cc').onclick=close;
  const again=()=>{const y=$('#cob').scrollTop;saveCart();updCnt();document.removeEventListener('keydown',k);openCart();$('#cob').scrollTop=y};
  layer.querySelectorAll('[data-q]').forEach(b=>b.onclick=()=>{const id=b.dataset.q;cart[id]=(cart[id]||0)+ +b.dataset.d;if(cart[id]<=0)delete cart[id];if(cart[id]>20)cart[id]=20;again()});
  layer.querySelectorAll('[data-r]').forEach(b=>b.onclick=()=>{delete cart[b.dataset.r];again()});
  if(!$('#ofm'))return;
  const mk=ref=>({ref,date:new Date().toISOString(),nom:cof.on.trim(),tel:cof.ot.trim(),ville:cof.ov.trim(),adresse:cof.oa.trim(),email:cof.oe2.trim(),remarque:cof.om.trim(),articles:items.map(([id,n])=>({nom:CT(id),qte:n,prix:CPR(id)})),total:tt,acompte:ac,reste:tt-ac});
  const u=()=>{$('#ow').href=WAU(orderMsg(mk('')))};
  Object.keys(cof).forEach(i=>$('#'+i).oninput=e=>{cof[i]=e.target.value;e.target.removeAttribute('aria-invalid');u()});u();
  $('#ofm').onsubmit=e=>{e.preventDefault();Object.keys(cof).forEach(i=>cof[i]=$('#'+i).value);
   const bad=[['on',!cof.on.trim(),'votre nom'],['ot',cof.ot.replace(/\D/g,'').length<9,'un numéro de téléphone valide'],['ov',!cof.ov.trim(),'votre ville'],['oa',!cof.oa.trim(),'votre adresse'],['oe2',!!cof.oe2.trim()&&!/^\S+@\S+\.\S+$/.test(cof.oe2.trim()),'un e-mail valide']].filter(x=>x[1]);
   ['on','ot','ov','oa','oe2'].forEach(i=>$('#'+i).toggleAttribute('aria-invalid',false));
   if(bad.length){bad.forEach(x=>$('#'+x[0]).setAttribute('aria-invalid','true'));$('#oe').textContent='Il manque : '+bad.map(x=>x[2]).join(', ')+'.';$('#'+bad[0][0]).focus();return}
   showReceipt(mk('N'+Date.now().toString(36).toUpperCase().slice(-6)))};
}
function showReceipt(o){
  layer.querySelector('.dh h2').textContent='Votre reçu';
  const d=new Date(o.date).toLocaleDateString('fr-FR',{day:'2-digit',month:'2-digit',year:'numeric'}),box=$('#cob');
  box.innerHTML=`<div class="rc-st" id="rst" role="status"></div><article class="rc rc-final"><div class="rc-main"><div class="rc-h">${RLOGO}<dl><dt>Commande</dt><dd>${o.ref}</dd><dt>Date</dt><dd>${d}</dd></dl></div>
   <p class="rc-to"><b>${esc(o.nom)}</b><br>${esc(o.tel)}<br>${esc(o.adresse)}, ${esc(o.ville)}${o.remarque?`<br><span>${esc(o.remarque)}</span>`:''}</p>
   ${o.articles.map(a=>`<div class="rc-l"><span>${a.qte} × ${esc(a.nom)}</span><span>${MAD(a.prix*a.qte)}</span></div>`).join('')}
   ${rcTotals(o.total,o.acompte)}<p class="rc-no">Acompte non payé à ce jour. Nous convenons du paiement avec vous par téléphone.</p></div></article>
   <div class="rc-act" id="rac"></div>`;
  box.scrollTop=0;
  const st=(c,h)=>{const e=$('#rst');if(e){e.className='rc-st '+c;e.innerHTML=h}},act=h=>{const e=$('#rac');if(e)e.innerHTML=h};
  const go=async()=>{st('wait','<b>Envoi de votre commande…</b><span>Gardez cette page ouverte un instant.</span>');act('');
   const r=await sendOrder(o);
   if(r.ok){for(const k in cart)delete cart[k];saveCart();updCnt();
    st('ok',`<b>Commande reçue, merci ${esc(o.nom.split(' ')[0])}.</b><span>Nous vous appelons au ${esc(o.tel)} sous 24 h.</span>`);
    act(`<button class="btn wide" id="rpr" type="button">Imprimer ou enregistrer en PDF</button><a class="btn ghost wide owa" href="${WAU(`Bonjour Nervina, je viens de passer la commande ${o.ref} sur le site.`)}" target="_blank" rel="noopener">${WA_ICON}Nous écrire sur WhatsApp</a>`);
    if($('#rpr'))$('#rpr').onclick=()=>window.print()}
   else{st('ko',`<b>Votre commande ne nous est pas encore parvenue.</b><span>Envoyez-la par WhatsApp, tout est déjà écrit, ou réessayez. (${esc(r.why)})</span>`);
    act(`<a class="btn wide" href="${WAU(orderMsg(o))}" target="_blank" rel="noopener">${WA_ICON}Envoyer par WhatsApp</a><button class="btn ghost wide" id="rtr" type="button">Réessayer</button>`);
    if($('#rtr'))$('#rtr').onclick=go}};
  go();
}

