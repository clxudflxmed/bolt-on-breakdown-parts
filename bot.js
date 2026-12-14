/* Bolt-On Breakdown parts helper: a small chat that answers from the videos on this page. No AI service, no data collected. */
(function(){
const CSS=`#bb-btn{position:fixed;right:18px;bottom:18px;z-index:50;background:#e8590c;color:#fff;border:0;border-radius:999px;padding:13px 18px;font:700 .95rem system-ui,sans-serif;box-shadow:0 6px 20px #0003;cursor:pointer}
#bb-box{position:fixed;right:18px;bottom:80px;z-index:50;width:min(370px,calc(100vw - 24px));height:min(520px,calc(100vh - 110px));background:#fff;border:1px solid #e3e6eb;border-radius:16px;box-shadow:0 12px 40px #0003;display:none;flex-direction:column;overflow:hidden;font:15px/1.45 system-ui,sans-serif;color:#14171c}
#bb-box.open{display:flex}#bb-hd{background:#14171c;color:#fff;padding:12px 14px;display:flex;justify-content:space-between;align-items:center}
#bb-hd b{font-size:.98rem}#bb-hd small{display:block;color:#aab1bb;font-weight:400}#bb-x{background:none;border:0;color:#fff;font-size:1.3rem;cursor:pointer}
#bb-log{flex:1;overflow-y:auto;padding:12px;background:#f6f7f9}.bb-m{max-width:88%;margin:0 0 10px;padding:9px 12px;border-radius:12px;white-space:pre-line}
.bb-b{background:#fff;border:1px solid #e3e6eb}.bb-u{background:#e8590c;color:#fff;margin-left:auto}
.bb-r{background:#fff;border:1px solid #e3e6eb;border-radius:10px;padding:8px 10px;margin-top:8px;white-space:normal}.bb-r b{display:block;font-size:.9rem;margin-bottom:4px}
.bb-r a{display:inline-block;font-size:.82rem;margin:3px 6px 0 0;color:#c44a08;text-decoration:none;font-weight:600}
#bb-chips{display:flex;flex-wrap:wrap;gap:6px;padding:8px 12px 0;background:#f6f7f9}#bb-chips button{border:1px solid #e3e6eb;background:#fff;border-radius:999px;padding:5px 10px;font-size:.82rem;cursor:pointer}
#bb-f{display:flex;gap:8px;padding:10px;border-top:1px solid #e3e6eb;background:#fff}#bb-in{flex:1;border:1px solid #e3e6eb;border-radius:10px;padding:10px;font-size:.95rem;outline:none}
#bb-f button{background:#e8590c;color:#fff;border:0;border-radius:10px;padding:0 14px;font-weight:700;cursor:pointer}`;
const st=document.createElement('style');st.textContent=CSS;document.head.appendChild(st);
const wrap=document.createElement('div');wrap.innerHTML=`<button id="bb-btn" aria-label="Open parts helper">💬 Find a part</button>
<div id="bb-box" role="dialog" aria-label="Parts helper"><div id="bb-hd"><div><b>Parts helper</b><small>Ask about any truck, Jeep or mod from our videos</small></div><button id="bb-x" aria-label="Close">×</button></div>
<div id="bb-log"></div><div id="bb-chips"></div><form id="bb-f"><input id="bb-in" placeholder="e.g. leveling kit for my F-150" autocomplete="off"><button>Send</button></form></div>`;
document.body.appendChild(wrap);
const $=s=>document.querySelector(s),log=$('#bb-log');
const cards=[...document.querySelectorAll('.card')].map(c=>({title:c.querySelector('h2').textContent,q:c.dataset.q,
  watch:c.querySelector('.watch').href,buys:[...c.querySelectorAll('.buy')].map(a=>({name:a.textContent.replace('↗','').trim(),url:a.href}))}));
const ALIAS={f150:'f-150','f 150':'f-150',ford:'f-150',chevy:'silverado',chevrolet:'silverado',gmc:'silverado',sierra:'silverado',dodge:'ram',jeep:'wrangler',jl:'wrangler',jk:'wrangler',toyota:'tacoma',taco:'tacoma',honda:'civic',subaru:'wrx',nissan:'370z',z:'370z',gt86:'gr86',brz:'gr86',vw:'gti',golf:'gti',mustang:'mustang',camaro:'camaro',
  lift:'lift',level:'leveling',leveling:'leveling',hitch:'hitch',tow:'hitch',towing:'hitch',tonneau:'bed cover',cover:'cover',steps:'steps','running boards':'steps',nerf:'nerf',liner:'liners',liners:'liners',mats:'liners',headlight:'headlight',headlights:'headlight',led:'led',
  tires:'tires',tire:'tires',wheels:'wheels',wheel:'wheels',rims:'wheels',exhaust:'exhaust',muffler:'exhaust',intake:'intake',tune:'tune',coilovers:'coilovers',coilover:'coilovers',springs:'springs',lowering:'lowering',brakes:'brake',brake:'brake',pads:'brake',headers:'headers',header:'headers',stabilizer:'stabilizer',shifter:'shifter',sway:'sway'};
const STOP=new Set('a an the for my on of to i me we you is it do does what which how can get need want best cheap cheapest good find show and or with in this that some any parts part mod mods video'.split(' '));
function say(t,who){const d=document.createElement('div');d.className='bb-m '+(who||'bb-b');d.textContent=t;log.appendChild(d);log.scrollTop=1e9;return d}
function chips(list){const c=$('#bb-chips');c.innerHTML='';list.forEach(x=>{const b=document.createElement('button');b.type='button';b.textContent=x;b.onclick=()=>ask(x);c.appendChild(b)})}
function results(rs){const d=say(rs.length===1?'Here\u2019s the video for that:':'Here\u2019s what we\u2019ve covered:');
  rs.forEach(r=>{const e=document.createElement('div');e.className='bb-r';const b=document.createElement('b');b.textContent=r.title;e.appendChild(b);
    const w=document.createElement('a');w.href=r.watch;w.target='_blank';w.rel='noopener';w.textContent='▶ Watch';e.appendChild(w);
    r.buys.slice(0,3).forEach(x=>{const a=document.createElement('a');a.href=x.url;a.target='_blank';a.rel='noopener nofollow';a.textContent='Buy at '+x.name+' ↗';e.appendChild(a)});
    if(!r.buys.length){const s=document.createElement('a');s.href=r.watch;s.target='_blank';s.textContent='Parts in description';e.appendChild(s)}d.appendChild(e)});log.scrollTop=1e9}
function terms(t){t=' '+t.toLowerCase().replace(/[^a-z0-9\- ]/g,' ')+' ';const out=new Set();
  for(const k in ALIAS){if(t.includes(' '+k+' '))out.add(ALIAS[k])}
  t.split(/\s+/).filter(w=>w.length>2&&!STOP.has(w)).forEach(w=>out.add(ALIAS[w]||w));return [...out]}
function search(t){const ts=terms(t);if(!ts.length)return[];
  return cards.map(c=>({c,s:ts.reduce((n,w)=>n+(c.q.includes(w)?(/^(f-150|silverado|ram|tacoma|wrangler|civic|wrx|370z|gr86|gti|mustang|camaro|miata|golf r)$/.test(w)?3:2):0),0)}))
   .filter(x=>x.s>0).sort((a,b)=>b.s-a.s).slice(0,3).map(x=>x.c)}
function ask(t){t=t.trim();if(!t)return;say(t,'bb-u');const l=t.toLowerCase();
  setTimeout(()=>{
  if(/^(hi|hey|hello|yo|sup)\b/.test(l)){say('Hey! Tell me your vehicle and the mod you\u2019re after, and I\u2019ll pull up the video and where to buy the parts.');return}
  if(/request|next video|make a video|do a video|cover my/.test(l)){say('We take requests! Comment your truck or car and the mod on any of our YouTube videos, and we\u2019ll try to break it down next.');const a=document.createElement('a');a.href='https://www.youtube.com/@BoltOnBreakdown';a.target='_blank';a.textContent='Open our YouTube ↗';a.className='bb-r';a.style.display='block';log.lastChild.appendChild(a);return}
  if(/fit|fitment|compatible|year|trim|will it work/.test(l)&&!search(l).length){say('Fitment depends on your exact year, cab and trim. Open the part on the store\u2019s page and use their \u201cfits my vehicle\u201d check before you buy. Tell me your truck and the mod and I\u2019ll find the video.');return}
  if(/sponsor|business|partner|collab|contact|email/.test(l)){say('For brand partnerships or business questions, email boltonbreakdownyt@gmail.com.');return}
  if(/sell|order|ship|return|refund|track/.test(l)){say('We don\u2019t sell anything here. Every buy button goes straight to the brand or retailer, so orders, shipping and returns are handled by that store.');return}
  if(/install|how do|how to|torque|tools/.test(l)&&!search(l).length){say('Our install videos walk through it in about 5 steps. Tell me the vehicle and the part, like \u201cnerf steps Ram 1500\u201d, and I\u2019ll find it. Always follow the manufacturer\u2019s instructions and torque specs.');return}
  const rs=search(l);
  if(rs.length){results(rs);chips(['Something else','Request a video','Fitment help']);return}
  say('We haven\u2019t covered that one yet. Try your vehicle (F-150, Silverado, Ram, Tacoma, Wrangler) or a mod (leveling kit, exhaust, hitch), or request it as our next video.');
  chips(['F-150','Silverado','Ram 1500','Tacoma','Wrangler','Request a video'])},250)}
let opened=false;
$('#bb-btn').onclick=()=>{const b=$('#bb-box');b.classList.toggle('open');if(!opened){opened=true;say('Hey! I can find the video and parts for your build. What are you driving, and what mod are you looking at?');chips(['F-150','Silverado','Ram 1500','Tacoma','Wrangler','Request a video'])}setTimeout(()=>$('#bb-in').focus(),50)};
$('#bb-x').onclick=()=>$('#bb-box').classList.remove('open');
$('#bb-f').onsubmit=e=>{e.preventDefault();const i=$('#bb-in');const v=i.value;i.value='';if(v==='Something else'){say(v,'bb-u');say('Sure, what else?');return}ask(v)};
})();
