# Page d'accueil « boutique pro » : slider plein écran, bandeau défilant d'annonces, réassurance,
# univers, carrousels produits, bannière promo, bannière sur mesure, étapes, Instagram.
# GSAP + ScrollTrigger (apparitions), Lenis (défilement doux sur ordinateur).
import importlib.util, os, re, shutil, json, urllib.parse
from PIL import Image

VEND = '/tmp/claude-0/-home-claude/ff2ae7a3-8d31-5e47-be59-c1e595b976e6/scratchpad/vend'
ORIG = '/mnt/user-data/uploads/jgus0t-ph-files-2026-10-21-102141/'

# (nom, image produit locale, recadrage (l,t,r,b) ou None, largeur max)
ASSETS = [
    ('promo-signature', 'meuble-tv-arrondis-3', (0, 270, 1254, 1106), 1254),
    ('banner-sur-mesure', 'set-2-tables-basses-organiques-3', None, 1600),
    ('ig-1', 'table-de-chevet-canne-5', None, 700),
    ('ig-2', 'table-basse-ovale-noire-mdf-2', None, 700),
    ('ig-3', 'table-a-manger-ronde-travertin-4-chaises-2', None, 700),
    ('ig-4', 'table-de-chevet-duo-curve-1', None, 700),
    ('ig-5', 'table-basse-ovale-design-2', None, 700),
    ('ig-6', 'table-basse-ronde-noyer-metal-noir-2', None, 700),
]

HOME = {
  'slides': [
    {'img': 'images/home/slide-tables.webp', 'imgm': 'images/home/slide-tables-m.webp', 'pos': '50% 65%', 'posm': '50% 75%', 'k': 'Collection Tables', 't': 'Des tables basses sculpturales',
     'd': 'Noyer, marbre, verre et travertin, pour un salon qui a du caractère.', 'cta': 'Voir les tables', 'href': '#c-tables', 'cta2': 'Table Ronde Luxe', 'href2': '#p-table-basse-ronde-luxe', 'alt': 'Table basse ronde en noyer et verre fumé dans un salon, la nuit'},
    {'img': 'images/home/slide-chambres.webp', 'imgm': 'images/home/slide-chambres-m.webp', 'pos': '60% 55%', 'posm': '50% 70%', 'k': 'Collection Chambres', 't': 'Le calme, en noyer',
     'd': 'Tables de chevet aux lignes arrondies, fabriquées à la main au Maroc.', 'cta': 'Voir les chambres', 'href': '#c-chambres', 'alt': 'Table de chevet arrondie sous une arche marocaine'},
    {'img': 'images/home/slide-entree.webp', 'imgm': 'images/home/slide-entree-m.webp', 'pos': '50% 70%', 'posm': '40% 80%', 'k': "Meubles d'entrée", 't': 'Une entrée qui accueille',
     'd': 'Console en arche et miroirs organiques, pour soigner la première impression.', 'cta': 'Découvrir la console', 'href': '#p-console-arche-miroirs-organiques', 'alt': 'Console en arche avec miroirs organiques'},
    {'img': 'images/home/slide-sur-mesure.webp', 'imgm': 'images/home/slide-sur-mesure-m.webp', 'pos': '50% 65%', 'posm': '50% 75%', 'k': 'Fabrication sur mesure', 't': 'Vos dimensions. Votre teinte.',
     'd': 'Chaque pièce est adaptée à votre espace. Devis gratuit sur WhatsApp.', 'cta': 'Demander un devis', 'href': 'WA', 'alt': 'Table à manger ronde en noyer et quatre chaises'},
  ],
  'cats': {'tables': 'images/home/col2-tables.webp', 'tv': 'images/home/col2-tv.webp', 'entree': 'images/home/col2-entree.webp', 'chambres': 'images/home/col2-chambres.webp'},
  'catd': {'tables': 'Basses, à manger, d’appoint', 'tv': 'Suspendus ou sur pieds', 'entree': 'Consoles et miroirs', 'chambres': 'Tables de chevet'},
  'ig': ['images/home/ig-%d.webp' % i for i in range(1, 7)],
  # avis réels, repris des messages clients publiés dans la story « Avis clients » d'Instagram
  'avis': [
    {'t': "Merci beaucoup pour le meuble TV, pour la qualité du travail et pour le professionnalisme de tes équipes. Vraiment un travail magnifique ! Le résultat est exactement comme sur la photo Pinterest, reproduit à l’identique. Merci également pour le respect des délais.", 'p': 'Meuble TV sur mesure', 's': 'WhatsApp'},
    {'t': "Je tiens à remercier chaleureusement M. Salah et toute l’équipe de Nervina pour l’excellent travail réalisé dans mon séjour et ma chambre à coucher. Je suis très satisfait du résultat et je recommande vivement vos services.", 'p': 'Séjour et chambre', 's': 'Instagram'},
    {'t': "Toute ma famille a adoré les meubles, et moi aussi je suis ravie.", 'p': 'Meubles sur mesure', 's': 'WhatsApp'},
    {'t': "Un travail soigné et très professionnel. Merci beaucoup, à la prochaine inchallah !", 'p': 'Projet sur mesure', 's': 'Instagram'},
    {'t': "La qualité et la finition, tbarkallah, tout est beau. Merci encore.", 'p': 'Coiffeuse sur mesure', 's': 'WhatsApp'},
    {'t': "Bravo, top, très satisfaite.", 'n': 'Myriam', 'p': 'Meuble TV Arrondis', 's': 'Instagram'},
  ],
  'livr': [
    ('images/home/livraison-12.webp', 'images/home/livraison-12-hd.webp', 'Mur TV en noyer, niches éclairées et salon complet', 800, 1067),
    ('images/home/livraison-1.webp', 'images/home/livraison-1-hd.webp', 'Mur TV en noyer avec niches éclairées', 800, 1067),
    ('images/home/livraison-2.webp', 'images/home/livraison-2-hd.webp', 'Meuble TV suspendu en noyer, parquet à chevrons', 800, 1067),
    ('images/home/livraison-3.webp', 'images/home/livraison-3-hd.webp', 'Table basse organique en noyer massif', 800, 1067),
    ('images/home/livraison-4.webp', 'images/home/livraison-4-hd.webp', 'Buffet en noyer, portes en verre fumé', 800, 736),
    ('images/home/livraison-5.webp', 'images/home/livraison-5-hd.webp', 'Meuble TV laqué crème, arche lumineuse', 800, 1067),
    ('images/home/livraison-6.webp', 'images/home/livraison-6-hd.webp', 'Meuble TV noyer et cannage, éclairage LED', 800, 600),
    ('images/home/livraison-7.webp', 'images/home/livraison-7-hd.webp', 'Coiffeuse suspendue en noyer et crème', 800, 1067),
    ('images/home/livraison-8.webp', 'images/home/livraison-8-hd.webp', 'Mur TV en noyer, vue de face', 800, 600),
    ('images/home/livraison-9.webp', 'images/home/livraison-9-hd.webp', 'Meuble TV noyer sous un mur à moulures', 800, 1067),
    ('images/home/livraison-10.webp', 'images/home/livraison-10-hd.webp', 'Meuble TV suspendu et panneau mural LED', 800, 600),
    ('images/home/livraison-11.webp', 'images/home/livraison-11-hd.webp', 'Salon complet : table organique et meuble TV cannage', 800, 1067),
  ],
  'livrCols': {'d': [[0, 5, 6, 9], [2, 3, 8, 7], [4, 1, 10]], 'm': [[0, 5, 2, 7, 3, 6], [4, 1, 8, 9, 10]]},
  'avisUrl': 'https://www.instagram.com/stories/highlights/17938774950381191/',
  'followers': '10,7 k',
}

ICONS = {
  'truck': '<path d="M2 6h12v10H2zM14 9h4.5L22 12.5V16h-8"/><circle cx="6.5" cy="17.5" r="1.8"/><circle cx="17.5" cy="17.5" r="1.8"/>',
  'hand': '<path d="M4 20l7-7M9 11l4 4M13 4l7 7-3 3-7-7z"/>',
  'ruler': '<path d="M3 16.5L16.5 3 21 7.5 7.5 21z"/><path d="M7 12.5l2 2M10 9.5l2 2M13 6.5l2 2"/>',
  'wallet': '<rect x="3" y="6" width="18" height="13" rx="1"/><path d="M3 10h18M15.5 14.5h2.5"/>',
  'chat': '<path d="M4 5h16v11H9l-5 4z"/><path d="M8 10h8"/>',
  'box': '<path d="M3 7l9-4 9 4v10l-9 4-9-4z"/><path d="M3 7l9 4 9-4M12 11v10"/>',
  'arrowl': '<path d="M15 5l-7 7 7 7"/>', 'arrowr': '<path d="M9 5l7 7-7 7"/>',
  'ig': '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor"/>',
}

ACCUEIL = r'''accueil(){
  const L=vis(),H=__HOME__,ICO2=__ICONS__,ic=(k,c='')=>`<svg class="ic ${c}" viewBox="0 0 24 24" aria-hidden="true">${ICO2[k]}</svg>`;
  const wa=WAU('Bonjour Nervina, je souhaite un devis pour un meuble sur mesure.');
  const sl=H.slides.filter(s=>!s.pid||prod(s.pid));const n=sl.length;
  const href=h=>h==='WA'?wa:h,ext=h=>h==='WA'?' target="_blank" rel="noopener"':'';
  const usp=[['truck','Livraison partout au Maroc','Frais confirmés avant commande'],['hand','Fabrication artisanale','Dans notre atelier au Maroc'],['ruler','Sur mesure','Dimensions et teintes au choix'],['wallet','Paiement en deux fois','30 % à la commande, 70 % à la livraison']];
  const sig=prod('meuble-tv-arrondis');
  const NOHOME=['table-basse-amazonica','meuble-tv-arrondis'];const byCol=c=>L.filter(p=>p.col===c&&!NOHOME.includes(p.id));
  const best=['table-de-chevet-duo-curve','table-basse-london','console-arche-miroirs-organiques','table-a-manger-ronde-travertin-4-chaises','table-de-chevet-cloud-noyer','table-basse-ronde-marbre-bois','table-de-chevet-canne'].map(prod).filter(p=>p&&!p.hidden);
  const rail=(id,k,t,list,all)=>list.length?`<section class="sec2"><div class="sh rv"><div><p class="eyebrow">${k}</p><h2>${t}</h2></div><div class="sh-r">${all?`<a class="lnk" href="${all}">Tout voir</a>`:''}<div class="rail-nav"><button class="rn" data-rail="${id}" data-d="-1" aria-label="Précédent">${ic('arrowl')}</button><button class="rn" data-rail="${id}" data-d="1" aria-label="Suivant">${ic('arrowr')}</button></div></div></div><div class="rail" id="${id}">${list.map(card).join('')}</div></section>`:'';
  const ig=String(S.settings.instagram||'').replace(/^@/,'');
  return `<h1 class="sr">Nervina Maroc : meubles sur mesure faits main au Maroc, meubles TV, tables basses, consoles et tables de chevet</h1>
<a class="mban bleed" href="#catalogue" aria-label="Découvrir la collection : meuble TV, tables basses, console d'entrée, table de chevet"><picture><source media="(min-width:761px)" srcset="images/home/banniere-8-ordinateur.webp" width="1920" height="820"><img src="images/home/banniere-8-mobile.webp" width="1080" height="1350" alt="Une pièce pour chaque pièce : meuble TV noyer et crème, table London, console Arche, chevet arrondi, set organique et table ovale en marbre" fetchpriority="high" decoding="async"></picture></a>
<section class="usp bleed" aria-label="Nos engagements"><div class="usp-in"><div class="usp-track">${[0,1].map(k=>`<div class="usp-set"${k?' aria-hidden="true"':''}>${usp.map(u=>`<div class="usp-i">${ic(u[0])}<div><b>${u[1]}</b><span>${u[2]}</span></div></div>`).join('')}</div>`).join('')}</div></div></section>
<section class="sec2"><div class="sh rv"><div><p class="eyebrow">Collections</p><h2>Explorez nos univers</h2></div><a class="lnk" href="#catalogue">Tout le catalogue</a></div>
  <div class="uvs">${S.collections.map(c=>{const im=H.cats[c.id]||(L.find(p=>p.col===c.id)||{}).imgs?.[0];return `<a class="uv rv" href="#c-${esc(c.id)}"><span class="uv-im">${im?`<img src="${im}" alt="${esc(c.name)}" loading="lazy" decoding="async">`:''}</span><span class="uv-cap"><b>${esc(c.name)}</b><small>${(n=>n+(n>1?' modèles':' modèle'))(L.filter(p=>p.col===c.id).length)}</small></span><span class="uv-go" aria-hidden="true">${ic('arrowr')}</span></a>`}).join('')}</div></section>
${rail('r-best','Les plus demandées','Nos best-sellers',best,'#catalogue')}
${sig&&!sig.hidden?`<section class="promo bleed rv-wrap"><div class="promo-in">
  <div class="promo-img rv"><img src="images/home/promo-signature.webp" alt="Meuble TV arrondis en noyer, suspendu, avec éclairage LED" loading="lazy" decoding="async"><span class="promo-badge">Notre signature</span></div>
  <div class="promo-txt rv"><p class="eyebrow">Meubles TV · Notre signature</p><h2>${esc(sig.title)}</h2>
    <p class="promo-d">Notre pièce signature : un meuble TV suspendu en noyer aux extrémités arrondies, avec un éclairage LED intégré qui réchauffe tout le salon. Fabriqué sur mesure, à vos dimensions.</p>
    <ul class="promo-l"><li>Finition noyer</li><li>Éclairage LED intégré</li><li>Fixation murale invisible</li><li>Dimensions et couleurs sur mesure</li></ul>
    <p class="promo-p">${MAD(sig.price)}</p>
    <div class="promo-cta"><a class="btn" href="#p-${esc(sig.id)}">Découvrir</a><a class="btn ghost" href="${WAU('Bonjour Nervina, je suis intéressé(e) par le '+sig.title+'.')}" target="_blank" rel="noopener">Commander sur WhatsApp</a></div>
  </div></div></section>`:''}
${rail('r-tables','Collection Tables','Tables basses et à manger',byCol('tables'),'#c-tables')}
<section class="big bleed"><img class="big-img" src="images/home/banner-sur-mesure.webp" alt="" loading="lazy" decoding="async">
  <div class="big-in rv"><p class="eyebrow">Fabrication sur mesure</p><h2>Votre meuble, à vos dimensions.</h2>
  <p>Envoyez-nous une photo de votre espace et vos mesures : nous vous proposons un devis gratuit, la teinte et les finitions qui vous ressemblent.</p>
  <div class="big-cta"><a class="btn big-b1" href="${wa}" target="_blank" rel="noopener">${ic('chat')} Devis gratuit sur WhatsApp</a></div></div></section>
${rail('r-ch','Collection Chambres','Pour la chambre',byCol('chambres'),'#c-chambres')}
<section class="sec2 steps-s"><div class="sh rv"><div><p class="eyebrow">Comment commander</p><h2>Simple, depuis chez vous</h2></div></div>
  <ol class="steps">${[['chat','Choisissez','Ajoutez vos pièces au panier ou envoyez-nous votre projet.'],['ruler','Validez en ligne','Laissez vos coordonnées : nous vous appelons pour confirmer dimensions, teinte, délai et livraison.'],['hand','Fabrication','Après un acompte de 30 %, votre meuble est fabriqué dans notre atelier.'],['box','Livraison','Livraison chez vous partout au Maroc. Vous réglez le solde de 70 %.']].map((s,i)=>`<li class="rv"><span class="st-n">${String(i+1).padStart(2,'0')}</span>${ic(s[0])}<b>${s[1]}</b><p>${s[2]}</p></li>`).join('')}</ol></section>
<section class="sec2 livr-s" aria-label="Nos livraisons"><div class="sh rv"><div><p class="eyebrow">Nos livraisons</p><h2>Livrés et posés chez nos clients</h2><p class="avis-sub">Nos réalisations, photographiées chez nos clients. Touchez une photo pour l’agrandir.</p></div><div class="sh-r"><a class="lnk" href="https://www.instagram.com/${encodeURIComponent(ig||'nervina_maroc')}/" target="_blank" rel="noopener">Plus sur Instagram</a><div class="rail-nav"><button class="rn" data-rail="r-livr" data-d="-1" aria-label="Précédent">${ic('arrowl')}</button><button class="rn" data-rail="r-livr" data-d="1" aria-label="Suivant">${ic('arrowr')}</button></div></div></div>
<div class="livr-w"><div class="livr" id="r-livr">${H.livr.map((l,i)=>`<figure class="lv"><button type="button" class="lv-b" data-lb="${i}" aria-label="Agrandir : ${esc(l[2])}"><img src="${l[0]}" alt="${esc(l[2])}" loading="lazy" decoding="async" width="${l[3]}" height="${l[4]}" style="aspect-ratio:${l[3]}/${l[4]}"><span class="lv-z" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg></span></button><figcaption>${esc(l[2])}</figcaption></figure>`).join('')}</div></div></section>
<section class="sec2 avis-s" aria-label="Avis clients"><div class="sh rv"><div><p class="eyebrow">Avis clients</p><h2>Ils nous ont fait confiance</h2><p class="avis-sub">Messages reçus de nos clients sur WhatsApp et Instagram.</p></div><a class="lnk" href="${H.avisUrl}" target="_blank" rel="noopener">Voir tous les avis</a></div>
<div class="avis">${H.avis.map(a=>`<figure class="av rv"><span class="av-q" aria-hidden="true">“</span><blockquote>${esc(a.t)}</blockquote><figcaption><b>${esc(a.n||(a.s==='WhatsApp'?'Client · WhatsApp':'Client · Instagram'))}</b><span>${esc(a.p)}</span></figcaption></figure>`).join('')}</div>
<div class="avis-band rv"><div><b>${H.followers}</b><span>abonnés sur Instagram</span></div><div><b>100 %</b><span>fait main au Maroc</span></div><div><b>30 / 70</b><span>acompte, puis solde à la livraison</span></div></div></section>
`},
'''

CARD = r'''function card(p){const i2=p.imgs&&p.imgs[1];return `<article class="pc"><a class="im" href="#p-${esc(p.id)}" aria-label="${esc(p.title)}">${ph(p)}${i2?`<img class="alt" src="${IMGSM(i2)}" alt="" loading="lazy" decoding="async">`:''}<span class="tag">Sur mesure</span></a><p class="pc-c">${esc(colName(p.col))}</p><h3><a href="#p-${esc(p.id)}">${esc(p.title)}</a></h3>${priceH(p)}<button class="btn ghost add" data-add="${esc(p.id)}">Ajouter au panier</button></article>`}'''

HELPERS = r'''
/* ---------- Lenis + GSAP + accueil pro ---------- */
const RM=matchMedia('(prefers-reduced-motion: reduce)');
let LEN=null;
(function(){
  if(!window.Lenis||RM.matches)return;
  LEN=new Lenis({autoRaf:!window.gsap,anchors:false,lerp:.1,smoothWheel:true});
  if(window.gsap){if(window.ScrollTrigger){gsap.registerPlugin(ScrollTrigger);LEN.on('scroll',ScrollTrigger.update)}gsap.ticker.add(t=>LEN.raf(t*1000));gsap.ticker.lagSmoothing(0)}
})();
const toY=y=>{if(LEN)LEN.scrollTo(y,{immediate:true,force:true});else scrollTo(0,y)};
/* bandeau d'annonces qui défile */
let ANN=null;
function annSet(){
  const el=$('#ann'),st=S.settings;if(!el)return;
  const msgs=[st.banner,...(st.annMsgs||['Paiement : 30 % à la commande, 70 % à la livraison','Fabrication artisanale et sur mesure au Maroc'])].filter(Boolean);
  el.hidden=!msgs.length;if(!msgs.length)return;
  el.innerHTML=`<span class="ann-t">${esc(msgs[0])}</span>`;
  clearInterval(ANN);if(msgs.length<2||RM.matches)return;
  let i=0,hold=false;el.onmouseenter=()=>hold=true;el.onmouseleave=()=>hold=false;
  ANN=setInterval(()=>{if(hold||document.hidden)return;const t=el.querySelector('.ann-t');t.classList.add('out');setTimeout(()=>{i=(i+1)%msgs.length;t.textContent=msgs[i];t.classList.remove('out')},350)},4200);
}
let MG=null;
function mgKill(){document.body.classList.remove('hs-in');if(MG&&MG.io)MG.io.disconnect();if(MG){try{MG.ctx&&MG.ctx.revert()}catch(e){}MG=null}}
document.addEventListener('visibilitychange',()=>{if(MG&&MG.sync)MG.sync()});
function mgInit(){
  const root=$('#hs');
  if(root){const fit=()=>root.style.setProperty('--top',Math.max(0,root.getBoundingClientRect().top+scrollY)+'px');fit();addEventListener('resize',fit)}
  MG={user:RM.matches,hover:false};
  const st=MG;
  /* carrousels produits */
  app.querySelectorAll('[data-rail]').forEach(b=>b.onclick=()=>{const r=$('#'+b.dataset.rail);if(r)r.scrollBy({left:(+b.dataset.d)*r.clientWidth*.9,behavior:RM.matches?'auto':'smooth'})});
  const railUpd=r=>{const nav=app.querySelectorAll(`[data-rail="${r.id}"]`);if(nav.length<2)return;nav[0].disabled=r.scrollLeft<8;nav[1].disabled=r.scrollLeft+r.clientWidth>=r.scrollWidth-8};
  app.querySelectorAll('.rail').forEach(r=>{railUpd(r);r.addEventListener('scroll',()=>railUpd(r),{passive:true})});
  /* slider */
  if(root){
    const slides=[...root.querySelectorAll('.hs-slide')],dots=[...root.querySelectorAll('.hs-dot')],pp=$('#hspp');let cur=0;
    st.sync=()=>{const p=st.user||st.hover||document.hidden;root.classList.toggle('paused',p);if(pp){pp.classList.toggle('is-paused',st.user);pp.setAttribute('aria-label',st.user?'Lancer le diaporama':'Mettre le diaporama en pause')}};
    const go=n=>{if(!slides.length)return;n=(n+slides.length)%slides.length;if(n===cur)return;
      slides.forEach((s,k)=>{const on=k===n;s.classList.toggle('on',on);s.classList.toggle('was',k===cur);if(on){s.removeAttribute('aria-hidden');s.inert=false;const im=s.querySelector('img');im.loading='eager'}else{s.setAttribute('aria-hidden','true');s.inert=true}});
      const nx=slides[(n+1)%slides.length];if(nx)nx.querySelector('img').loading='eager';
      dots.forEach((d,k)=>{d.classList.toggle('done',k<n);d.classList.remove('run');k===n?d.setAttribute('aria-current','true'):d.removeAttribute('aria-current')});
      void root.offsetWidth;if(dots[n])dots[n].classList.add('run');cur=n};
    dots.forEach(d=>{d.onclick=()=>go(+d.dataset.go);d.addEventListener('animationend',e=>{if(e.animationName==='hs-fill'&&d.classList.contains('run'))go(cur+1)})});
    root.querySelectorAll('[data-step]').forEach(b=>b.onclick=()=>go(cur+(+b.dataset.step)));
    if(pp)pp.onclick=()=>{st.user=!st.user;st.sync()};
    root.addEventListener('mouseenter',()=>{st.hover=true;st.sync()});root.addEventListener('mouseleave',()=>{st.hover=false;st.sync()});
    root.addEventListener('focusin',()=>{st.hover=true;st.sync()});root.addEventListener('focusout',e=>{if(!root.contains(e.relatedTarget)){st.hover=false;st.sync()}});
    let x0=null,y0=null;root.addEventListener('touchstart',e=>{x0=e.touches[0].clientX;y0=e.touches[0].clientY},{passive:true});
    root.addEventListener('touchend',e=>{if(x0==null)return;const dx=e.changedTouches[0].clientX-x0,dy=e.changedTouches[0].clientY-y0;x0=null;if(Math.abs(dx)>45&&Math.abs(dx)>Math.abs(dy))go(cur+(dx<0?1:-1))},{passive:true});
    root.addEventListener('keydown',e=>{if(e.key==='ArrowRight'||e.key==='ArrowLeft'){if(e.target.closest('.hs-ui')){e.preventDefault();go(cur+(e.key==='ArrowRight'?1:-1))}}});
    if(dots[0])dots[0].classList.add('run');
    st.sync();
    if('IntersectionObserver' in window){st.io=new IntersectionObserver(es=>document.body.classList.toggle('hs-in',es[0].isIntersecting&&es[0].intersectionRatio>.25),{threshold:[0,.25,.5]});st.io.observe(root)}
  }
  /* apparitions au défilement */
  if(window.gsap&&window.ScrollTrigger&&!RM.matches){
    gsap.registerPlugin(ScrollTrigger);
    st.ctx=gsap.context(()=>{
      gsap.set('.rv',{opacity:0,y:34});
      ScrollTrigger.batch('.rv',{start:'top 90%',once:true,onEnter:els=>gsap.to(els,{opacity:1,y:0,duration:.9,ease:'power3.out',stagger:.09,overwrite:true})});
      gsap.utils.toArray('.rail').forEach(r=>gsap.from(r.children,{opacity:0,x:40,duration:.8,ease:'power3.out',stagger:.07,scrollTrigger:{trigger:r,start:'top 88%',once:true}}));
      const big=document.querySelector('.big-img');if(big)gsap.fromTo(big,{yPercent:-10},{yPercent:10,ease:'none',scrollTrigger:{trigger:'.big',start:'top bottom',end:'bottom top',scrub:true}});
      const pimg=document.querySelector('.promo-img img');if(pimg)gsap.fromTo(pimg,{scale:1.12},{scale:1,ease:'none',scrollTrigger:{trigger:'.promo',start:'top bottom',end:'center center',scrub:true}});
      requestAnimationFrame(()=>ScrollTrigger.refresh());
    });
  }
}

/* visionneuse photos livraisons */
(function(){
  let L=[],k=0,lb=null,x0=null;
  const sv=d=>`<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg>`;
  function show(){const it=L[k];lb.querySelector('img').src=it[1];lb.querySelector('img').alt=it[2];lb.querySelector('.lb-t').textContent=it[2];lb.querySelector('.lb-c span').textContent=(k+1)+' / '+L.length}
  function open(i){L=(__LIVR__);k=i;if(!lb){lb=document.createElement('div');lb.className='lb';lb.setAttribute('role','dialog');lb.setAttribute('aria-modal','true');lb.setAttribute('aria-label','Photos de nos réalisations');
    lb.innerHTML=`<button class="lb-x" type="button" aria-label="Fermer">${sv('M6 6l12 12M18 6L6 18')}</button><button class="lb-p" type="button" aria-label="Photo précédente">${sv('M15 5l-7 7 7 7')}</button><img alt=""><p class="lb-c"><span></span><b class="lb-t"></b></p><button class="lb-n" type="button" aria-label="Photo suivante">${sv('M9 5l7 7-7 7')}</button>`;
    document.body.appendChild(lb);
    lb.addEventListener('click',e=>{if(e.target.closest('.lb-x')||e.target===lb)close();else if(e.target.closest('.lb-p'))go(-1);else if(e.target.closest('.lb-n'))go(1)});
    lb.addEventListener('touchstart',e=>{x0=e.touches[0].clientX},{passive:true});
    lb.addEventListener('touchend',e=>{if(x0===null)return;const dx=e.changedTouches[0].clientX-x0;x0=null;if(Math.abs(dx)>50)go(dx<0?1:-1)});}
    show();lb.classList.add('on');document.documentElement.style.overflow='hidden';if(LEN)LEN.stop();lb.querySelector('.lb-x').focus()}
  function close(){lb.classList.remove('on');document.documentElement.style.overflow='';if(LEN)LEN.start()}
  function go(d){k=(k+d+L.length)%L.length;show()}
  document.addEventListener('click',e=>{const b=e.target.closest('[data-lb]');if(b){e.preventDefault();open(+b.dataset.lb)}});
  document.addEventListener('keydown',e=>{if(!lb||!lb.classList.contains('on'))return;if(e.key==='Escape')close();if(e.key==='ArrowRight')go(1);if(e.key==='ArrowLeft')go(-1)});
})();
'''

CSS = r'''
/* ================= Accueil pro ================= */
html.lenis{scroll-behavior:auto}
html.lenis,html.lenis body{height:auto}
.lenis:not(.lenis-autoToggle).lenis-stopped{overflow:clip}
.lenis [data-lenis-prevent]{overscroll-behavior:contain}
html,body{overflow-x:clip}
.ann{margin-inline:calc(50% - 50vw)!important}
.bleed{margin-inline:calc(50% - 50vw)}
#waf{transition:opacity .3s,visibility .3s}body.hs-in #waf{opacity:0;visibility:hidden}
.ic{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round;flex:none}
.ic.sm{width:14px;height:14px}
/* bandeau annonces */
.ann{overflow:hidden;white-space:nowrap;text-overflow:ellipsis}
.ann-t{display:inline-block;transition:opacity .35s,transform .35s}
.ann-t.out{opacity:0;transform:translateY(-8px)}
@media(max-width:520px){.ann{font-size:.7rem;letter-spacing:.04em;padding:8px 12px}}
/* ---- slider ---- */
.hs{position:relative;overflow:hidden;background:#111213;color:#F3F0E6;height:clamp(560px,calc(100svh - 104px),860px)}
.hs-slide{position:absolute;inset:0;opacity:0;transition:opacity 1.1s cubic-bezier(.4,0,.2,1);z-index:0}
.hs-slide.on{opacity:1;z-index:2}.hs-slide.was{z-index:1}
.hs-img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:var(--pos);transform:scale(1.04)}
.hs-slide.on .hs-img{animation:hs-kb 9s ease-out forwards}
@keyframes hs-kb{from{transform:scale(1.12)}to{transform:scale(1.02)}}
.hs-slide::after{content:"";position:absolute;inset:0;z-index:1;background:linear-gradient(90deg,rgba(12,11,10,.78) 0%,rgba(12,11,10,.45) 42%,rgba(12,11,10,.05) 75%),linear-gradient(0deg,rgba(12,11,10,.55),rgba(12,11,10,0) 40%)}
.hs-cap{position:absolute;inset:0;z-index:2;display:flex;align-items:center}
.hs-in{width:100%;max-width:1200px;margin-inline:auto;padding-inline:max(16px,env(safe-area-inset-left,0px))}
.hs-cap .hs-in>*{max-width:600px}
.hs-k{font-size:.76rem;letter-spacing:.24em;text-transform:uppercase;color:#D9B88F;font-weight:500;margin:0 0 14px}
.hs-t{font-size:clamp(2.3rem,5.6vw,4.8rem);font-weight:300;line-height:1.02;letter-spacing:-.03em;margin:0;color:#F3F0E6}
.hs-d{font-size:clamp(.98rem,1.3vw,1.12rem);color:rgba(243,240,230,.86);margin:18px 0 28px;line-height:1.6;max-width:46ch}
.hs-d b{color:#F3F0E6;font-weight:500;white-space:nowrap}
.hs-cta{display:flex;gap:12px;flex-wrap:wrap}
.hs .hs-b1{background:#F3F0E6;color:#111213;min-height:50px;padding-inline:30px}
.hs .hs-b2{background:transparent;color:#F3F0E6;border:1px solid rgba(243,240,230,.6);min-height:50px;padding-inline:26px}
.hs .hs-b2:hover{background:rgba(243,240,230,.1);border-color:#F3F0E6}
.hs :focus-visible{outline-color:#D9B88F}
.hs-slide .hs-k,.hs-slide .hs-t,.hs-slide .hs-d,.hs-slide .hs-cta{opacity:0;transform:translateY(26px)}
.hs-slide.on .hs-k{animation:hs-up .8s .25s cubic-bezier(.2,.7,.2,1) forwards}
.hs-slide.on .hs-t{animation:hs-up .9s .38s cubic-bezier(.2,.7,.2,1) forwards}
.hs-slide.on .hs-d{animation:hs-up .9s .52s cubic-bezier(.2,.7,.2,1) forwards}
.hs-slide.on .hs-cta{animation:hs-up .9s .64s cubic-bezier(.2,.7,.2,1) forwards}
@keyframes hs-up{to{opacity:1;transform:none}}
.hs-ui{position:absolute;left:0;right:0;bottom:0;z-index:3;padding-bottom:26px}
.hs-row{display:flex;align-items:center;justify-content:space-between;gap:20px}
.hs-dots{display:flex;gap:18px;flex:1;max-width:620px}
.hs-dot{flex:1;min-width:44px;background:none;border:0;color:rgba(243,240,230,.6);padding:8px 0;cursor:pointer;text-align:left;font:500 .74rem var(--font);letter-spacing:.12em}
.hs-dot span{display:block;margin-bottom:8px}
.hs-dot[aria-current] {color:#F3F0E6}
.hs-dot i{display:block;height:2px;background:rgba(243,240,230,.25);position:relative;overflow:hidden}
.hs-dot i::after{content:"";position:absolute;inset:0;background:#F3F0E6;transform:scaleX(0);transform-origin:left}
.hs-dot.done i::after{transform:scaleX(1)}
.hs-dot.run i::after{animation:hs-fill 7s linear forwards}
@keyframes hs-fill{to{transform:scaleX(1)}}
.hs.paused .hs-dot.run i::after,.hs.paused .hs-slide.on .hs-img{animation-play-state:paused}
.hs-nav{display:flex;gap:8px}
.hs-btn{width:48px;height:48px;display:grid;place-items:center;background:rgba(17,18,19,.35);color:#F3F0E6;border:1px solid rgba(243,240,230,.35);cursor:pointer;border-radius:2px;-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px)}
.hs-btn:hover{background:rgba(243,240,230,.12);border-color:#F3F0E6}
.hs-btn .ic-play{display:none}.hs-btn.is-paused .ic-play{display:block}.hs-btn.is-paused .ic-pause{display:none}
@media(max-width:760px){
  .hs{height:clamp(540px,calc(100svh - 128px),760px)}
  .hs-slide::after{background:linear-gradient(0deg,rgba(12,11,10,.92) 0%,rgba(12,11,10,.72) 42%,rgba(12,11,10,.15) 72%,rgba(12,11,10,.1) 100%)}
  .hs-cap{align-items:flex-end;padding-bottom:104px}
  .hs-in{padding-inline:20px}
  .hs-t{font-size:clamp(2.1rem,9.6vw,2.8rem)}
  .hs-img{object-position:var(--posm)}
  .hs-d{margin:12px 0 20px;font-size:.95rem}
  .hs-cta .btn{flex:1;min-height:48px;padding-inline:14px}
  .hs-ui{padding-bottom:18px}
  .hs-dots{gap:8px}.hs-dot span{display:none}.hs-dot{padding:20px 0}
  .hs-btn{width:44px;height:44px}
  .hs-nav [data-step]{display:none}
}
/* ---- réassurance ---- */
.usp{background:var(--surface);border-bottom:1px solid var(--line)}
.usp-in{max-width:1200px;margin-inline:auto;padding:22px max(16px,env(safe-area-inset-left,0px));display:grid;grid-template-columns:repeat(4,1fr);gap:20px}
.usp-i{display:flex;align-items:center;gap:14px;color:var(--fg)}
.usp-i .ic{width:30px;height:30px;color:var(--accent-ink);stroke-width:1.3}
.usp-i b{display:block;font-weight:500;font-size:.92rem}.usp-i span{display:block;font-size:.8rem;color:var(--muted)}
@media(max-width:900px){.usp-in{grid-template-columns:1fr 1fr;gap:18px 14px;padding-block:20px}.usp-i{align-items:flex-start}.usp-i .ic{width:26px;height:26px}.usp-i b{font-size:.86rem}.usp-i span{font-size:.75rem}}
/* ---- sections ---- */
.sec2{padding-block:clamp(44px,6vw,80px)}
.sh{display:flex;justify-content:space-between;align-items:flex-end;gap:16px 24px;flex-wrap:wrap;margin-bottom:clamp(22px,3vw,36px)}
.sh h2{font-size:clamp(1.7rem,3.4vw,2.6rem)}
.sh-r{display:flex;align-items:center;gap:18px}
.lnk{font-size:.9rem;font-weight:500;text-decoration:none;border-bottom:1px solid currentColor;padding-bottom:2px}
.lnk:hover{color:var(--accent-ink)}
/* univers */
.cats{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}
.cat{position:relative;display:block;aspect-ratio:3/4;overflow:hidden;background:var(--surface);color:#F3F0E6;text-decoration:none;border-radius:2px}
.cat img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transition:transform .9s cubic-bezier(.2,.7,.2,1)}
.cat::after{content:"";position:absolute;inset:0;background:linear-gradient(0deg,rgba(12,11,10,.75),rgba(12,11,10,0) 55%)}
.cat:hover img{transform:scale(1.06)}
.cat-cap{position:absolute;left:0;right:0;bottom:0;z-index:1;padding:20px;display:grid;gap:2px}
.cat-cap b{font-size:1.25rem;font-weight:400;letter-spacing:-.01em}
.cat-cap small{font-size:.8rem;color:rgba(243,240,230,.75)}
.cat-cap em{font-style:normal;font-size:.82rem;font-weight:500;margin-top:8px;display:inline-flex;align-items:center;gap:6px}
.cat:hover .cat-cap em .ic{transform:translateX(4px)}.cat-cap em .ic{transition:transform .3s}
@media(max-width:900px){.cats{grid-template-columns:1fr 1fr;gap:10px}.cat-cap{padding:14px}.cat-cap b{font-size:1.05rem}}
/* carrousels */
.rail{display:grid;grid-auto-flow:column;grid-auto-columns:calc((100% - 3*20px)/4);gap:28px 20px;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;overscroll-behavior-x:contain;padding-bottom:4px}
.rail::-webkit-scrollbar{display:none}
.rail>.pc{scroll-snap-align:start}
.rail-nav{display:flex;gap:8px}
.rn{width:44px;height:44px;display:grid;place-items:center;background:transparent;border:1px solid var(--line);color:var(--fg);cursor:pointer;border-radius:2px}
.rn:hover:not(:disabled){border-color:var(--fg)}.rn:disabled{opacity:.35;cursor:default}
@media(max-width:1000px){.rail{grid-auto-columns:calc((100% - 2*16px)/3);gap:24px 16px}}
@media(max-width:700px){.rail{grid-auto-columns:72%;gap:20px 12px;margin-inline:-16px;padding-inline:16px;scroll-padding-inline:16px}.rail-nav{display:none}}
/* cartes produit */
.pc .im{position:relative}
.pc .alt{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transition:opacity .5s ease;border-radius:2px;aspect-ratio:1/1}
@media(hover:hover){.pc:hover .alt{opacity:1}}
.pc .tag{position:absolute;left:10px;top:10px;z-index:2;font-size:.66rem;letter-spacing:.14em;text-transform:uppercase;font-weight:500;padding:5px 8px;background:var(--bg);color:var(--fg);border-radius:2px}
.pc .badge~.tag,.pc .ph:has(.badge)~.tag{top:44px}
.pc-c{margin:14px 0 0;font-size:.7rem;letter-spacing:.16em;text-transform:uppercase;color:var(--muted)}
.pc h3{margin-top:4px}
/* bannière promo */
.promo{background:var(--card);border-block:1px solid var(--line)}
.promo-in{max-width:1200px;margin-inline:auto;display:grid;grid-template-columns:1.15fr 1fr;align-items:center;gap:clamp(28px,5vw,72px);padding:clamp(40px,6vw,80px) max(16px,env(safe-area-inset-left,0px))}
.promo-img{position:relative;overflow:hidden;aspect-ratio:3/2;border-radius:2px;background:var(--surface)}
.promo-img img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.promo-badge{position:absolute;left:14px;top:14px;background:#111213;color:#F3F0E6;font-size:.7rem;letter-spacing:.16em;text-transform:uppercase;padding:7px 10px;font-weight:500}
.promo-txt h2{font-size:clamp(1.9rem,3.6vw,3rem);margin-bottom:14px}
.promo-d{color:var(--muted);margin:0 0 18px;max-width:46ch}
.promo-l{list-style:none;padding:0;margin:0 0 22px;display:grid;grid-template-columns:1fr 1fr;gap:10px 18px}
.promo-l li{display:flex;gap:10px;align-items:center;font-size:.92rem}
.promo-l li::before{content:"";width:6px;height:6px;background:var(--accent);flex:none}
.promo-p{font-size:1.6rem;font-weight:500;margin:0 0 20px}.promo-p span{font-size:.75rem;letter-spacing:.16em;text-transform:uppercase;color:var(--muted);font-weight:400;margin-right:6px}
.promo-cta{display:flex;gap:12px;flex-wrap:wrap}
@media(max-width:860px){.promo-in{grid-template-columns:1fr}.promo-l{grid-template-columns:1fr}.promo-cta .btn{flex:1}}
/* bannière sur mesure */
.big{position:relative;overflow:hidden;min-height:clamp(440px,70vh,640px);display:flex;align-items:center;color:#F3F0E6;background:#111213}
.big-img{position:absolute;left:0;right:0;top:-12%;height:124%;width:100%;object-fit:cover}
.big::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(12,11,10,.82),rgba(12,11,10,.35) 60%,rgba(12,11,10,.15))}
.big-in{position:relative;z-index:1;width:100%;max-width:1200px;margin-inline:auto;padding:56px max(16px,env(safe-area-inset-left,0px))}
.big-in>*{max-width:560px}
.big .eyebrow{color:#D9B88F}
.big h2{font-size:clamp(2rem,4.4vw,3.6rem);color:#F3F0E6;margin-bottom:16px}
.big p{color:rgba(243,240,230,.85);margin:0 0 26px}
.big .big-b1{background:#F3F0E6;color:#111213;min-height:52px;padding-inline:26px;gap:10px}
@media(max-width:700px){.big::after{background:linear-gradient(0deg,rgba(12,11,10,.9),rgba(12,11,10,.55) 60%,rgba(12,11,10,.3))}.big{align-items:flex-end}.big .big-b1{width:100%}}
/* étapes */
.steps{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(4,1fr);gap:20px;counter-reset:s}
.steps li{position:relative;padding:26px 22px;border:1px solid var(--line);background:var(--card);border-radius:2px}
.steps .ic{width:30px;height:30px;color:var(--accent-ink);stroke-width:1.3;margin-bottom:14px}
.steps b{display:block;font-weight:500;margin-bottom:6px}.steps p{margin:0;color:var(--muted);font-size:.9rem}
.st-n{position:absolute;right:18px;top:18px;font-size:.75rem;letter-spacing:.14em;color:var(--muted)}
@media(max-width:900px){.steps{grid-template-columns:1fr 1fr;gap:10px}.steps li{padding:18px 16px}}
@media(max-width:480px){.steps{grid-template-columns:1fr}}
/* instagram */
.igg{display:grid;grid-template-columns:repeat(6,1fr);gap:8px}
.igt{position:relative;display:block;aspect-ratio:1;overflow:hidden;background:var(--surface);border-radius:2px}
.igt img{width:100%;height:100%;object-fit:cover;transition:transform .7s}
.igt span{position:absolute;inset:0;display:grid;place-items:center;color:#fff;background:rgba(12,11,10,.35);opacity:0;transition:opacity .3s}
.igt:hover img{transform:scale(1.06)}.igt:hover span,.igt:focus-visible span{opacity:1}
@media(max-width:700px){.igg{grid-template-columns:repeat(3,1fr);gap:4px}}
.sh .btn.ghost{gap:8px}

/* ================= MOBILE D'ABORD ================= */
.tb{display:none}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.mban{display:block;background:#EBE7D8;line-height:0}.mban img{width:100%;height:auto;display:block}
@media(max-width:760px){
  /* barre d'onglets en bas, comme une appli */
  .tb{display:grid;grid-template-columns:repeat(4,1fr);position:fixed;left:0;right:0;bottom:0;z-index:60;background:var(--bg);border-top:1px solid var(--line);padding-bottom:env(safe-area-inset-bottom,0px)}
  .tb a,.tb button{position:relative;min-height:58px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;background:none;border:0;color:var(--muted);font:500 .66rem var(--font);letter-spacing:.04em;text-decoration:none;cursor:pointer}
  .tb .ic{width:22px;height:22px}
  .tb a[aria-current]{color:var(--fg)}.tb a[aria-current]::before{content:"";position:absolute;top:0;left:30%;right:30%;height:2px;background:var(--accent)}
  .tb .tb-wa{color:var(--fg)}
  .tb-cnt{position:absolute;top:7px;left:calc(50% + 6px);min-width:17px;height:17px;padding:0 4px;border-radius:9px;background:var(--btn-bg);color:var(--btn-fg);font-size:.62rem;display:grid;place-items:center}
  .tb-cnt[data-n="0"]{display:none}
  body{padding-bottom:calc(58px + env(safe-area-inset-bottom,0px))}
  #waf{display:none!important}
  /* slider : photo en haut, texte en dessous */
  .hs{height:calc(100svh - var(--top,104px) - 58px - env(safe-area-inset-bottom,0px));min-height:560px;max-height:820px}
  .hs-slide picture{position:absolute;left:0;right:0;top:0;height:54%;overflow:hidden;display:block}
  .hs-slide picture .hs-img{object-position:var(--posm)}
  .hs-slide::after{inset:0 0 auto 0;height:54%;background:linear-gradient(0deg,#111213 0%,rgba(17,18,19,0) 28%)}
  .hs-cap{top:54%;align-items:flex-start;padding:4px 0 84px}
  .hs-k{margin-bottom:8px;font-size:.7rem}
  .hs-t{font-size:clamp(1.85rem,8.4vw,2.4rem);line-height:1.05}
  .hs-d{margin:10px 0 16px;font-size:.92rem;line-height:1.5;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
  .hs-cta{flex-wrap:nowrap}
  .hs-ui{padding-bottom:14px}
  /* sections plus compactes */
  .sec2{padding-block:40px}
  .sh{margin-bottom:18px;align-items:center}.sh h2{font-size:1.6rem}
  /* réassurance : bande qui défile au doigt */
  .usp-in{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;gap:24px;padding-block:16px}
  .usp-in::-webkit-scrollbar{display:none}
  .usp-i{flex:0 0 auto;scroll-snap-align:start;align-items:center}
  .usp-i span{white-space:nowrap}
  /* univers : carrousel horizontal */
  .cats{display:grid;grid-auto-flow:column;grid-template-columns:none;grid-auto-columns:46%;gap:10px;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;margin-inline:-16px;padding-inline:16px;scroll-padding-inline:16px}
  .cats::-webkit-scrollbar{display:none}.cat{scroll-snap-align:start}
  .rail{grid-auto-columns:62%}
  .pc .add{width:100%;justify-content:center}
  /* étapes : carrousel */
  .steps{display:grid;grid-auto-flow:column;grid-template-columns:none;grid-auto-columns:78%;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;margin-inline:-16px;padding-inline:16px;scroll-padding-inline:16px}
  .steps::-webkit-scrollbar{display:none}.steps li{scroll-snap-align:start}
  .promo-in{padding-block:36px;gap:22px}
  .promo-txt h2{font-size:1.8rem}
  .big{min-height:420px}.big-in{padding-block:40px}
  .big h2{font-size:1.9rem}
  .sh .btn.ghost{width:100%}
  footer{padding-bottom:20px}
}


.share-b{margin-top:10px;gap:10px}.share-b .ic{width:18px;height:18px}
/* ===== Page produit : Commander maintenant ===== */
.pd-bar{position:fixed;left:0;right:0;bottom:0;z-index:55;display:flex;align-items:center;gap:16px;
  padding:10px max(16px,calc((100vw - 1200px)/2)) calc(10px + env(safe-area-inset-bottom,0px));background:var(--bg);border-top:1px solid var(--line);
  box-shadow:0 -10px 30px rgba(0,0,0,.07);transform:translateY(110%);transition:transform .35s cubic-bezier(.2,.7,.2,1)}
.pd-bar.on{transform:none}
.pd-bar-i{flex:1;min-width:0}
.pd-bar-i b{display:block;font-weight:500;font-size:.92rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pd-bar-i .price{font-size:.92rem;margin:0}
.pd-bar .btn{min-height:50px;padding-inline:30px;white-space:nowrap}
body.has-pdbar #waf{transform:translateY(-80px)}
.pd-rel .pc .add{display:none}
/* cartes produit uniformes : même fond beige, même hauteur, bouton aligné en bas */
.pc{display:flex;flex-direction:column}
.pc .ph{background:#ECE6D9}
.pc .ph img{object-fit:cover}
.pc h3{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;min-height:2.6em;line-height:1.3}
.pc .add{margin-top:auto}
.pc .pr,.pc .price{margin-bottom:10px}
#ad{min-height:52px}
@media(max-width:760px){
  .pd-bar{bottom:calc(58px + env(safe-area-inset-bottom,0px));padding:10px 16px;gap:12px;transform:none}
  .pd-bar-i{flex:0 1 auto;max-width:44%}
  .pd-bar .btn{flex:1 1 auto;padding-inline:14px}
  #ad{display:none}
  .buy{margin-bottom:10px}
  body.has-pdbar{padding-bottom:calc(58px + 72px + env(safe-area-inset-bottom,0px))}
}
@media (prefers-reduced-motion:reduce){.pd-bar{transition:none}}
/* aligne le contenu des sections pleine largeur sur la grille de la page */
.hs-in,.usp-in,.promo-in,.big-in{max-width:none;padding-inline:max(20px,calc((100vw - 1200px)/2))}
@media (prefers-reduced-motion:reduce){.hs-slide .hs-k,.hs-slide .hs-t,.hs-slide .hs-d,.hs-slide .hs-cta{opacity:1;transform:none;animation:none!important}.hs-slide.on .hs-img{animation:none}}

/* bandeau engagements qui défile en boucle (livraison, fabrication, sur mesure, paiement) */
.usp-in{display:block!important;max-width:none!important;padding:0!important;overflow:hidden;-webkit-mask-image:linear-gradient(90deg,transparent,#000 6%,#000 94%,transparent);mask-image:linear-gradient(90deg,transparent,#000 6%,#000 94%,transparent)}
.usp-track{display:flex;width:max-content;animation:uspLoop 32s linear infinite}
.usp-set{display:flex;flex:none}
.usp-i{flex:none;display:flex;align-items:center!important;gap:12px;padding:18px 28px;position:relative}
.usp-i::after{content:"";position:absolute;right:0;top:50%;width:5px;height:5px;background:var(--accent);translate:50% -50%;rotate:45deg}
.usp-i span{white-space:nowrap}.usp-i b{white-space:nowrap}
@media(hover:hover){.usp:hover .usp-track{animation-play-state:paused}}
@keyframes uspLoop{to{transform:translateX(-50%)}}
@media(max-width:760px){.usp-track{animation-duration:28s}.usp-i{padding:14px 22px}}
@media(prefers-reduced-motion:reduce){.usp-track{animation:none}.usp-in{overflow-x:auto;-webkit-mask-image:none;mask-image:none}.usp-set[aria-hidden]{display:none}}

/* collections : 4 univers rangés en grille, produit détouré sur une arche beige (comme la bannière) */
.uvs{display:grid;grid-template-columns:repeat(4,1fr);gap:18px}
.uv{position:relative;display:flex;flex-direction:column;text-decoration:none;color:var(--fg)}
.uv-im{position:relative;display:block;aspect-ratio:1/1;background:#EBE7D8;overflow:hidden}
.uv-im img{display:block;width:100%;height:100%;object-fit:cover;transition:transform .8s cubic-bezier(.2,.7,.2,1)}
.uv:hover .uv-im img{transform:scale(1.04)}
.uv-cap{display:grid;gap:3px;padding:14px 46px 0 0;min-height:58px}
.uv-cap b{font-size:1.08rem;font-weight:500;letter-spacing:-.01em;line-height:1.2}
.uv-cap small{font-size:.7rem;letter-spacing:.16em;text-transform:uppercase;color:#85582F;font-weight:500}
.uv-go{position:absolute;right:0;bottom:2px;width:34px;height:34px;display:grid;place-items:center;border:1px solid var(--line);border-radius:50%;transition:background .3s,color .3s}
.uv:hover .uv-go{background:var(--fg);color:var(--bg)}
.uv-go .ic{width:15px;height:15px}
@media(max-width:900px){.uvs{grid-template-columns:1fr 1fr;gap:20px 10px}.uv-cap{padding:10px 38px 0 0;min-height:52px}.uv-cap b{font-size:.98rem}.uv-cap small{font-size:.62rem;letter-spacing:.14em}.uv-go{width:30px;height:30px}}

/* ---------- finitions pro ---------- */
.pd .pd-dim{display:flex;gap:12px;align-items:flex-start;margin:18px 0 0;padding:14px 16px;background:var(--surface);border-left:3px solid var(--accent);color:var(--fg);text-decoration:none;font-size:.86rem;line-height:1.45}
.pd .pd-dim .ic{width:22px;height:22px;flex:none;color:var(--accent-ink);margin-top:1px}
.pd .pd-dim b{font-weight:500;display:block}
.pd .pd-dim:hover{background:#E6DCCB}
.pd .pd-dim+.pd-trust{margin-top:10px}
.pd>*{min-width:0}
.sz{margin:18px 0 6px}.sz-l{font-size:.7rem;letter-spacing:.16em;text-transform:uppercase;color:var(--accent-ink);font-weight:500;margin:0 0 10px}
.sz-o{display:grid;grid-template-columns:repeat(var(--n,3),1fr);border:1px solid var(--line)}
.sz-o button{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;padding:12px 6px;background:transparent;border:0;border-left:1px solid var(--line);color:var(--fg);font:inherit;cursor:pointer;text-align:center;transition:background .2s,color .2s}
.sz-o button:first-child{border-left:0}
.sz-o button b{font-weight:500;font-size:.95rem;line-height:1.2}.sz-o button span{font-size:.78rem;opacity:.7;line-height:1.2}
.sz-o button[aria-pressed=true]{background:var(--fg);color:var(--bg)}.sz-o button[aria-pressed=true] span{opacity:.85}
.price .from{font-size:.62em;font-weight:400;letter-spacing:.02em;opacity:.75}
@media(max-width:760px){.pd{grid-template-columns:minmax(0,1fr)}}
.nv-x{display:none}
@media(max-width:860px){nav.open .nv-x{display:block;padding:11px 0 11px 18px!important;font-size:.92rem;color:var(--muted);border-bottom:1px solid var(--line)}}
.pd .pd-trust{list-style:none;margin:18px 0 0;padding:0;border:1px solid var(--line);background:var(--card);border-radius:2px}
.pd-trust li{display:flex;gap:14px;align-items:flex-start;padding:14px 16px}
.pd-trust li+li{border-top:1px solid var(--line)}
.pd-trust .ic{width:24px;height:24px;flex:none;color:var(--accent-ink);stroke-width:1.4;margin-top:1px}
.pd-trust b{display:block;font-weight:500;font-size:.9rem}
.pd-trust span{display:block;font-size:.8rem;color:var(--muted);margin-top:2px}
.tot2{display:flex;justify-content:space-between;font-size:.84rem;color:var(--muted);margin-top:6px}
.tot2 span:last-child{color:var(--fg);font-weight:500}
.wa-float{display:inline-flex;align-items:center;gap:10px;border-radius:999px!important;padding:12px 18px 12px 14px!important;box-shadow:0 10px 30px rgba(17,18,19,.18)}
.wa-float .ic{width:22px;height:22px}
.waf-t{font-size:.85rem}
@media(max-width:760px){
  .pd .gal{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;margin-inline:-16px;padding-inline:16px}
  .pd .gal::-webkit-scrollbar{display:none}
  .pd .gal button{flex:none;width:64px;height:64px}
}
.col-intro{color:var(--muted);max-width:62ch;margin:0 0 26px;font-size:.95rem}
.seo-pre{padding:40px 0 80px;color:var(--muted)}.seo-pre h1{color:var(--fg);margin-bottom:12px}.seo-pre ul{padding-left:18px}

/* avis clients */
.avis-sub{color:var(--muted);margin:8px 0 0;font-size:.92rem}
.avis{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}
.av{margin:0;position:relative;display:flex;flex-direction:column;background:var(--card);border:1px solid var(--line);border-radius:2px;padding:28px 24px 22px}
.av-q{font-size:3.4rem;line-height:.6;color:var(--accent);font-family:Georgia,serif;height:22px;display:block}
.av blockquote{margin:10px 0 18px;font-size:.98rem;line-height:1.6;color:var(--fg)}
.av figcaption{margin-top:auto;padding-top:14px;border-top:1px solid var(--line);display:grid;gap:2px}
.av figcaption b{font-weight:500;font-size:.88rem}
.av figcaption span{font-size:.72rem;letter-spacing:.14em;text-transform:uppercase;color:var(--accent-ink)}
.avis-band{display:grid;grid-template-columns:repeat(3,1fr);margin-top:22px;border:1px solid var(--line);background:var(--surface)}
.avis-band>div{padding:18px 20px;display:grid;gap:2px}
.avis-band>div+div{border-left:1px solid var(--line)}
.avis-band b{font-size:1.5rem;font-weight:500;letter-spacing:-.02em}
.avis-band span{font-size:.8rem;color:var(--muted)}
@media(max-width:900px){
  .avis{grid-auto-flow:column;grid-template-columns:none;grid-auto-columns:84%;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;margin-inline:-16px;padding-inline:16px;scroll-padding-inline:16px;gap:12px}
  .avis::-webkit-scrollbar{display:none}.av{scroll-snap-align:start;padding:24px 20px 18px}
  .avis-band{grid-template-columns:1fr 1fr 1fr}.avis-band>div{padding:14px 12px}.avis-band b{font-size:1.15rem}.avis-band span{font-size:.7rem}
}

/* livraisons réelles : mosaïque qui respecte le cadrage de chaque photo + agrandissement */
.livr-w{position:relative}
.livr{display:flex;gap:12px;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;scroll-behavior:smooth;margin-inline:calc(-1*max(20px,(100vw - 1200px)/2));padding-inline:max(20px,calc((100vw - 1200px)/2));scroll-padding-inline:max(20px,calc((100vw - 1200px)/2))}
.livr::-webkit-scrollbar{display:none}
.lv{flex:none;height:340px;scroll-snap-align:start}
.livr .lv-b{height:100%;width:auto}
.livr .lv img{height:100%;width:auto;max-width:none}
.lv-nav{justify-content:flex-end;margin-top:14px}
.lv{margin:0;position:relative;overflow:hidden;border-radius:2px;background:var(--surface)}
.lv-b{display:block;width:100%;padding:0;border:0;background:none;cursor:zoom-in;position:relative}
.lv img{width:100%;height:auto;display:block;transition:transform .8s cubic-bezier(.2,.7,.2,1)}
@media(hover:hover){.lv:hover img{transform:scale(1.03)}.lv:hover .lv-z{opacity:1}}
.lv-z{position:absolute;top:10px;right:10px;width:34px;height:34px;display:grid;place-items:center;background:rgba(17,18,19,.55);border-radius:50%;opacity:0;transition:opacity .3s}
.lv-z svg{width:16px;height:16px;fill:none;stroke:#F3F0E6;stroke-width:1.8}
.lv figcaption{position:absolute;left:0;right:0;bottom:0;padding:34px 14px 12px;font-size:.78rem;line-height:1.35;color:#F3F0E6;background:linear-gradient(0deg,rgba(12,11,10,.7),rgba(12,11,10,0));pointer-events:none}
@media(max-width:900px){.livr{gap:8px;margin-inline:-16px;padding-inline:16px;scroll-padding-inline:16px}.lv{height:250px}.lv-nav{display:none}.lv figcaption{font-size:.68rem;padding:26px 9px 8px}.lv-z{opacity:1;width:28px;height:28px;top:7px;right:7px}.lv-z svg{width:13px;height:13px}}
/* visionneuse plein écran */
.lb{position:fixed;inset:0;z-index:2000;background:rgba(10,10,10,.97);display:none;flex-direction:column;align-items:center;justify-content:center;padding:56px 16px 24px;touch-action:pan-y}
.lb.on{display:flex}
.lb img{max-width:min(1400px,100%);max-height:calc(100vh - 140px);object-fit:contain;border-radius:2px;box-shadow:0 20px 60px rgba(0,0,0,.4)}
.lb-c{color:#F3F0E6;font-size:.9rem;margin:14px 0 0;text-align:center;display:flex;flex-direction:column;gap:4px;align-items:center;max-width:560px}
.lb-c b{font-weight:500}
.lb-c span{color:rgba(243,240,230,.6);font-size:.72rem;letter-spacing:.14em;white-space:nowrap}
.lb button{position:absolute;background:rgba(243,240,230,.1);border:1px solid rgba(243,240,230,.25);color:#F3F0E6;width:48px;height:48px;border-radius:50%;display:grid;place-items:center;cursor:pointer}
.lb button svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:1.8}
.lb .lb-x{top:12px;right:12px}.lb .lb-p{left:16px;top:50%;translate:0 -50%}.lb .lb-n{right:16px;top:50%;translate:0 -50%}
@media(max-width:760px){.lb .lb-p,.lb .lb-n{top:auto;bottom:18px;translate:none}.lb .lb-p{left:calc(50% - 60px)}.lb .lb-n{right:calc(50% - 60px)}.lb img{max-height:calc(100vh - 170px)}.lb{padding-bottom:84px}}
'''


def _src(name):
    s = json.load(open('/home/claude/nervina-maroccc/store.json'))
    u = s['shopify']['images/' + name + '.webp']
    return ORIG + urllib.parse.unquote(u.split('?')[0].rsplit('/', 1)[1])


CUTS = '/tmp/claude-0/-home-claude/ff2ae7a3-8d31-5e47-be59-c1e595b976e6/scratchpad/cards_cache'
COLS = [('tables', 'table-a-manger-ronde-travertin-4-chaises'), ('tv', 'meuble-tv-suspendu-design'),
        ('entree', 'console-arche-miroirs-organiques'), ('chambres', 'table-de-chevet-cloud-noyer')]


def make_assets(repo):
    os.makedirs(repo + '/vendor', exist_ok=True)
    for f in ['gsap.min.js', 'ScrollTrigger.min.js']:
        shutil.copy(f'{VEND}/GSAP/dist/{f}', f'{repo}/vendor/{f}')
    shutil.copy(f'{VEND}/out/lenis.min.js', f'{repo}/vendor/lenis.min.js')
    os.makedirs(repo + '/images/home', exist_ok=True)
    for name, src, crop, w in ASSETS:
        im = Image.open(_src(src)).convert('RGB')
        if crop: im = im.crop(crop)
        if im.width > w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        im.save(f'{repo}/images/home/{name}.webp', 'WEBP', quality=80, method=6)
    # collections : images col2-*.webp déjà dans le dépôt (produit entier sur fond #EBE7D8), ne pas régénérer


SCRIPTS = '<script src="vendor/gsap.min.js"></script>\n<script src="vendor/ScrollTrigger.min.js"></script>\n<script src="vendor/lenis.min.js"></script>\n'


TB = r'''<div class="tb" role="navigation" aria-label="Navigation rapide">
  <a href="#accueil" data-r="accueil"><svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 11l8-7 8 7v9H4z"/><path d="M10 20v-5h4v5"/></svg>Accueil</a>
  <a href="#catalogue" data-r="catalogue"><svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="4" width="7" height="7"/><rect x="13" y="4" width="7" height="7"/><rect x="4" y="13" width="7" height="7"/><rect x="13" y="13" width="7" height="7"/></svg>Catalogue</a>
  <a class="tb-wa" id="tbwa" href="#" target="_blank" rel="noopener"><svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 20l1.3-4A8 8 0 1 1 8 18.7z"/><path d="M9 9.5c.3 2 2.2 4.2 5 5"/></svg>WhatsApp</a>
  <button type="button" id="tbcart" aria-label="Ouvrir le panier"><svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 8h14l-1 12H6z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/></svg>Panier<span class="tb-cnt" data-n="0">0</span></button>
</div>
'''


def patch(m, c, s):
    for a, b in [('scrollTo(0,0)', 'toY(0)'), ('scrollTo(0,k)', 'toY(k)'), ('scrollTo(0,y)', 'toY(y)')]:
        assert a in m, a; m = m.replace(a, b)
    i = m.index('accueil(){'); j = m.index('catalogue(){', i)
    acc = ACCUEIL.replace('__HOME__', json.dumps(HOME, ensure_ascii=False)).replace('__ICONS__', json.dumps(ICONS))
    m = m[:i] + acc + m[j:]
    m2 = re.sub(r'function card\(p\)\{.*?</article>`\}', lambda _: CARD, m, count=1, flags=re.S)
    assert m2 != m; m = m2
    k = m.index('function perks(')
    m = m[:k] + HELPERS.lstrip('\n').replace('__LIVR__', json.dumps(HOME['livr'], ensure_ascii=False)) + m[k:]
    a = "$('#ann').textContent=st.banner||'';$('#ann').hidden=!st.banner;"
    assert a in m; m = m.replace(a, 'annSet();')
    m = m.replace("function bind(h){\n", "function bind(h){\n  if(h==='accueil')mgInit();\n", 1)
    m = m.replace("function route(){\n", "function route(){\n  mgKill();\n", 1)
    m = m.replace('<div id="layer"></div>', '<div id="layer" data-lenis-prevent></div>', 1)


    # partage + pages produit : démarrage direct sur une fiche, bouton « Partager »
    a = "let h=(location.hash||'#accueil').slice(1),html;"
    assert a in m; m = m.replace(a, "let h=(location.hash||('#'+(window.NV_START||'accueil'))).slice(1),html;")
    a = 'target="_blank" rel="noopener">Poser une question sur WhatsApp</a>'
    assert a in m
    m = m.replace(a, a + '\n  <button class="btn ghost wide share-b" id="share" type="button" data-id="${esc(p.id)}" data-t="${esc(p.title)}" data-pr="${esc(MAD(p.price))}"><svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 15V3M7 8l5-5 5 5"/><path d="M5 12v8h14v-8"/></svg>Partager cette pièce</button>')
    a = "$('#ad').onclick=()=>{add(id,n);openCart()};"
    assert a in m
    m = m.replace(a, "const sb=$('#share');if(sb)sb.onclick=async()=>{const u='https://nervina.ma/p/'+sb.dataset.id+'/',t=sb.dataset.t+' · '+sb.dataset.pr+' · Nervina Maroc';try{if(navigator.share){await navigator.share({title:sb.dataset.t,text:t,url:u});return}}catch(e){if(e&&e.name==='AbortError')return}window.open('https://wa.me/?text='+encodeURIComponent(t+'\\n'+u),'_blank','noopener')};" + a, 1)
    # page produit : « Commander maintenant » (bouton + barre collante), sans « Ajouter au panier »
    a = '<button class="btn" id="ad" style="flex:1;min-width:180px">Ajouter au panier</button>'
    assert a in m; m = m.replace(a, '<button class="btn" id="ad" style="flex:1;min-width:180px">Commander maintenant</button>')
    a = '<section class="sec"><div class="sechead"><h2>Dans la même collection</h2></div>'
    assert a in m
    m = m.replace(a, '<div class="pd-bar" id="pdbar"><div class="pd-bar-i"><b>${esc(p.title)}</b>${priceP(p)}</div><button class="btn" id="ad2" type="button">Commander maintenant</button></div>\n  ' + a.replace('<section class="sec">', '<section class="sec pd-rel">'))
    a = "$('#ad').onclick=()=>{add(id,n);openCart()};"
    assert a in m
    m = m.replace(a, "let si=SZI(prod(id));const szb=app.querySelectorAll('[data-sz]');szb.forEach(b=>b.onclick=()=>{si=+b.dataset.sz;szb.forEach(x=>x.setAttribute('aria-pressed',x===b));const pr=prod(id).sizes[si].price;app.querySelectorAll('.pd .price,.pd-bar .price').forEach(e=>e.textContent=MAD(pr));const a=$('#acpt');if(a)a.textContent=MAD(Math.round(pr*.3))});const buy=()=>{const k=si==null?id:id+'~'+si;cart[k]=Math.min(20,(cart[k]||0)+n);saveCart();updCnt();openCart()};$('#ad').onclick=buy;$('#ad2').onclick=buy;document.body.classList.add('has-pdbar');"
      "if('IntersectionObserver' in window){PDIO=new IntersectionObserver(es=>{const bar=$('#pdbar');if(bar)bar.classList.toggle('on',!es[0].isIntersecting)});PDIO.observe($('#ad'))}else{$('#pdbar').classList.add('on')}")
    a = "function mgKill(){"
    assert a in m
    m = m.replace(a, "let PDIO=null;\nfunction mgKill(){document.body.classList.remove('has-pdbar');if(PDIO){PDIO.disconnect();PDIO=null}", 1)
    a = '<a class="btn wa-float" id="waf" href="#" target="_blank" rel="noopener">WhatsApp</a>'
    assert a in m; m = m.replace(a, a + '\n' + TB, 1)
    a = "function updCnt(){$('#cnt').textContent=Object.entries(cart).filter(([id])=>prod(id)).reduce((a,[,b])=>a+b,0)}"
    assert a in m
    m = m.replace(a, "function updCnt(){const n=Object.entries(cart).filter(([id])=>CP(id)).reduce((a,[,b])=>a+b,0);$('#cnt').textContent=n;const t=document.querySelector('.tb-cnt');if(t){t.textContent=n;t.dataset.n=n}}")
    a = "function setNav(h){document.querySelectorAll('nav a')"
    assert a in m; m = m.replace(a, "function setNav(h){document.querySelectorAll('nav a,.tb a[data-r]')")
    a = "$('#waf').href=WAU("
    assert a in m; m = m.replace(a, "$('#tbwa').href=$('#waf').href=WAU(")
    a = "chrome();updCnt();route();"
    assert a in m; m = m.replace(a, "chrome();updCnt();route();$('#tbcart').onclick=()=>openCart();")
    # ---------- finitions pro ----------
    # menu mobile : accès direct aux collections
    a = '<a href="#catalogue" data-r="catalogue">Catalogue</a>'
    assert a in m
    m = m.replace(a, a + ''.join(f'<a class="nv-x" href="#c-{k}">{n}</a>' for k, n in [('tables', 'Tables'), ('tv', 'Meubles TV'), ('entree', "Meubles d'entrée"), ('chambres', 'Chambres')]), 1)
    a = "$('#bg').onclick=()=>{const o=$('#nav').classList.toggle('open');$('#bg').setAttribute('aria-expanded',o)};"
    assert a in m
    m = m.replace(a, a + "$('#nav').addEventListener('click',e=>{if(e.target.closest('a')){$('#nav').classList.remove('open');$('#bg').setAttribute('aria-expanded',false)}});", 1)
    # fiche produit : garanties claires (livraison, paiement 30/70, sur mesure) à la place de la note grise
    a = '<p class="note" style="margin-top:14px">${esc(S.settings.productNote)}</p>'
    assert a in m
    sv = lambda k: '<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">' + ICONS[k] + '</svg>'
    m = m.replace(a, '<a class="pd-dim" href="${WAU(\'Bonjour, je souhaite le produit « \'+p.title+\' » dans d’autres dimensions.\')}" target="_blank" rel="noopener">' + sv('ruler') + '<span><b>Besoin d’autres dimensions ?</b> Contactez-nous sur WhatsApp : nous fabriquons ce meuble à vos mesures.</span></a><ul class="pd-trust">'
        '<li>' + sv('truck') + '<div><b>Livraison partout au Maroc</b><span>3 à 7 jours ouvrables · 7 à 21 jours pour le sur mesure</span></div></li>'
        '<li>' + sv('wallet') + '<div><b>Paiement en deux fois</b><span>Acompte de <span id="acpt">${MAD(Math.round((SZI(p)==null?p.price:p.sizes[SZI(p)].price)*.3))}</span> à la commande, le reste à la livraison</span></div></li>'
        '<li>' + sv('ruler') + '<div><b>Fait main, sur mesure</b><span>Dimensions et teinte adaptées à votre intérieur</span></div></li></ul>', 1)
    # panier : acompte 30 % et solde 70 % affichés
    a = '<div class="tot"><span>Total</span><span>${MAD(total())}</span></div>'
    assert a in m
    m = m.replace(a, a + '<div class="tot2"><span>Acompte à la commande (30 %)</span><span>${MAD(Math.round(total()*.3))}</span></div><div class="tot2"><span>À régler à la livraison (70 %)</span><span>${MAD(total()-Math.round(total()*.3))}</span></div>', 1)
    # bouton WhatsApp flottant (ordinateur) : rond, discret
    a = '<a class="btn wa-float" id="waf" href="#" target="_blank" rel="noopener">WhatsApp</a>'
    assert a in m
    m = m.replace(a, '<a class="btn wa-float" id="waf" href="#" target="_blank" rel="noopener" aria-label="Écrire sur WhatsApp"><svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 20l1.3-4A8 8 0 1 1 8 18.7z"/><path d="M9 9.5c.3 2 2.2 4.2 5 5"/></svg><span class="waf-t">Une question ?</span></a>', 1)
    # référencement : texte d'introduction des collections + titre d'onglet par page
    _ss = importlib.util.spec_from_file_location('seo', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'seo.py')); _seo = importlib.util.module_from_spec(_ss); _ss.loader.exec_module(_seo)
    intro = json.dumps({k: v[2] for k, v in _seo.COLS.items()}, ensure_ascii=False)
    a = "<h1 style=\"margin-bottom:28px\">${filt==='all'?'Tous les produits':esc(colName(filt))}</h1>"
    assert a in m
    m = m.replace(a, "<h1 style=\"margin-bottom:${filt!=='all'&&COLI[filt]?'10px':'28px'}\">${filt==='all'?'Tous les produits':esc(colName(filt))}</h1>${filt!=='all'&&COLI[filt]?`<p class=\"col-intro\">${esc(COLI[filt])}</p>`:''}", 1)
    a = "let PDIO=null;\n"
    assert a in m
    m = m.replace(a, a + "const COLI=" + intro + ";\n", 1)
    a = "app.innerHTML=html;toY(0);bind(h);setNav(h);"
    assert a in m
    m = m.replace(a, a + "try{if(!window.NV_H0){window.NV_H0=h;window.NV_T0=document.title}const t1=(app.querySelector('h1')||{}).textContent;document.title=h===window.NV_H0?window.NV_T0:h==='accueil'?'Nervina Maroc | Meubles sur mesure : meubles TV, tables basses, chevets':(t1?t1.trim()+' | Nervina Maroc':document.title)}catch(e){}", 1)
    m = m.replace('<script type="application/json" id="seed">', SCRIPTS + '<script type="application/json" id="seed">', 1)
    for t in ["mgInit();", "mgKill();", "annSet();", "vendor/gsap.min.js", "else scrollTo(0,y)"]:
        assert t in m, t
    return m, c + CSS, s
