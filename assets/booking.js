// Booking pages (weddings, events, portraits, car pick-up): package cards, toggles,
// extra hours, travel and a live total. Field names stay the ones site.js and
// whatsapp-launch.js read (package_pick + data-offer-key, coverage_needs,
// data-addon-key, client_type, budget_range), so enquiry, payment and WhatsApp
// work unchanged. Everything is driven by data attributes set by the generator.
(()=>{
const form=document.querySelector('[data-booking-form]');if(!form)return;
const q=s=>form.querySelector(s),qa=s=>[...form.querySelectorAll(s)];
const rand=c=>(c<0?'−':'')+'R'+Math.round(Math.abs(c)/100).toString().replace(/\B(?=(\d{3})+(?!\d))/g,',');
const addonPrefix=form.dataset.addonPrefix||form.dataset.service,depositPct=Number(form.dataset.depositPct||50);
const pkgs=qa('input[name="package_pick"]'),pkg=()=>q('input[name="package_pick"]:checked');
const types=qa('input[name="event_type"]');
const toggles=qa('.w-toggle[data-toggle]');
const hourBox=q('[data-toggle="hours"]'),hourBoxes=qa('[data-extra-hour]');
const HOUR=Number(hourBox?.dataset.hourCents||0),MAX_HOURS=Number(hourBox?.dataset.max||0);
const travelBox=q('[data-travel]'),town=q('select[name="city"]');
const name=p=>p.value.split(' · ')[0];
const freeTravel=pkgs.filter(p=>p.dataset.freeTravel);
let hours=0;

// ?journey=birthday (or ?type=) picks the matching celebration tile.
const preset=new URLSearchParams(location.search);const want=preset.get('journey')||preset.get('type');
if(want){const t=types.find(x=>x.value===want);if(t){t.checked=true;setTimeout(()=>document.getElementById('book')?.scrollIntoView({block:'start'}),60)}}

function syncToggles(key,includes){
 toggles.forEach(t=>{
  const only=t.dataset.only,input=t.querySelector('input');
  const show=!only||only.split(' ').includes(key);
  t.hidden=!show;if(input&&!show)input.checked=false;
  const inc=includes.includes(t.dataset.toggle);
  t.classList.toggle('is-included',inc);
  if(input&&input.dataset.addonKey!==undefined){input.disabled=inc||!show;if(inc)input.checked=false}
  const lab=t.querySelector('[data-price-label]');
  if(lab){if(!lab.dataset.base)lab.dataset.base=lab.textContent;lab.textContent=inc?'Included':lab.dataset.base}
  if(t.dataset.swaps)q(`[data-toggle="${t.dataset.swaps}"]`)?.classList.toggle('is-swapped',show&&!!input?.checked);
 });
 // A toggle that asks a question (e.g. lobola arrival time) makes its answer required and carries it in the value.
 qa('[data-reveal-for]').forEach(field=>{
  const t=q(`[data-toggle="${field.dataset.revealFor}"]`),input=t?.querySelector('input');if(!input)return;
  const on=input.checked&&!t.hidden;field.required=on;if(!on)field.value='';
  input.dataset.baseValue??=input.value;
  input.value=input.dataset.baseValue+(field.value?` · ${field.dataset.suffix||''} ${field.value}`.replace('  ',' '):'');
 });
}
function syncHours(){
 if(!hourBox)return;
 hourBoxes.forEach((b,i)=>b.checked=i<hours);
 q('[data-hours]').textContent=hours;q('[data-hours-badge]').textContent='+'+hours;
 hourBox.classList.toggle('is-on',hours>0);
}
function travel(p){
 const note=q('[data-travel-note]');if(!travelBox||!note)return 0;
 const opt=town?.selectedOptions?.[0],fee=Number(opt?.dataset.feeCents??NaN);
 travelBox.checked=false;travelBox.dataset.addonKey='';travelBox.dataset.addonPriceCents='0';travelBox.value='';
 if(!opt||!opt.dataset.feeCents){note.textContent='Choose the town to see travel.';return 0}
 const where=opt.textContent;
 if(fee<0){note.textContent='We’ll confirm travel on WhatsApp before you pay anything extra.';return 0}
 if(fee===0){note.textContent=`Travel to ${where} is free.`;return 0}
 if(p.dataset.freeTravel){note.innerHTML=`Travel to ${where} is <b>free</b> with this package (normally ${rand(fee)}).`;return 0}
 travelBox.checked=true;travelBox.dataset.addonKey=`${addonPrefix}-travel-${fee/100}`;travelBox.dataset.addonPriceCents=String(fee);travelBox.value=`Travel to ${where} · ${rand(fee)}`;
 const free=freeTravel.map(x=>`the ${name(x).replace(/^The /,'')}`);
 note.innerHTML=`Travel to ${where}: <b>${rand(fee)}</b>.`+(free.length?` Free on ${free.join(' and ')}.`:'');
 return fee;
}
function nudge(p,build){
 const el=q('[data-nudge]');if(!el)return;el.hidden=true;if(!p.dataset.own)return;
 const target=pkgs.filter(x=>!x.dataset.own&&build>=Number(x.dataset.priceCents)-50000).pop();if(!target)return;
 el.innerHTML=`You’ve built most of <b>${name(target)}</b>. Get all of it for ${rand(Number(target.dataset.priceCents))}. <button type="button" data-switch="${target.id}">Switch</button>`;
 el.hidden=false;
}
function calc(){
 const p=pkg();
 if(!p){ // Nothing is chosen for the client: until they pick a package, show what to do next.
  syncToggles('',[]);syncHours();travel({dataset:{}});
  const type=types.find(t=>t.checked);form.querySelector('[name="client_type"]').value=type?type.value:'';
  q('[data-lines]').innerHTML='';q('[data-total]').textContent='Pick a package';q('[data-deposit-line]').hidden=true;
  const bt=q('[data-bar-total]');if(bt){bt.textContent='Pick a package';q('[data-bar-dep]').textContent=''}
  return}
 q('[data-deposit-line]').hidden=false;
 const key=p.dataset.pkg,includes=(p.dataset.includes||'').split(' ').filter(Boolean);
 syncToggles(key,includes);syncHours();
 const type=types.find(t=>t.checked);
 form.querySelector('[name="client_type"]').value=type?type.value:key;
 form.querySelector('[name="budget_range"]').value=(type?`${type.dataset.label} · `:'')+p.value;
 document.dispatchEvent(new CustomEvent('booking:type',{detail:type?.value||key}));
 const lines=[[name(p),Number(p.dataset.priceCents)]];
 if(hours)lines.push([`Extra hours × ${hours}`,hours*HOUR]);
 qa('.w-toggle input[data-addon-key]').forEach(i=>{if(i.checked&&!i.disabled&&!i.closest('[hidden]'))lines.push([i.closest('.w-toggle').querySelector('b').textContent,Number(i.dataset.addonPriceCents)])});
 const build=lines.reduce((n,l)=>n+l[1],0);
 const t=travel(p);if(t)lines.push(['Travel',t]);
 if(q('[data-toggle="usb"] input')?.checked)lines.push(['Keepsake USB',0]);
 const total=build+t,deposit=rand(Math.round(total*depositPct/100/100)*100);
 q('[data-lines]').innerHTML=lines.map(([k,v],i)=>`<div><dt>${k}</dt><dd>${v===0?'Free':(i&&v>0?'+':'')+rand(v)}</dd></div>`).join('');
 q('[data-total]').textContent=rand(total);q('[data-deposit]').textContent=deposit;
 const bt=q('[data-bar-total]');if(bt){bt.textContent=rand(total);q('[data-bar-dep]').textContent=`${deposit} secures your date`}
 nudge(p,build);
}
// Phones: keep the total in a bar at the bottom while choosing; hide it once the full total is on screen.
(()=>{const bar=q('[data-bar]'),box=q('.w-total');if(!bar||!box||!('IntersectionObserver' in window))return;
 let inForm=false,atTotal=false;const show=()=>bar.hidden=!(inForm&&!atTotal);
 new IntersectionObserver(([e])=>{inForm=e.isIntersecting;show()}).observe(form);
 new IntersectionObserver(([e])=>{atTotal=e.isIntersecting||e.boundingClientRect.top<0;show()}).observe(box);
 q('[data-bar-go]').addEventListener('click',()=>box.scrollIntoView({behavior:'smooth',block:'center'}));})();
form.addEventListener('change',calc);
form.addEventListener('click',e=>{
 const st=e.target.closest('[data-step]');
 if(st){hours=Math.max(0,Math.min(MAX_HOURS,hours+Number(st.dataset.step)));calc();return}
 const sw=e.target.closest('[data-switch]');
 if(sw){const t=document.getElementById(sw.dataset.switch);if(t){t.checked=true;hours=0;qa('.w-toggle input[data-addon-key]').forEach(i=>i.checked=false);calc();t.closest('.package-pick')?.scrollIntoView({behavior:'smooth',block:'center'})}}
});
calc();
})();
