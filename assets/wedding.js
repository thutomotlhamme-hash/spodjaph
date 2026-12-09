// Wedding booking: package cards, toggles, extra hours, travel and a live total.
// The form keeps the field names site.js and whatsapp-launch.js already read
// (package_pick with data-offer-key, coverage_needs, data-addon-key), so the
// enquiry, payment and WhatsApp flows work unchanged.
(()=>{
const form=document.querySelector('[data-wedding-form]');if(!form)return;
const q=s=>form.querySelector(s),qa=s=>[...form.querySelectorAll(s)];
const rand=c=>(c<0?'−':'')+'R'+Math.round(Math.abs(c)/100).toString().replace(/\B(?=(\d{3})+(?!\d))/g,',');
const FREE_TRAVEL=['celebration','legacy'];
const MAX_HOURS=4,HOUR=150000;
let hours=0;
const pkgs=qa('input[name="package_pick"]');
const pkg=()=>q('input[name="package_pick"]:checked');
const toggles=qa('.w-toggle[data-toggle]');
const hourBoxes=qa('[data-extra-hour]');
const travelBox=q('[data-travel]'),town=q('select[name="city"]');

function syncToggles(key,includes){
 toggles.forEach(t=>{
  const only=t.dataset.only,input=t.querySelector('input');
  const show=!only||only.split(' ').includes(key);
  t.hidden=!show;
  if(input&&!show)input.checked=false;
  const inc=includes.includes(t.dataset.toggle);
  t.classList.toggle('is-included',inc);
  if(input&&input.dataset.addonKey!==undefined){input.disabled=inc||!show;if(inc)input.checked=false}
  const lab=t.querySelector('[data-price-label]');
  if(lab){if(!lab.dataset.base)lab.dataset.base=lab.textContent;lab.textContent=inc?'Included':lab.dataset.base}
 });
 const swap=q('[data-toggle="swap"] input');
 if(swap){const pre=q('[data-toggle="prewed"]');pre?.classList.toggle('is-swapped',key==='legacy'&&swap.checked)}
}
function syncHours(){
 hourBoxes.forEach((b,i)=>b.checked=i<hours);
 q('[data-hours]').textContent=hours;
 q('[data-hours-badge]').textContent='+'+hours;
 q('[data-toggle="hours"]').classList.toggle('is-on',hours>0);
}
function travel(key){
 const opt=town?.selectedOptions?.[0],fee=Number(opt?.dataset.feeCents??NaN),note=q('[data-travel-note]');
 travelBox.checked=false;travelBox.dataset.addonKey='';travelBox.dataset.addonPriceCents='0';travelBox.value='';
 if(!opt||!opt.value&&!opt.dataset.feeCents){note.textContent='Choose the town to see travel.';return 0}
 const name=opt.textContent;
 if(fee<0){note.textContent='We’ll confirm travel on WhatsApp before you pay anything extra.';return 0}
 if(fee===0){note.textContent=`Travel to ${name} is free.`;return 0}
 if(FREE_TRAVEL.includes(key)){note.innerHTML=`Travel to ${name} is <b>free</b> with this package (normally ${rand(fee)}).`;return 0}
 travelBox.checked=true;travelBox.dataset.addonKey=`wedding-travel-${fee/100}`;travelBox.dataset.addonPriceCents=String(fee);travelBox.value=`Travel to ${name} · ${rand(fee)}`;
 note.innerHTML=`Travel to ${name}: <b>${rand(fee)}</b>. Free on the Celebration and the Legacy.`;
 return fee;
}
function nudge(key,build){
 const el=q('[data-nudge]');el.hidden=true;if(key!=='custom')return;
 const target=[...pkgs].filter(p=>p.dataset.pkg!=='custom'&&build>=Number(p.dataset.priceCents)-50000).pop();
 if(!target)return;
 el.innerHTML=`You’ve built most of <b>${target.value.split(' · ')[0]}</b>. Get all of it for ${rand(Number(target.dataset.priceCents))}. <button type="button" data-switch="${target.id}">Switch</button>`;
 el.hidden=false;
}
function lobola(){
 const box=q('[data-toggle="lobola"]'),input=box?.querySelector('input'),time=q('[data-lobola-time]');if(!input||!time)return;
 const on=input.checked&&!box.hidden;time.required=on;if(!on)time.value='';
 input.value='Lobola negotiations · +R1,500'+(time.value?` · arrive by ${time.value}`:'');
}
function calc(){
 const p=pkg();if(!p)return;
 const key=p.dataset.pkg,includes=(p.dataset.includes||'').split(' ').filter(Boolean);
 syncToggles(key,includes);syncHours();lobola();
 form.querySelector('[name="client_type"]').value=key;
 form.querySelector('[name="budget_range"]').value=p.value;
 const base=Number(p.dataset.priceCents);
 const lines=[[p.value.split(' · ')[0],base]];
 if(hours)lines.push([`Extra hours × ${hours}`,hours*HOUR]);
 qa('.w-toggle input[data-addon-key]').forEach(i=>{if(i.checked&&!i.disabled&&!i.closest('[hidden]'))lines.push([i.closest('.w-toggle').querySelector('b').textContent,Number(i.dataset.addonPriceCents)])});
 const build=lines.reduce((n,l)=>n+l[1],0);
 const t=travel(key);if(t)lines.push(['Travel',t]);
 if(q('[data-toggle="usb"] input')?.checked)lines.push(['Keepsake USB',0]);
 const total=build+t;
 q('[data-lines]').innerHTML=lines.map(([k,v],i)=>`<div><dt>${k}</dt><dd>${v===0?'Free':(i&&v>0?'+':'')+rand(v)}</dd></div>`).join('');
 q('[data-total]').textContent=rand(total);
 q('[data-deposit]').textContent=rand(Math.round(total*0.25/100)*100);
 const bt=q('[data-bar-total]');if(bt){bt.textContent=rand(total);q('[data-bar-dep]').textContent=`${q('[data-deposit]').textContent} secures your date`}
 nudge(key,build);
}
// Phones: keep the total in a bar at the bottom while choosing, hide it once the real total is on screen.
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
