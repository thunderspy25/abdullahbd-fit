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
for (const key of document.querySelectorAll('[data-filter]')){
  key.addEventListener('click',()=>{
    for(const b of document.querySelectorAll('[data-filter]'))b.setAttribute('aria-pressed',String(b===key));
    for(const item of document.querySelectorAll('[data-kind]'))item.hidden=item.dataset.gone==='1'||(key.dataset.filter!=='all' && key.dataset.filter!==item.dataset.kind);
  });
}
for (const button of document.querySelectorAll('[data-region]')) {
  button.addEventListener('click',()=>{
    for(const b of document.querySelectorAll('[data-region]')){
      const selected=b===button;
      b.setAttribute('aria-pressed',String(selected));
      document.getElementById(b.dataset.region).hidden=!selected;
    }
  });
}
document.querySelector('.jump')?.addEventListener('click',()=>{
  document.querySelector('[data-region="bangladesh"]').click();
  document.getElementById('updates-title').focus({preventScroll:true});
  document.getElementById('updates').scrollIntoView({block:'start'});
});(function(){
  let today;
  try{
    const p={};for(const x of new Intl.DateTimeFormat('en-US',{timeZone:'Asia/Dhaka',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date()))p[x.type]=x.value;
    today=p.year+'-'+p.month+'-'+p.day;
  }catch{today=new Date(Date.now()+216e5).toISOString().slice(0,10)}
  for(const u of document.querySelectorAll('.unit[data-day]'))u.classList.toggle('past',u.dataset.day<today);
  let left=0;
  for(const card of document.querySelectorAll('article[data-last]')){
    const gone=card.dataset.last<today;
    const li=document.getElementById(card.dataset.wait);
    if(gone){card.dataset.gone='1';card.hidden=true}else left++;
    if(li&&li.dataset.resState!=='published')li.hidden=!gone;
  }
  const none=document.querySelector('.none-left');
  if(none)none.hidden=left>0;
  // results published (set by the daily script): move into Completed section
  const doneList=document.querySelector('.done-list');
  for(const li of document.querySelectorAll('li[data-res-state="published"]')){
    li.hidden=false;li.classList.remove('pending');li.classList.add('published');
    if(doneList){doneList.appendChild(li);doneList.hidden=false}
  }
  const sum=document.querySelector('.wait-sum');
  if(sum){
    let n=0;for(const li of document.querySelectorAll('.wait-box .apps li'))if(!li.hidden)n+=Number(li.dataset.n||1);
    const bn=String(n).replace(/\d/g,d=>'০১২৩৪৫৬৭৮৯'[d]);
    sum.querySelector('span[lang="en"]').textContent=n?n+(n===1?' exam':' exams')+' done · results pending':'No results pending';
    sum.querySelector('span[lang="bn"]').textContent=n?bn+'টি পরীক্ষা শেষ · ফল বাকি':'কোনো ফল বাকি নেই';
  }
})();
(function(){
  let t;try{const p={};for(const x of new Intl.DateTimeFormat('en-US',{timeZone:'Asia/Dhaka',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date()))p[x.type]=x.value;t=p.year+'-'+p.month+'-'+p.day}catch{t=new Date(Date.now()+216e5).toISOString().slice(0,10)}
  for(const a of document.querySelectorAll('article[data-until]'))if(a.dataset.until<t)a.hidden=true;
})();
