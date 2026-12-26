import {meshLink} from './mesh-link.mjs';

// Wheel IDs from the two YAML examples, default span in days and close-up width in metres.
// Read the tooth counts (starts for the worm) from the exported gear meshes.
export const cremona = [
  ['r1-2','Vstup','Input','p-stroj','kolo-zeme',1/24,.19,{eye:[1,.32,-.48]}],
  ['r3-4','Mezikolo','Idler','kolo-hnaci','kolo-vlozene',1/4,.22],
  ['r4-5','Předloha','Countershaft','kolo-vlozene','kolo-mesic-37',1/4,.22],
  ['r6-7','Měsíc','Moon','p-mesic','kolo-mesic',1,.18,{eye:[1,.39,-.45]}],
  ['r8-9','30 dní','30 days','p-vlozeny','kolo-30d',1,.16,{eye:[1,-.43,-.45]}],
  ['r10-11','Slunce','Sun','p-slunce','kolo-slunce',10,.19,{eye:[1,.11,-.37]}],
  ['r12-13','Drak 1','Dragon 1','p-drak-a','p-drak-b',30,.17,
    {contact:[.045,.8475,-.925],eye:[-.25,1,.25],whole:[-.7,1,.6]}],
  ['r14-15','Drak 2','Dragon 2','p-drak-18','kolo-drak-24',10,.23,
    {eye:[.6,.45,1],whole:[1,.12,.19]}],
  ['r16-17','Šnek','Worm','sroub-drak','kolo-drak',180,.20,
    {contact:[0,.6375,-.79],eye:[.15,.42,1],worm:true}]
];

export const clusone = [
  ['c1-2','Vstup','Input','p-cas','kolo-32',1/12,.084],
  ['c3-5','Slunce','Sun','p-19','kolo-slunce',1/8,.09,{cone:true,eye:[.63,.1,1]}],
  ['c3-4','Měsíc','Moon','p-19','kolo-mesic',1/8,.09,{cone:true,eye:[.63,.1,-1]}],
  ['c6-7','Planeta A','Planet A','p-20','kolo-40',10,.034,{carrier:'h-slunce'}],
  ['c8-9','A → B','A → B','p-15','kolo-36',30,.034,{carrier:'h-slunce'}],
  ['c10-11','Zvěrokruh','Zodiac','p-26','kolo-67',30,.034,{carrier:'h-slunce'}],
  ['c-fg','Fáze Měsíce','Moon phase','kolo-f','kolo-g',5,.085,{carrier:'h-mesic'}]
];

const css = `
[hidden]{display:none!important}
:focus-visible{outline:2px solid #ffda90;outline-offset:2px}
#openMeshes,#meshTools button{color:#ffda90;border-color:#967744}
main{display:flex;align-items:center}
canvas{flex:1;min-width:0;touch-action:none;cursor:grab}
canvas:active{cursor:grabbing}
#meshPanel{width:clamp(298px,30%,358px);padding:12px 0 12px 2vw}
#choices,#meshTools{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:5px}
#meshTools{grid-template-columns:1fr 1fr;margin-top:8px}
#meshPanel button{font-size:13px;padding:7px 2px;min-height:36px}
#choices button{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px}
#choices button:last-child:nth-child(7){grid-column:1/-1;flex-direction:row;gap:10px}
#choices button[aria-pressed=true]{color:#111b20;background:#ffda90;border-color:#ffda90;font-weight:600}
#choices small{color:inherit;font-size:12px}
#detail{font-size:14px;line-height:1.55;margin-top:10px}
#detail b:first-child{color:#ffca6c}
#detail b:last-of-type{color:#82e2d4}
#view{max-width:100%}
@media(max-width:750px){
 header,footer{gap:6px;padding:7px 9px}
 header strong{flex-basis:100%;font-size:18px}
 button,select,output{font-size:13px}
 main{flex-direction:column}
 #meshPanel{width:100%;padding:6px 7px 0}
 #choices,#meshTools{gap:3px}
 #meshTools{margin-top:4px}
 #meshPanel button{font-size:12px;padding:2px 0;gap:1px;min-height:33px}
 #detail{text-align:center;font-size:12px;margin:4px 0}
 canvas{height:auto;min-height:0}
 #play{min-width:64px}
 #note{font-size:12px}
 input{flex-basis:100%}
}
@media(max-width:480px){
 header strong small{display:none}
 header strong{flex-basis:auto}
 #view{order:1;max-width:54%}
 #openMeshes{order:2;flex:1}
 #speed{max-width:36%}
 #mark{order:1}
}
@media(min-width:520px) and (max-height:500px){
 header,footer{gap:5px;padding:5px 8px}
 header strong{font-size:17px;flex-basis:auto}
 header strong small{display:none}
 button,select,output{font-size:12px;padding:5px}
 main{flex-direction:row;min-height:180px}
 #meshPanel{width:274px;padding:0 6px}
 #meshPanel button{font-size:12px;min-height:26px;padding:1px 0;gap:0}
 #meshTools,#choices{gap:3px}
 #meshTools{margin-top:3px}
 #detail{text-align:center;font-size:12px;line-height:1.25;margin:3px 0 0}
 canvas{height:100%}
 #note{font-size:12px}
 input{flex-basis:100px}
}
@media(max-width:519px){
 main{min-height:340px}
}
`;

// Both viewers use the same controls. The normal views retain their own framing,
// materials, long-interval conventions and speed settings.
export function pairViewer(T, {example, pairs, en, objects, camera, orbit, canvas, scene, lights,
                               view, speed, note, pairPeriod, onChange, overviewIndex}) {
  const text = (cs,english) => en ? english : cs;
  const $ = selector => document.querySelector(selector);
  const style = document.createElement('style');
  style.textContent = css;
  document.head.append(style);
  const title = text(pairs.length+' záběrů',pairs.length+' meshes');
  const mode = new Option(title,'mesh');
  view.add(mode);
  const open = document.createElement('button');
  open.id = 'openMeshes';
  open.textContent = text('Vybrat záběr','Select a mesh');
  view.after(open);
  const panel = document.createElement('aside');
  panel.id = 'meshPanel';
  panel.hidden = true;
  panel.innerHTML = '<div id="choices" role="group"></div><div id="meshTools"><button id="overview"></button><button id="zoom"></button></div><p id="detail" aria-live="polite"></p>';
  canvas.before(panel);
  const choices = $('#choices'), zoom = $('#zoom'), overview = $('#overview');
  choices.setAttribute('aria-label',title);
  overview.textContent = text('Všechny','All meshes');
  const objectsByName = new Map(objects.map(o=>[o.name,o]));
  const original = new Map();
  const byId = new Map();
  const paint = color => new T.MeshStandardMaterial({color,metalness:.18,roughness:.48});
  const gold = paint(0xf4af42), teal = paint(0x33c6ba);
  let current = null, closeUp = true, savedSpeed;
  const normalOptions = [...speed.options];
  for(const [id,cs,english,driver,follower,span,width,options] of pairs){
    const a=objectsByName.get(driver), b=objectsByName.get(follower);
    if(!a || !b) throw new Error('Missing gear for '+id);
    const n=a.userData.zuby, m=b.userData.zuby;
    original.set(a,a.material);
    original.set(b,b.material);
    const button=document.createElement('button');
    button.dataset.pair=id;
    button.textContent=text(cs,english);
    button.appendChild(document.createElement('small')).textContent=n+' → '+m;
    choices.append(button);
    const pair={id,a,b,n,m,span,width,button,...options};
    byId.set(id,pair);
    button.onclick=()=>select(pair);
  }

  const share = meshLink(example, 'gear-pair', en);

  function frame(){
    const {a,b,n,m,contact,cone,eye,whole,width}=current;
    const from=a.getWorldPosition(new T.Vector3()), to=b.getWorldPosition(new T.Vector3());
    // Each end of the conical pinion meets a wheel at a different depth.
    if(cone) from.z=to.z;
    const target=orbit.target;
    if(closeUp && contact) target.set(...contact);
    else target.lerpVectors(from,to,closeUp ? n/(n+m) : m/(n+m));
    const direction=closeUp ? eye || [.29,.12,1] : whole || [.24,.10,1];
    const extent=closeUp ? width : from.distanceTo(to)*2.5;
    const distance=extent/(2*Math.tan(camera.fov*Math.PI/360)*Math.min(1,camera.aspect));
    camera.position.set(...direction).normalize().multiplyScalar(distance).add(target);
    orbit.update();
    zoom.textContent=closeUp ? text('Celá dvojice','Whole pair') : text('Detail zubů','Tooth detail');
  }

  function duration(days){
    const [value,unit]=days<1/24 ? [days*1440,' min'] : days<1 ? [days*24,' h'] : [days,' d'];
    return value.toLocaleString(en?'en':'cs',{maximumFractionDigits:2})+unit;
  }

  function select(pair){
    if(!current) savedSpeed=speed.selectedIndex;
    current=pair;
    mode.selected=true;
    open.hidden=true;
    panel.hidden=false;
    $('#focus').textContent='';
    if($('#mark')) $('#mark').hidden=true;
    const {a,b,n,m,span,carrier,worm}=pair;
    for(const p of byId.values()) p.button.setAttribute('aria-pressed',p===pair);
    for(const o of objects) o.visible=o===a || o===b;
    a.material=gold;
    b.material=teal;
    scene.background.setHex(0x15242c);
    lights.forEach((light,i)=>light.intensity=[2.35,1.85,.88][i]);
    speed.replaceChildren(...[span/4,span,span*4].map(v=>new Option(duration(v),v)));
    speed.selectedIndex=1;
    const detail=$('#detail');
    detail.replaceChildren();
    const label=title=>{
      const el=document.createElement('b');
      el.textContent=title;
      return el;
    };
    const driver=worm ? text('Jednochodý šnek','Single-start worm') : text('Hnací','Driver')+' '+n;
    detail.append(label(driver),
                  ' → ',label(text('Hnané','Driven')+' '+m),document.createElement('br'),
                  text('Otáčka hnaného kola za ','Driven wheel turns once in ')+duration(pairPeriod(b,carrier)));
    const reference=carrier==='h-slunce' ? text('Pohled z kola Slunce.','Viewed from the Sun wheel.') :
      carrier==='h-mesic' ? text('Pohled z kotouče Měsíce.','Viewed from the Moon disc.') : '';
    note.textContent=(reference?reference+' ':'')+text('Zvolený interval trvá 48 s. Posuvníkem sledujte jednotlivé zuby.',
                                         'Each interval lasts 48 s. Use the slider to follow individual teeth.');
    onChange();
    frame();
    share(pair.id);
  }

  function leave(){
    if(!current) return;
    current=null;
    closeUp=true;
    open.hidden=false;
    panel.hidden=true;
    for(const [o,material] of original) o.material=material;
    speed.replaceChildren(...normalOptions);
    speed.selectedIndex=savedSpeed;
    onChange();
    share('');
  }

  function enter(pair){
    select(pair);
    pair.button.focus({preventScroll:true});
  }
  open.onclick=()=>enter(byId.values().next().value);
  zoom.onclick=()=>{closeUp=!closeUp;frame()};
  overview.onclick=()=>{
    view.selectedIndex=overviewIndex;
    view.onchange();
    open.focus({preventScroll:true});
  };
  const ray=new T.Raycaster();
  let down;
  canvas.addEventListener('pointerdown',e=>down=e.isPrimary?[e.clientX,e.clientY]:null);
  canvas.addEventListener('pointerup',e=>{
    if(current || !down || !e.isPrimary || e.button!==0 ||
       Math.hypot(e.clientX-down[0],e.clientY-down[1])>5) return;
    const r=canvas.getBoundingClientRect();
    ray.setFromCamera({x:2*(e.clientX-r.left)/r.width-1,y:1-2*(e.clientY-r.top)/r.height},camera);
    const hit=ray.intersectObjects(objects.filter(o=>o.visible),false)[0];
    if(!hit) return;
    // R4 and the conical pinion each participate in two distinct contacts.
    const options=[...byId.values()].filter(p=>p.a===hit.object || p.b===hit.object);
    const distance=p=>(p.a===hit.object?p.b:p.a).getWorldPosition(new T.Vector3()).distanceTo(hit.point);
    if(options.length) enter(options.sort((a,b)=>distance(a)-distance(b))[0]);
  });
  return {
    get active(){return current;},
    // Resize the projection without reselecting a view or resetting the orbit.
    resize(renderer){
      const w=canvas.clientWidth, h=canvas.clientHeight;
      if (!w || !h) return;
      const ratio=Math.min(1,camera.aspect)/Math.min(1,w/h);
      renderer.setSize(w,h,false);
      camera.aspect=w/h;
      camera.updateProjectionMatrix();
      camera.position.sub(orbit.target).multiplyScalar(ratio).add(orbit.target);
      orbit.update();
    },
    frame,
    changeView(){
      if(mode.selected) enter(byId.values().next().value);
      else leave();
    },
    present(){share.present?.()},
    connect(clock, restore){
      share.connect?.(speed, () => {
        if (!current) return;
        const {id, a, b, carrier} = current;
        const fast = 1 / Math.min(pairPeriod(a, carrier), pairPeriod(b, carrier));
        return {...clock(), pair:id, fast};
      }, restore, id => {
        if (byId.has(id)) select(byId.get(id));
        else overview.click();
      });
    },
    init(){
      const id=new URL(location.href).searchParams.get('pair');
      if(byId.has(id)) select(byId.get(id));
      else share('');
    }
  };
}
