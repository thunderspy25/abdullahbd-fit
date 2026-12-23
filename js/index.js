const root=document.documentElement;
const toggle=document.getElementById('language');
function choose(code){
  const lang=code==='bn'?'bn':'en';
  for(const node of document.querySelectorAll('span[lang]'))node.hidden=node.lang!==lang;
  root.lang=document.body.lang=lang;
  toggle.setAttribute('aria-label',lang==='en'?'বাংলায় দেখুন':'Switch to English');
  const photo=document.getElementById('photo');
  if(photo)photo.alt=lang==='en'?'Abdullah':'আবদুল্লাহ';
  for(const a of document.querySelectorAll('a[data-file]'))a.href=a.dataset.file+(lang==='bn'?'#bn':'#en');
  const regions=document.querySelector('.regions');
  if(regions)regions.setAttribute('aria-label',lang==='en'?'Region':'অঞ্চল');
  const filters=document.querySelector('.filters');
  if(filters)filters.setAttribute('aria-label',lang==='en'?'Filter notices':'বিজ্ঞপ্তি বাছাই');
}
function start(){choose(location.hash==='#bn'?'bn':'en')}
start();
addEventListener('hashchange',start);
toggle.addEventListener('click',()=>{
  const code=document.body.lang==='en'?'bn':'en';
  choose(code);
  try{history.replaceState(null,'','#'+code)}catch{}
});// Abdullah's photo: "Click here" on hover, wink after a click, stop when the pointer leaves
(function(){
  const mask=document.querySelector('.mask');
  if(!mask)return;
  const frame=mask.closest('.frame')||mask.parentNode;
  let lastPointer='mouse';
  const winking=()=>frame.classList.contains('winking');
  const start=()=>{frame.classList.add('winking');mask.setAttribute('aria-pressed','true')};
  const stop=()=>{frame.classList.remove('winking');mask.setAttribute('aria-pressed','false')};
  mask.addEventListener('pointerdown',e=>{lastPointer=e.pointerType||'mouse'});
  mask.addEventListener('pointerenter',e=>{if(e.pointerType==='mouse')frame.classList.add('hovering')});
  mask.addEventListener('pointerleave',e=>{if(e.pointerType==='mouse'){frame.classList.remove('hovering');stop()}});
  mask.addEventListener('click',e=>{
    e.stopPropagation();
    if(lastPointer==='mouse')start();          // mouse: click starts, leaving stops
    else winking()?stop():start();             // touch/pen: tap toggles
    lastPointer='mouse';
  });
  mask.addEventListener('keydown',e=>{
    if(e.key==='Enter'||e.key===' '){e.preventDefault();winking()?stop():start()}
  });
  mask.addEventListener('focus',()=>{if(!winking())frame.classList.add('hovering')});
  mask.addEventListener('blur',()=>{frame.classList.remove('hovering');stop()});
  document.addEventListener('click',e=>{if(!mask.contains(e.target))stop()});
})();
