/* Non-browser CPU checks: real Three math, production functions, mocked Canvas2D calls. */
import fs from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';
import { parse } from 'acorn';
import * as THREE from 'three';

const application = fs.readFileSync(new URL('../app.module.js', import.meta.url), 'utf8');
const tree = parse(application, { ecmaVersion: 'latest', sourceType: 'module' });
function applicationFunction(name) {
  const node = tree.body.find(item => item.type === 'FunctionDeclaration' && item.id?.name === name);
  assert(node, `Production function ${name} must exist`);
  return application.slice(node.start, node.end);
}
function applicationBinding(name) {
  for (const statement of tree.body) {
    if (statement.type !== 'VariableDeclaration') continue;
    const binding = statement.declarations.find(item => item.id.type === 'Identifier' && item.id.name === name);
    if (binding) return `${statement.kind} ${application.slice(binding.start, binding.end)};`;
  }
  throw new Error(`Production binding ${name} must exist`);
}
const helperAndFactory = ['makeCpuGeometryRenderer', 'makeSafeRenderer'].map(applicationFunction).join('\n');
let webglRequests=0,webglConstructs=0,rafId=0;
const listeners=new Map(),frames=new Map(),contexts=[];
class Element{
  constructor(tag){this.tagName=tag.toUpperCase();this.style={};this.dataset={};this.attrs={};this.children=[];this.width=300;this.height=150;this.textContent='';}
  get width(){return this.bitmapWidth;}set width(value){this.bitmapWidth=value;this.resetBitmap();}
  get height(){return this.bitmapHeight;}set height(value){this.bitmapHeight=value;this.resetBitmap();}
  resetBitmap(){if(this.context){this.context.arcs=[];this.context.background=null;this.context.dimensionClears++;}}
  append(...children){this.children.push(...children);}
  setAttribute(key,value){this.attrs[key]=value;}
  getAttribute(key){return this.attrs[key]??null;}
  getContext(kind,options){
    if(kind!=='2d'){webglRequests++;return null;}
    if(this.context)return this.context;
    this.contextOptions=options;
    const ctx={arcs:[],fills:0,dimensionClears:0,background:null,transforms:[],fillRect(){this.arcs=[];this.fills++;this.background=this.fillStyle;},setTransform(...args){this.transforms.push(args);},beginPath(){},arc(...args){this.arcs.push(args);},fill(){},fillText(){}};
    this.context=ctx;contexts.push(ctx);return ctx;
  }
}
const document={documentElement:{dataset:{msRenderer:'cpu',msLanguage:'en'}},createElement:tag=>new Element(tag),addEventListener(name,fn){if(!listeners.has(name))listeners.set(name,new Set());listeners.get(name).add(fn);},removeEventListener(name,fn){listeners.get(name)?.delete(fn);}};
const mockThree={...THREE,WebGLRenderer:class{constructor(){webglConstructs++;throw new Error('Unexpected GPU renderer');}}};
const sandbox={THREE:mockThree,document,devicePixelRatio:2,Math,Number,JSON,Float32Array,requestAnimationFrame:fn=>{const id=++rafId;frames.set(id,fn);return id;},cancelAnimationFrame:id=>frames.delete(id)};
vm.createContext(sandbox);
vm.runInContext(`
const state={object:'S3',observation:'slice',sliceKind:'exact',c:.6,epsilon:.05,pathT:0,seed:2101};
${applicationBinding('renderBudget')}
let currentRenderable=null,pointMeta=[];
const displayGroup=new THREE.Group(),scene=new THREE.Scene();scene.add(displayGroup);
const camera=new THREE.PerspectiveCamera(46,800/500,.1,100);camera.position.set(3.5,2.4,4.7);camera.lookAt(0,0,0);
${['mulberry32','randn','sampleS3','makePoints','renderS3'].map(applicationFunction).join('\n')}
${applicationBinding('s3Samples')}
${helperAndFactory}
const host={id:'threeScene',style:{height:''},clientWidth:800,clientHeight:500};
const renderer=makeSafeRenderer(host);
globalThis.api={renderer,host,scene,camera,state,s3Samples,makeRenderer:makeSafeRenderer,
run(next){Object.assign(state,next);displayGroup.clear();renderS3();renderer.render(scene,camera);return {...renderer.cpuStats};},
other(){return makeSafeRenderer({id:'functional3D',style:{height:''},clientWidth:600,clientHeight:400});},
unavailable(){return makeSafeRenderer({id:'threeScene',style:{height:''},clientWidth:800,clientHeight:500});}
};
`,sandbox,{timeout:10000});
const api=sandbox.api,report={scope:'Node functional smoke with actual pinned Three 0.180 geometry/camera math and mocked Canvas2D calls. This is not browser raster, keyboard, or mobile QA.',checks:[]};
function check(name,fn){fn();report.checks.push({name,pass:true});}
check('CPU selection creates Canvas2D without requesting WebGL',()=>{assert.equal(api.renderer.isCpuRenderer,true);assert.equal(api.renderer.isFallback,true);assert.equal(webglRequests,0);assert.equal(webglConstructs,0);});
check('CPU drawing requests a read-oriented backing without the opaque-context path',()=>{const options=api.renderer.domElement.children[0].contextOptions;assert.equal(options.willReadFrequently,true);assert.equal(options.alpha,true);});
check('Exact c=.6 slice renders a bounded finite sample',()=>{const s=api.run({observation:'slice',sliceKind:'exact',c:.6});assert.equal(s.sourceVertices,2665);assert(s.sampledVertices>0&&s.sampledVertices<=2400);assert(s.visiblePoints>0);assert(api.renderer.domElement.children[1].textContent.includes('r = √(1−c²) = 0.8000'));report.exactSlice=s;});
check('Repeated same-size layout updates retain the painted bitmap; changed dimensions repaint',()=>{const ctx=contexts[0],clears=ctx.dimensionClears,marks=ctx.arcs.length;assert(marks>0);assert.equal(ctx.background,'#06131d');api.renderer.setSize(800,500);api.renderer.setSize(800,500);assert.equal(ctx.dimensionClears,clears);assert.equal(ctx.arcs.length,marks);api.renderer.setSize(640,400);assert(ctx.dimensionClears>clears);assert.equal(ctx.arcs.length,0);api.renderer.render(api.scene,api.camera);assert(ctx.arcs.length>0);assert.equal(ctx.background,'#06131d');api.renderer.setSize(800,500);api.renderer.render(api.scene,api.camera);});
check('Layout-feedback model retains first paint; the old in-flow layout drifts and clears it',()=>{
  // This is a deliberately small, non-browser layout model. It captures only
  // the observed chain: an auto-height host, a 2px border, an in-flow replaced
  // canvas sized by its intrinsic ratio, and ResizeObserver bitmap clearing.
  // Real browser first-paint and passive-height checks remain required.
  function styleValue(element,name){
    if(element.style[name]!==undefined)return element.style[name];
    const declarations=Object.fromEntries((element.style.cssText||'').split(';').filter(Boolean).map(part=>{const split=part.indexOf(':');return[part.slice(0,split).trim(),part.slice(split+1).trim()];}));
    return declarations[name]||'';
  }
  function fixture(oldLayout){
    const host={id:'threeScene',style:{height:''},clientWidth:542,stageHeight:420,children:[],
      get clientHeight(){
        if(this.style.height==='100%')return this.stageHeight;
        const canvas=this.children[0]?.children[0];
        if(!canvas)return 300;
        if(styleValue(canvas,'position')==='absolute')return 220;
        return Math.max(220,Math.ceil((this.clientWidth-4)*canvas.height/canvas.width+4));
      }};
    const renderer=api.makeRenderer(host),canvas=renderer.domElement.children[0];host.children=[renderer.domElement];
    if(oldLayout){host.style.height='';canvas.style.position='static';}
    const heights=[],paintRetained=[];
    for(let frame=0;frame<8;frame++){
      renderer.render(api.scene,api.camera);
      const observedHeight=host.clientHeight;
      renderer.setSize(host.clientWidth,observedHeight);
      heights.push(host.clientHeight);paintRetained.push(canvas.context.arcs.length>0&&canvas.context.background==='#06131d');
    }
    renderer.dispose();assert.equal(host.style.height,'','Dispose must restore the previous inline host height');
    return{heights,paintRetained};
  }
  const legacy=fixture(true),current=fixture(false);
  assert(new Set(legacy.heights).size>1,'Negative control must reproduce the observed height drift');
  assert(legacy.paintRetained.every(value=>!value),'The old layout must erase the bitmap after each draw in this model');
  assert.deepEqual(current.heights,Array(8).fill(420));
  assert(current.paintRetained.every(Boolean),'The fixed layout must retain paint without a user interaction');
  report.layoutModel={scope:'Non-browser feedback model with old-layout negative control',legacy,current};
});
check('Exact |c|=1 degenerates to a single point',()=>{const s=api.run({c:1});assert.equal(s.sourceVertices,1);assert.equal(s.sampledVertices,1);assert.equal(s.visiblePoints,1);assert(api.renderer.domElement.children[1].textContent.includes('single point'));});
check('Exact |c|>1 is empty',()=>{const s=api.run({c:1.2});assert.equal(s.sourceVertices,0);assert.equal(s.sampledVertices,0);assert.equal(s.visiblePoints,0);});
check('Near-degenerate slice uses analytic radius, not decorative sphere size',()=>{api.run({c:.9999999});const arcs=contexts[0].arcs;assert(arcs.length>0);const x=arcs.map(a=>a[0]),y=arcs.map(a=>a[1]);assert(Math.max(...x)-Math.min(...x)<.2);assert(Math.max(...y)-Math.min(...y)<.2);});
check('Slab uses the exact existing filtered sample set',()=>{const s=api.run({sliceKind:'slab',c:.2,epsilon:.05});const expected=api.s3Samples.filter(x=>Math.abs(x[3]-.2)<.05).length;assert.equal(s.sourceVertices,expected);assert(s.visiblePoints>0);report.slab=s;});
check('Projection reuses all9500source samples and caps displayed vertices',()=>{const s=api.run({observation:'projection',pathT:.4});assert.equal(s.sourceVertices,9500);assert.equal(s.sampledVertices,2375);assert(s.visiblePoints>0);report.projection=s;});
check('CPU picking indices include only visible, actually sampled source points',()=>{const indices=[...api.renderer.cpuPickIndices];assert.equal(indices.length,api.renderer.cpuStats.visiblePoints);assert(indices.every(i=>i%4===0));assert(!api.renderer.cpuPickIndices.has(1));});
check('Stereographic view preserves original exclusion, clipping and rescaling',()=>{const s=api.run({observation:'stereo'});const expected=api.s3Samples.filter(x=>{const den=1-x[3];return den>=.025&&Math.hypot(x[0]/den,x[1]/den,x[2]/den)<=4.5;}).length;assert.equal(s.sourceVertices,expected);assert(s.sampledVertices<=2400);assert(s.visiblePoints>0);report.stereographic=s;});
check('CPU preference leaves other module renderer unavailable, with explicit2D/table scope',()=>{const r=api.other();assert(r.isFallback);assert(!r.isCpuRenderer);assert(r.domElement.textContent.includes('CPU mode'));assert.equal(webglRequests,0);});
check('Language-change event updates the CPU caption to Korean',()=>{document.documentElement.dataset.msLanguage='ko';for(const listener of listeners.get('mathscope:languagechange')||[])listener();assert(api.renderer.domElement.children[1].textContent.includes('CPU 투영'));});
check('Responsive resize and pixel-ratio cap are applied',()=>{api.renderer.setPixelRatio(3);api.renderer.setSize(360,260);const canvas=api.renderer.domElement.children[0];assert.equal(canvas.width,540);assert.equal(canvas.height,390);});
check('CPU animation callback stays within10fps and disposal clears the loop and host layout override',()=>{let calls=0;api.renderer.setAnimationLoop(()=>calls++);for(let time=0;time<=1000;time+=16){const entry=frames.entries().next().value;if(!entry)break;frames.delete(entry[0]);entry[1](time);}assert(calls>=8&&calls<=11);api.renderer.dispose();assert.equal(frames.size,0);assert.equal(api.host.style.height,'');});
check('Unsupported optional WebGL returns CPU fallback without a Three constructor',()=>{document.documentElement.dataset.msRenderer='webgl';const r=api.unavailable();assert(r.isCpuRenderer);assert.equal(r.cpuStats.reason,'webgl-unavailable');assert.equal(webglRequests,1);assert.equal(webglConstructs,0);r.dispose();});
report.webglRequests=webglRequests;report.webglConstructs=webglConstructs;report.pass=true;report.count=report.checks.length;
console.log('PASS CPU renderer: ' + JSON.stringify({scope:report.scope,pass:true,checks:report.count,forcedCpuWebglRequests:0,optionalUnavailableWebglRequests:webglRequests,threeRendererConstructions:webglConstructs,projection:report.projection},null,2));
