// Exercise the generated Pages renderer using real Three.js math and a Canvas2D spy.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import vm from 'node:vm';

const require = createRequire(new URL('../../public-release/package.json', import.meta.url));
const THREE = require('three');
const {parseHTML} = require('linkedom');

export function checkExploreCpu(coreSource) {
  const start = coreSource.indexOf('function makeCpuGeometryRenderer(');
  const end = coreSource.indexOf('function disposeSceneTree(', start);
  assert(start >= 0 && end > start, 'Missing Pages renderer functions');
  const {document, Event} = parseHTML('<html><body></body></html>');
  const prefs = document.documentElement.dataset;
  Object.assign(prefs, {msRenderer: 'cpu', msLanguage: 'en'});
  let probes = 0, webgl = false, strokes = 0, fills = 0, disks = 0, frame = 0;
  const vertices = [];
  const pending = new Map();
  const ctx = {
    setTransform() {}, fillRect() {}, beginPath() {}, closePath() {}, setLineDash() {},
    moveTo(x, y) { vertices.push(x, y); }, lineTo() {}, arc() { disks++; },
    fill() { fills++; }, stroke() { strokes++; }
  };
  const create = document.createElement.bind(document);
  document.createElement = tag => {
    const element = create(tag);
    if (tag === 'canvas') element.getContext = type => {
      if (type === '2d') return ctx;
      probes++;
      return webgl ? {isContextLost: () => false} : null;
    };
    return element;
  };
  class MockWebGLRenderer { setPixelRatio() {} }
  const make = vm.runInNewContext(coreSource.slice(start, end) + '\nmakeSafeRenderer', {
    THREE: {...THREE, WebGLRenderer: MockWebGLRenderer}, document,
    devicePixelRatio: 1, renderBudget: {maxPixelRatio: 1.5},
    requestAnimationFrame(fn) { pending.set(++frame, fn); return frame; },
    cancelAnimationFrame(id) { pending.delete(id); }
  }, {timeout: 1000, contextCodeGeneration: {strings: false, wasm: false}});

  const camera = new THREE.PerspectiveCamera(44, 1.5, .1, 100);
  camera.position.set(0, 0, 6);
  const scene = new THREE.Scene(), group = new THREE.Group();
  scene.add(group);
  const mesh = new THREE.PlaneGeometry(1, 1);
  mesh.setAttribute('color', new THREE.Float32BufferAttribute([1,0,0, 0,1,0, 0,0,1, 1,1,1], 3));
  group.add(new THREE.Mesh(mesh, new THREE.MeshBasicMaterial({vertexColors: true})));
  const marker = new THREE.Mesh(new THREE.SphereGeometry(.15, 8, 6), new THREE.MeshBasicMaterial());
  marker.position.set(1, 0, 0);
  group.add(marker);
  group.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints([
    new THREE.Vector3(-1, 0, 0), new THREE.Vector3(1, 0, 0)
  ]), new THREE.LineDashedMaterial()));
  const host = id => ({id, clientWidth: 600, clientHeight: 400, style: {}});
  for (const id of ['functional3D', 'faBasis3D', 'ifc3D', 'geometryCore3D', 'pde3D',
                    'transfer3D', 'adapterC3D', 'perfectoid3D']) {
    const renderer = make(host(id));
    assert.equal(renderer.isCpuRenderer, true, id);
    const [canvas, caption] = renderer.domElement.children;
    renderer.setSize(600, 400);
    fills = strokes = disks = 0;
    vertices.length = 0;
    renderer.render(scene, camera);
    assert.equal(disks, 1, id + ' must draw a marker');
    assert.equal(fills, 3, id + ' must fill both indexed triangles and the marker');
    assert.equal(strokes, 3, id + ' must stroke both triangles and the link');
    assert(vertices.length > 0 && vertices.every(Number.isFinite), id + ' must project finite coordinates');
    const initial = vertices.splice(0);
    renderer.render(scene, camera);
    assert.equal(vertices.length, 0, id + ' should skip unchanged frames');
    camera.position.x = .5;
    renderer.render(scene, camera);
    assert(vertices.length > 0, id + ' must repaint when the camera moves');
    assert.notDeepEqual(vertices, initial);
    marker.visible = false;
    renderer.invalidate();
    renderer.render(scene, camera);
    assert.equal(renderer.cpuStats.primitives, 3, id + ' must update when the scene changes');
    marker.visible = true;
    camera.position.x = 0;
    const before = caption.textContent;
    prefs.msLanguage = 'ko';
    document.dispatchEvent(new Event('mathscope:languagechange'));
    renderer.render(scene, camera);
    assert.match(caption.textContent, /[가-힣]/);
    assert.notEqual(caption.textContent, before);
    renderer.setSize(360, 240);
    fills = 0;
    renderer.render(scene, camera);
    assert.equal(canvas.width, 360);
    assert.equal(canvas.height, 240);
    assert(fills > 0, id + ' must repaint after resizing');
    renderer.setAnimationLoop(() => {});
    assert.equal(pending.size, 1);
    renderer.dispose();
    assert.equal(pending.size, 0, id + ' leaked an animation frame');
    prefs.msLanguage = 'en';
    document.dispatchEvent(new Event('mathscope:languagechange'));
    assert.match(caption.textContent, /[가-힣]/, id + ' leaked a language listener');
  }
  assert.equal(probes, 0, 'CPU selection must not probe WebGL');
  prefs.msRenderer = 'webgl';
  const fallback = make(host('ifc3D'));
  assert.equal(fallback.cpuStats.reason, 'webgl-unavailable');
  fallback.dispose();
  webgl = true;
  assert(make(host('ifc3D')) instanceof MockWebGLRenderer);
  assert.equal(probes, 2);
}
