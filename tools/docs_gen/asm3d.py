"""
Вкладка «Сборка 3D» для docs/wiring.html: как ставится STM32F4DISCOVERY на шилд.

  * живая 3D-сцена (three.js r128 с cdnjs/jsdelivr — нужен интернет; без него остаются снимки ниже):
    шилд — рендер разведённой платы из KiCad (docs/assembly/3d/shield_top.jpg, shield_bot.jpg), разъёмы и гнёзда —
    по площадкам из els_shield.kicad_pcb; Discovery — по чертежу ST UM1472 рис. 10 (66 × 97 мм, выводы P1/P2 из
    hardware/shield/design.py, сверенные с UM1472 табл. 5);
  * четыре положения: правильно / повёрнута на 180° / лицом вниз / под шилдом — что при каждом попадает куда;
  * снимки (docs/assembly/3d/*.jpg) — делает tools/docs_gen/asm3d_shots.py (KiCad + headless Chrome).
Ссылки на положение: wiring.html#asm, #asm-rot, #asm-flip, #asm-under.
"""
import json

IMG = 'assembly/3d/'


def pane(fp, p1, p2):
    """HTML вкладки и её скрипт. fp — площадки разъёмов из SD.footprints(), p1/p2 — {вывод: имя} разъёмов Discovery."""
    kk = []
    for ref, pads in fp.items():
        if not ref.startswith('J') or ref in ('J1', 'J2') or not pads:
            continue
        xs = [p[0] for p in pads.values()]
        ys = [p[1] for p in pads.values()]
        idc = ref == 'J7'
        m = 2.6 if not idc else 3.4
        kk.append([ref, round(min(xs) - m, 2), round(min(ys) - m, 2), round(max(xs) + m, 2), round(max(ys) + m, 2), idc])
    j1 = fp['J1'][1]
    j2 = fp['J2'][1]
    data = {'kk': kk, 'j1': j1, 'j2': j2, 'p1': {str(k): v for k, v in p1.items()}, 'p2': {str(k): v for k, v in p2.items()}}
    return HTML.replace('__IMG__', IMG), JS.replace('__ASM__', json.dumps(data, ensure_ascii=False)).replace('__IMGDIR__', IMG)


CSS = r'''
#p-asm .asm{display:grid;grid-template-columns:minmax(0,1fr) minmax(280px,380px);gap:14px;margin:0 18px 18px}
#p-asm .stage{position:relative;border:1px solid var(--line);border-radius:10px;background:#0a101c;height:min(calc(100vh - 170px),760px);min-height:420px;overflow:hidden}
#p-asm canvas{position:absolute;inset:0;width:100%;height:100%;display:block;touch-action:none}
#p-asm .lbl{position:absolute;left:0;top:0;font-size:12px;white-space:nowrap;pointer-events:none;background:#020617e6;color:#e2e8f0;border:1px solid #475569;padding:2px 7px;border-radius:4px;transform:translate(-50%,-130%)}
#p-asm .lbl.g{border-color:#22c55e;color:#86efac}#p-asm .lbl.r{border-color:#f43f5e;color:#fda4af;font-weight:700}
#p-asm .vbtn{position:absolute;left:10px;top:10px;display:flex;gap:6px;flex-wrap:wrap}
#p-asm .hint{position:absolute;right:10px;bottom:8px;color:var(--dim);font-size:12px;pointer-events:none}
#p-asm .off{position:absolute;inset:0;display:none;align-items:center;justify-content:center;text-align:center;padding:20px;color:var(--dim)}
#p-asm .side{display:flex;flex-direction:column;gap:12px}
#p-asm *{min-width:0}#p-asm .modes{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:8px}
#p-asm .modes button{text-align:left;background:var(--card);color:var(--text);border:2px solid var(--line);border-radius:8px;padding:9px 11px;font-size:14px;font-weight:700;cursor:pointer}
#p-asm .modes button small{display:block;font-weight:400;color:var(--dim);font-size:12px}
#p-asm .modes button.on.good{border-color:#22c55e}#p-asm .modes button.on.bad{border-color:var(--acc)}
#p-asm .verdict{border-left:5px solid #22c55e;padding:2px 0 2px 12px}#p-asm .verdict.bad{border-color:var(--acc)}
#p-asm .verdict h3{margin:0 0 4px;font-size:17px;color:#86efac}#p-asm .verdict.bad h3{color:#fda4af}
#p-asm .verdict p{margin:0 0 6px}#p-asm .verdict ul{margin:0;padding-left:18px}
#p-asm .rng{display:flex;gap:8px;align-items:center;flex-wrap:wrap}#p-asm .rng input{flex:1 1 140px;accent-color:var(--acc)}
#p-asm .rng button{background:var(--card);color:var(--text);border:1px solid var(--line);border-radius:8px;padding:7px 12px;cursor:pointer}
#p-asm .more{margin:0 18px 30px;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:24px}
#p-asm h2{font-size:17px;margin:0 0 8px;color:var(--text)}
#p-asm .shots{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;margin:0 18px 18px}
#p-asm figure{margin:0;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}
#p-asm figure img{display:block;width:100%;height:auto}
#p-asm figcaption{padding:7px 10px;font-size:13px}#p-asm figcaption b.r{color:#fda4af}#p-asm figcaption b.g{color:#86efac}
#p-asm ol{margin:0;padding-left:20px}#p-asm li{margin:0 0 6px}
#p-asm table{border-collapse:collapse;width:100%}#p-asm td{border-bottom:1px solid var(--line);padding:5px 6px 5px 0;vertical-align:top}
#p-asm td.n{white-space:nowrap;font-variant-numeric:tabular-nums}
@media (max-width:900px){#p-asm .asm,#p-asm .more{grid-template-columns:minmax(0,1fr)}#p-asm .stage{height:62vh}}
body.shot #p-asm .stage{position:fixed;inset:0;height:auto;z-index:50;border:0;border-radius:0}
body.shot #p-asm .vbtn,body.shot #p-asm .hint{display:none}
'''

HTML = r'''<div class="pane" id="p-asm">
<p class="note">Discovery ставится <b style="color:#86efac">только сверху</b> — на стороне с деталями и подписями, <b style="color:#86efac">лицом вверх</b>, разъёмом USB ST-LINK к верхнему краю шилда (там разъёмы СБРОС и РЕЗЕРВ). Гнёзда симметричны: повёрнутая на 180° или перевёрнутая плата тоже входит в них — и сгорает.</p>
<div class="asm">
<div class="stage" id="a-stage"><canvas id="a-cv" aria-label="3D: шилд и Discovery"></canvas><div id="a-lb"></div>
<div class="vbtn"><button data-v="iso">3D</button><button data-v="top">Сверху</button><button data-v="side">Сбоку</button><button data-v="front">С нижнего края</button></div>
<div class="hint">тянуть — вращать, колесо / два пальца — масштаб</div>
<div class="off" id="a-off">3D-вид не загрузился (нужен интернет и WebGL). Ниже — снимки тех же положений.</div></div>
<div class="side">
<div class="modes" id="a-modes">
<button class="good on" data-m="ok">Правильно<small>сверху, лицом вверх, USB к верхнему краю</small></button>
<button class="bad" data-m="rot">Повёрнута на 180°<small>USB к нижнему краю</small></button>
<button class="bad" data-m="flip">Лицом вниз<small>перевёрнута на шилде</small></button>
<button class="bad" data-m="under">Под шилдом<small>с обратной стороны</small></button></div>
<div class="rng"><label for="a-ex">Поднять</label><input id="a-ex" type="range" min="0" max="45" step="0.5" value="22"><button id="a-play">Вставить</button></div>
<div class="verdict" id="a-vd"></div>
</div></div>
<div class="shots">
<figure><img src="__IMG__asm_ok.jpg" alt="Discovery на шилде, правильно" loading="lazy"><figcaption><b class="g">Правильно.</b> Сверху, лицом вверх, USB ST-LINK — к краю с разъёмами СБРОС / РЕЗЕРВ.</figcaption></figure>
<figure><img src="__IMG__asm_rot.jpg" alt="Discovery повёрнута на 180 градусов" loading="lazy"><figcaption><b class="r">Нельзя: повёрнута на 180°.</b> Входит в гнёзда, 5 В шилда — на вывод PD15.</figcaption></figure>
<figure><img src="__IMG__asm_flip.jpg" alt="Discovery лицом вниз" loading="lazy"><figcaption><b class="r">Нельзя: лицом вниз.</b> Входит в гнёзда, 5 В шилда — на питание 3 В STM32.</figcaption></figure>
<figure><img src="__IMG__asm_under.jpg" alt="Discovery под шилдом" loading="lazy"><figcaption><b class="r">Не задумано: под шилдом.</b> Выводы совпадут, но кнопки и USB — в щели, гнёзда — против шелкографии.</figcaption></figure>
<figure><img src="__IMG__shield_iso.jpg" alt="Шилд, 3D-рендер KiCad" loading="lazy"><figcaption>Шилд без Discovery — рендер разведённой платы (KiCad). Все детали — сверху.</figcaption></figure>
<figure><img src="__IMG__shield_top.jpg" alt="Шилд сверху" loading="lazy"><figcaption>Шилд сверху: белый контур — место Discovery, надпись «USB ST-LINK вверх, лицом вверх».</figcaption></figure>
</div>
<div class="more">
<div><h2>Порядок</h2><ol>
<li>Мелочь, затем разъёмы по краям — всё на верхнюю сторону (снизу на шилде деталей нет).</li>
<li>Гнёзда J1 и J2 (2×25, «мама») — последними и сверху: вставьте, наденьте Discovery как на снимке «Правильно» и только потом паяйте снизу.</li>
<li>Без Discovery: 5 В на J3; на J3 и J19 — 4.9…5.2 В, на J2 выводы 3 и 4 — 4.5…4.9 В. Выключить.</li>
<li>Discovery — лицом вверх, USB ST-LINK к краю СБРОС / РЕЗЕРВ, вывод 1 P1 (GND, слева вверху) — над квадратной площадкой J1. Сдвиг на ряд проверить до включения.</li>
<li>Стойки M3 — в четырёх углах шилда снизу.</li></ol></div>
<div><h2>Размеры</h2><table>
<tr><td>Шилд</td><td class="n">96 × 126 мм</td></tr>
<tr><td>Discovery на шилде</td><td class="n">x 15…81, y 11…108 мм</td></tr>
<tr><td>Выводы 1 гнёзд J1 / J2</td><td class="n">x 21.33 / 72.13, y 44.82</td></tr>
<tr><td>Между крайними рядами P1–P2 (ST)</td><td class="n">53.34 мм</td></tr>
<tr><td>Зазор под Discovery (гнездо)</td><td class="n">≈ 8.5 мм</td></tr>
<tr><td>Самая высокая деталь под ней</td><td class="n">до 1.8 мм</td></tr></table>
<p class="note" style="margin:8px 0 0">Высоты гнёзд и разъёмов в 3D — типовые, для наглядности.</p></div>
</div></div>'''

JS = r'''
// ── Сборка 3D ───────────────────────────────────────────────────────────────────────────────────────────
const ASM=__ASM__;
const A={on:false};
function asmInit(){
 if(A.on)return;A.on=true;
 const stage=$('#a-stage'),cv=$('#a-cv');
 if(!window.THREE||!THREE.OrbitControls){$('#a-off').style.display='flex';asmVerdict();return;}
 const V=THREE.Vector3;
 let R;try{R=new THREE.WebGLRenderer({canvas:cv,antialias:true,preserveDrawingBuffer:true});}catch(e){$('#a-off').style.display='flex';asmVerdict();return;}
 R.setPixelRatio(Math.min(2,devicePixelRatio||1));R.outputEncoding=THREE.sRGBEncoding;R.setClearColor(0x0a101c);
 const S=new THREE.Scene(),cam=new THREE.PerspectiveCamera(35,1,1,2000),ctl=new THREE.OrbitControls(cam,cv);
 ctl.enableDamping=true;ctl.minDistance=60;ctl.maxDistance=600;
 S.add(new THREE.HemisphereLight(0xffffff,0x6b7280,0.8));const sun=new THREE.DirectionalLight(0xffffff,0.7);sun.position.set(-60,140,90);S.add(sun);
 let need=true;const TL=new THREE.TextureLoader();
 const tex=u=>{const t=TL.load(u,()=>{need=true});t.encoding=THREE.sRGBEncoding;t.anisotropy=8;return t};
 const M=(c,o)=>new THREE.MeshStandardMaterial(Object.assign({color:c,roughness:.6},o||{}));
 const box=(w,h,d,m,x,y,z,p)=>{const b=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),m);b.position.set(x,y,z);p.add(b);return b};
 const plane=(w,d,m,B,x,y,z,p)=>{const o=new THREE.Mesh(new THREE.PlaneGeometry(w,d),m);o.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(...B));o.position.set(x,y,z);p.add(o);return o};
 const UP=[new V(1,0,0),new V(0,0,-1),new V(0,1,0)],DOWN=[new V(-1,0,0),new V(0,0,-1),new V(0,-1,0)];
 const SX=x=>x-48,SZ=y=>y-63,T=1.6,SOCK=8.5,BH=2.5,PIN=6;
 const gold=M(0xd9b45a,{metalness:.7,roughness:.35}),black=M(0x1c1c1e,{roughness:.8}),white=M(0xf1efe6,{roughness:.7}),brass=M(0xc7a24a,{metalness:.6,roughness:.4});
 // шилд
 const sh=new THREE.Group();S.add(sh);
 box(96,T,126,M(0x3d4a2c),0,T/2,0,sh);
 plane(96,126,M(0xffffff,{map:tex('__IMGDIR__shield_top.jpg'),roughness:.55}),UP,0,T+.02,0,sh);
 plane(96,126,M(0xffffff,{map:tex('__IMGDIR__shield_bot.jpg'),roughness:.55}),DOWN,0,-.02,0,sh);
 [[3.5,3.5],[92.5,3.5],[3.5,122.5],[92.5,122.5]].forEach(([x,y])=>{const s=new THREE.Mesh(new THREE.CylinderGeometry(2.6,2.6,12,6),brass);s.position.set(SX(x),-6,SZ(y));sh.add(s)});
 ASM.kk.forEach(([r,a,b,c,d,idc])=>box(c-a,idc?9:6.5,d-b,idc?black:white,SX((a+c)/2),T+(idc?4.5:3.25),SZ((b+d)/2),sh));
 const sockets=new THREE.Group();sh.add(sockets);
 [ASM.j1,ASM.j2].forEach(p=>box(5.08,SOCK,63.5,black,SX(p[0]+1.27),T+SOCK/2,SZ(p[1]+30.48),sockets));
 // Discovery: верх рисуется по чертежу ST (66 × 97 мм), подписи выводов — из таблицы шилда
 const K=12,cnv=document.createElement('canvas');cnv.width=66*K;cnv.height=97*K;const g=cnv.getContext('2d');
 g.fillStyle='#f4f4ef';g.fillRect(0,0,cnv.width,cnv.height);g.strokeStyle='#1f7a3a';g.lineWidth=4;g.strokeRect(2,2,cnv.width-4,cnv.height-4);
 const px=v=>v*K;g.textBaseline='middle';
 const txt=(t,x,y,s,c,al,b)=>{g.font=(b?'700 ':'')+s+'px Arial';g.fillStyle=c;g.textAlign=al||'center';g.fillText(t,px(x),px(y))};
 const rect=(x,y,w,h,c,f)=>{g[f?'fillStyle':'strokeStyle']=c;g.lineWidth=3;g[f?'fillRect':'strokeRect'](px(x),px(y),px(w),px(h))};
 rect(27.5,0,11.2,8,'#9aa0a6',true);txt('USB ST-LINK',33.1,10.2,15,'#b91c1c','center',true);
 rect(24,13,12,12,'#222',true);txt('ST-LINK',30,19,13,'#ddd');
 txt('STM32F4DISCOVERY',33,29.5,20,'#1f7a3a','center',true);
 rect(25.5,41.3,14,14,'#222',true);txt('STM32F407VGT6',32.5,48.3,12,'#eee');
 [[20.3,'#2457d6','USER'],[44.6,'#222','RESET']].forEach(([x,c,n])=>{g.beginPath();g.arc(px(x),px(65.4),px(2.2),0,7);g.fillStyle=c;g.fill();txt(n,x,69.6,14,'#333')});
 [[29,'#f59e0b'],[31.5,'#22c55e'],[34,'#ef4444'],[36.5,'#3b82f6']].forEach(([x,c])=>rect(x,63.5,1.6,1,c,true));
 rect(32.8,92,8,5,'#9aa0a6',true);txt('USB OTG',36.8,89.8,13,'#555');rect(16.3,83,7,13,'#333',true);txt('аудио',19.8,81,13,'#555');
 const pins=(cols,names,sideL,sideR)=>{for(let i=0;i<25;i++){const y=33.82+2.54*i;cols.forEach((x,j)=>{const n=2*i+1+j;
   g.fillStyle='#c0392b';if(n==1){g.fillRect(px(x-.85),px(y-.85),px(1.7),px(1.7))}else{g.beginPath();g.arc(px(x),px(y),px(.85),0,7);g.fill()}
   const nm=names[String(n)]||'';if(j==0)txt(nm,x-1.4,y,13,'#14532d','right');else txt(nm,x+1.4,y,13,'#14532d','left')})}};
 pins([6.33,8.87],ASM.p1);pins([57.13,59.67],ASM.p2);
 txt('P1',7.6,31,16,'#14532d','center',true);txt('P2',58.4,31,16,'#14532d','center',true);
 txt('вывод 1 ▸',2.2,31,13,'#b91c1c','left',true);
 const dt=new THREE.CanvasTexture(cnv);dt.encoding=THREE.sRGBEncoding;dt.anisotropy=8;
 const D=new THREE.Group();S.add(D);const DX=x=>x-33,DZ=y=>y-48.5;
 box(66,T,97,M(0xe8ebe6),0,0,0,D);plane(66,97,M(0xffffff,{map:dt,roughness:.6}),UP,0,T/2+.02,0,D);
 [6.33,57.13].forEach(x=>box(5.08,BH,63.5,black,DX(x+1.27),T/2+BH/2,DZ(33.82+30.48),D));
 const pg=new THREE.BoxGeometry(.64,PIN,.64),up=new THREE.InstancedMesh(pg,gold,100),dn=new THREE.InstancedMesh(pg,gold,100),mm=new THREE.Matrix4();
 let k=0;[6.33,8.87,57.13,59.67].forEach(x=>{for(let i=0;i<25;i++){const z=DZ(33.82+2.54*i);mm.makeTranslation(DX(x),T/2+BH+PIN/2-1,z);up.setMatrixAt(k,mm);mm.makeTranslation(DX(x),-T/2-PIN/2,z);dn.setMatrixAt(k,mm);k++}});
 D.add(up,dn);
 const metal=M(0xb9bcc2,{metalness:.6,roughness:.35});
 box(11,4,8,metal,DX(33.1),T/2+2,DZ(3.6),D);box(8,3,5.5,metal,DX(36.7),T/2+1.5,DZ(94.3),D);box(7,5.5,13,black,DX(19.8),T/2+2.75,DZ(89.5),D);
 [[20.3,0x2457d6],[44.6,0x222222]].forEach(([x,c])=>{const b=new THREE.Mesh(new THREE.CylinderGeometry(1.9,1.9,4.2,20),M(c));b.position.set(DX(x),T/2+2.1,DZ(65.4));D.add(b)});
 const pin1S=new V(SX(ASM.j1[0]),T+SOCK,SZ(ASM.j1[1])),pin1D=new V(DX(6.33),T/2+BH+PIN-1,DZ(33.82)),usbD=new V(DX(33.1),T/2+4.5,DZ(1));
 const SEAT=T+SOCK+T/2,MD={ok:{r:[0,0,0],y:SEAT,dir:1},rot:{r:[0,Math.PI,0],y:SEAT,dir:1},flip:{r:[0,0,Math.PI],y:SEAT+BH,dir:1},under:{r:[0,0,0],y:-(SOCK+BH+T/2),dir:-1}};
 let cur={r:[0,0,0],y:SEAT+22};
 const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches||document.body.classList.contains('shot');
 const VW={iso:[100,118,140],top:[0,215,.01],side:[-210,34,0],front:[0,48,215],low:[115,-75,150]};
 A.view=v=>{const p=VW[v];cam.up.set(0,1,0);if(v=='top')cam.up.set(0,0,-1);cam.position.set(...p);ctl.target.set(0,v=='top'?0:6,0);ctl.update();need=true};
 A.redraw=()=>{need=true};
 const LB=$('#a-lb');
 const L=[{t:'вывод 1 гнезда J1',c:()=>'g',w:()=>pin1S.clone().add(new V(0,A.mode=='under'?-(2*T+2*SOCK):0,0))},
  {t:'вывод 1 P1 Discovery',c:()=>A.mode=='ok'||A.mode=='under'?'g':'r',w:()=>pin1D.clone().applyMatrix4(D.matrixWorld)},
  {t:'USB ST-LINK',c:()=>A.mode=='ok'?'':'r',w:()=>usbD.clone().applyMatrix4(D.matrixWorld)},
  {t:'верхний край: СБРОС, РЕЗЕРВ',c:()=>'',w:()=>new V(SX(78),T+8,SZ(1))}].map(l=>{const d=document.createElement('div');d.className='lbl';d.textContent=l.t;LB.appendChild(d);l.el=d;return l});
 function place(){const W=stage.clientWidth,H=stage.clientHeight;L.forEach(l=>{const p=l.w().project(cam);const vis=p.z<1&&Math.abs(p.x)<1.05&&Math.abs(p.y)<1.05;l.el.hidden=!vis;if(!vis)return;
  l.el.style.left=((p.x+1)/2*W)+'px';l.el.style.top=((1-p.y)/2*H)+'px';const c=l.c();l.el.className='lbl'+(c?' '+c:'')})}
 function size(){const W=stage.clientWidth,H=stage.clientHeight;if(!W||!H)return;R.setSize(W,H,false);cam.aspect=W/H;cam.fov=W<520?48:35;cam.updateProjectionMatrix();need=true}
 new ResizeObserver(size).observe(stage);ctl.addEventListener('change',()=>{need=true});
 let anim=null;const exI=$('#a-ex');
 exI.addEventListener('input',()=>{A.ex=+exI.value;anim=null;need=true});
 $('#a-play').addEventListener('click',()=>{anim={from:Math.max(A.ex,30),t0:performance.now()};need=true});
 function frame(now){requestAnimationFrame(frame);
  if(anim){const t=Math.min(1,(now-anim.t0)/1400),e=1-Math.pow(1-t,3);A.ex=anim.from*(1-e);exI.value=A.ex;if(t>=1)anim=null;need=true}
  const m=MD[A.mode],tg={r:m.r,y:m.y+m.dir*A.ex};let mv=false;
  for(let i=0;i<3;i++){const d=tg.r[i]-cur.r[i];if(Math.abs(d)>1e-3){cur.r[i]+=reduce?d:d*.14;mv=true}else cur.r[i]=tg.r[i]}
  {const d=tg.y-cur.y;if(Math.abs(d)>1e-3){cur.y+=reduce?d:d*.14;mv=true}else cur.y=tg.y}
  sockets.position.y=A.mode=='under'?-(T+SOCK):0;
  D.rotation.set(...cur.r);D.position.set(0,cur.y,SZ(59.5));
  if(ctl.update())need=true;if(!need&&!mv)return;need=false;R.render(S,cam);place()}
 size();A.view(A.mode=='under'?'low':'iso');requestAnimationFrame(frame);asmVerdict();
}
A.mode='ok';A.ex=22;
const AV={ok:['Так верно','Discovery сверху на стороне деталей, лицом вверх. USB ST-LINK — к верхнему краю шилда, между разъёмами РЕЗЕРВ PA5 PA7 и РЕЗЕРВ ВЫХОДЫ: там оставлен проход под штекер. Вывод 1 P1 — над квадратной площадкой гнезда J1.',['P1 → гнездо J1, P2 → J2, вывод в вывод','5 В шилда (J2 выводы 3, 4) → 5V Discovery через диод D1','кнопки RESET и USER, светодиоды и USB ST-LINK открыты']],
 rot:['Влезет, но сгорит','Гнёзда симметричны: повёрнутая на 180° Discovery входит в те же гнёзда, но P1 попадает в J2 задом наперёд.',['5 В шилда (J2 вывод 4) — на вывод PD15 STM32','питание 3 В шилда (J2 выводы 5, 6) — на выводы PD13 и PD14','все входы и выходы перепутаны: станок не работает, STM32 может сгореть']],
 flip:['Влезет, но сгорит','Штыри у Discovery с обеих сторон, поэтому перевёрнутая лицом вниз плата тоже входит в гнёзда, но ряд P1 оказывается в гнезде J2.',['5 В шилда (J2 вывод 4) — на питание 3 В STM32 (P1 вывод 3, VDD): сгорит сразу','остальные выводы перепутаны','кнопки и USB смотрят в шилд']],
 under:['Так плата не задумана','Если запаять гнёзда снизу и поставить Discovery лицом вверх под шилд, выводы совпадут — по вертикали это то же положение. Но делать так не нужно:',['кнопки RESET и USER, светодиоды и USB ST-LINK окажутся в щели под шилдом','гнёзда паяются против шелкографии: контур и метки Discovery — сверху','снизу торчат штыри Discovery: стойки M3 нужны выше 17 мм','ошибку ориентации снизу не видно']]};
function asmVerdict(){const v=AV[A.mode],el=$('#a-vd');el.className='verdict'+(A.mode=='ok'?'':' bad');el.innerHTML='';
 const h=document.createElement('h3');h.textContent=v[0];const p=document.createElement('p');p.textContent=v[1];const ul=document.createElement('ul');
 v[2].forEach(t=>{const li=document.createElement('li');li.textContent=t;ul.appendChild(li)});el.append(h,p,ul);
 $$('#a-modes button').forEach(b=>b.classList.toggle('on',b.dataset.m==A.mode));}
function asmMode(m){const was=A.mode;A.mode=m;asmVerdict();if(!A.view)return;
 if(m=='under')A.view('low');else if(was=='under')A.view('iso');A.redraw();}
$('#a-modes').addEventListener('click',e=>{const b=e.target.closest('button');if(b)asmMode(b.dataset.m)});
$$('#a-stage .vbtn button').forEach(b=>b.onclick=()=>A.view&&A.view(b.dataset.v));
asmVerdict();
// three.js — только когда открыли вкладку (остальная страница работает без интернета)
function asmOpen(){if(A.on||A.loading)return;A.loading=true;
 const src=['https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js','https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js'];
 const next=i=>{if(i>=src.length){asmInit();return}const s=document.createElement('script');s.src=src[i];s.onload=()=>next(i+1);s.onerror=()=>asmInit();document.head.appendChild(s)};
 if(window.THREE&&THREE.OrbitControls)asmInit();else next(window.THREE?1:0);}
'''
