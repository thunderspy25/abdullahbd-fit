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
});