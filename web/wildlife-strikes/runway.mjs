const el=id=>document.getElementById(id),feet=el('feet'),params=new URLSearchParams(location.search);
const flags=['other','witness','damage'];
if(/^\d{1,3}$/.test(params.get('ft')) && Number(params.get('ft'))<=400)feet.value=params.get('ft');
for(const key of flags)el(key).checked=params.get(key)==='1';
function draw(){
 const n=feet.valueAsNumber, other=el('other').checked, witness=el('witness').checked, damage=el('damage').checked;
 const presumed=n<=200&&!other;
 const label=n+' ft · '+(n*.3048).toFixed(2)+' m';
 el('read').value=label;
 feet.setAttribute('aria-valuetext',label);
 document.querySelector('.plan').style.setProperty('--distance',n/4+'%');
 el('distance-tag').textContent=n+' ft';
 el('outcome').textContent=witness||damage?'Report the strike':presumed?'Presume a strike and report it':'No strike established by these facts';
 const reasons=[other?'Another cause explains the remains, so that find alone does not count.':presumed?'The find is within the 200-foot zone. The operator must record the presumed strike even without a witness.':'The find alone is outside the 200-foot zone.'];
 if(witness)reasons.push('The pilot’s report counts even if the pilot is unsure.');
 if(damage)reasons.push('The aircraft damage is separate evidence of a wildlife strike.');
 el('why').textContent=reasons.join(' ');
 const url=new URL(location.href);
 url.search=new URLSearchParams({ft:n,...Object.fromEntries(flags.filter(k=>el(k).checked).map(k=>[k,1]))});
 url.hash='experiment';el('share').href=url;
}
for(const b of document.querySelectorAll('[data-ft]'))b.onclick=()=>{feet.value=b.dataset.ft;draw()};
el('experiment').oninput=draw;
draw();el('experiment').hidden=false;
