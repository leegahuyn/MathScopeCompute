// Pages presentation layer. Keep the original S³ sampler and its picking rules.
// The other Explore labs use lines and filled surfaces as well as point markers.
function makeSafeRenderer(el) {
  const cpu = el.id === 'threeScene' ? makeCpuGeometryRenderer : makeCpuLabRenderer;
  if (document.documentElement.dataset.msRenderer === 'cpu') return cpu(el, 'selected');
  try {
    const canvas = document.createElement('canvas');
    canvas.style.display = 'block';
    const gl = canvas.getContext('webgl2', {
      alpha: true, depth: true, stencil: false, antialias: true, premultipliedAlpha: true,
      preserveDrawingBuffer: false, powerPreference: 'default', failIfMajorPerformanceCaveat: false
    });
    if (!gl || gl.isContextLost()) return cpu(el, 'webgl-unavailable');
    const renderer = new THREE.WebGLRenderer({canvas, context: gl, antialias: true, alpha: true});
    renderer.setPixelRatio(Math.min(devicePixelRatio, renderBudget.maxPixelRatio));
    return renderer;
  } catch {
    return cpu(el, 'webgl-unavailable');
  }
}

// The picker and both rendering modes use the same camera. Preserve a minimum
// horizontal field of view when a phone makes the lab taller than it is wide.
function resizeLabCamera(camera, width, height) {
  camera.aspect = width / height;
  const halfAngle = THREE.MathUtils.degToRad(44 / 2);
  camera.fov = THREE.MathUtils.radToDeg(2 * Math.atan(Math.tan(halfAngle) / Math.min(1, camera.aspect)));
  camera.updateProjectionMatrix();
}

function makeCpuLabRenderer(el, reason) {
  const panel = document.createElement('div');
  const canvas = document.createElement('canvas');
  const caption = document.createElement('div');
  panel.className = 'ms-cpu-projection';
  panel.dataset.renderer = 'cpu';
  panel.style.cssText = 'position:relative;width:100%;height:100%;background:#061720;touch-action:none';
  canvas.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;pointer-events:none';
  canvas.setAttribute('aria-hidden', 'true');
  caption.style.cssText = 'position:absolute;bottom:8px;left:8px;right:8px;width:fit-content;max-width:calc(100% - 16px);box-sizing:border-box;padding:5px 8px;border-radius:6px;color:#cfe7ea;background:rgba(6,19,29,.88);font:12px/1.45 system-ui,sans-serif;pointer-events:none';
  caption.setAttribute('role', 'status');
  panel.append(canvas, caption);
  const ctx = canvas.getContext('2d', {willReadFrequently: true});
  const cpuStats = {mode: 'cpu', reason, maxFps: 10, draws: 0, primitives: 0};
  const info = {render: {calls: 0}, memory: {geometries: 0, textures: 0}};
  const view = new THREE.Matrix4(), projection = new THREE.Matrix4();
  let width, height, ratio = Math.min(devicePixelRatio || 1, renderBudget.maxPixelRatio);
  let dirty = true, disposed = false, frame = 0, empty = false;

  function updateCaption() {
    const ko = document.documentElement.dataset.msLanguage === 'ko';
    const prefix = reason === 'webgl-unavailable' ? (ko ? 'WebGL 사용 불가 · ' : 'WebGL unavailable · ') : '';
    const value = !ctx
      ? (ko ? '캔버스를 사용할 수 없습니다. 아래 수치와 표를 확인하세요.' : 'Canvas unavailable. See the numerical results and tables.')
      : empty
        ? (ko ? '현재 설정에서 표시할 도형이 없습니다.' : 'No geometry to display for these settings.')
        : prefix + (ko ? 'CPU 투영 · 드래그로 회전 · 휠로 확대/축소' : 'CPU projection · Drag to rotate · Scroll to zoom');
    if (caption.textContent !== value) caption.textContent = value;
  }
  function setSize(w, h) {
    width = Math.max(1, Math.floor(w || 1));
    height = Math.max(1, Math.floor(h || 1));
    const pw = Math.round(width * ratio), ph = Math.round(height * ratio);
    if (canvas.width === pw && canvas.height === ph) return;
    canvas.width = pw;
    canvas.height = ph;
    ctx?.setTransform(ratio, 0, 0, ratio, 0, 0);
    dirty = true;
  }
  function render(scene, camera) {
    if (disposed || !ctx) return;
    camera.updateMatrixWorld(true);
    if (!dirty && view.equals(camera.matrixWorldInverse) && projection.equals(camera.projectionMatrix)) return;
    view.copy(camera.matrixWorldInverse);
    projection.copy(camera.projectionMatrix);
    scene.updateMatrixWorld(true);
    const count = paintLabProjection(ctx, width, height, scene, camera);
    dirty = false;
    empty = count === 0;
    info.render.calls = cpuStats.primitives = count;
    cpuStats.draws++;
    panel.dataset.cpuSample = JSON.stringify(cpuStats);
    updateCaption();
  }
  // registerScene already skips inactive/offscreen views and advances OrbitControls.
  function setAnimationLoop(callback) {
    cancelAnimationFrame(frame);
    if (!ctx || disposed || !callback) return;
    let previous = -Infinity;
    function tick(time) {
      frame = requestAnimationFrame(tick);
      if (time - previous < 1000 / cpuStats.maxFps) return;
      previous = time;
      callback(time);
    }
    frame = requestAnimationFrame(tick);
  }
  document.addEventListener('mathscope:languagechange', updateCaption);
  setSize(el.clientWidth, el.clientHeight);
  updateCaption();
  return {
    isCpuRenderer: !!ctx, isFallback: true, domElement: panel, cpuStats, info,
    setSize, render, setAnimationLoop, setClearColor() {},
    setPixelRatio(value) {
      ratio = Math.min(renderBudget.maxPixelRatio, Math.max(1, Number(value) || 1));
      setSize(width, height);
    },
    invalidate() { dirty = true; },
    dispose() {
      disposed = true;
      setAnimationLoop(null);
      document.removeEventListener('mathscope:languagechange', updateCaption);
    }
  };
}

// Project the same world transforms, camera and colors used by the lab's picker.
// Painter's order approximates depth and transparency without creating a GPU context.
function paintLabProjection(ctx, width, height, scene, camera) {
  const queue = [];
  const viewModel = new THREE.Matrix4(), screen = new THREE.Vector3();
  const color = new THREE.Color(), tint = new THREE.Color();
  const normal = new THREE.Vector3(), edge = new THREE.Vector3();
  const light = new THREE.Vector3(-0.35, 0.65, 0.68).normalize();

  function project(point) {
    screen.copy(point).applyMatrix4(camera.projectionMatrix);
    if (!Number.isFinite(screen.x + screen.y + screen.z) || Math.abs(screen.z) > 1) return null;
    return {x: (screen.x + 1) * width / 2, y: (1 - screen.y) * height / 2, z: screen.z, point};
  }
  scene.traverseVisible(obj => {
    const {geometry, material} = obj;
    const position = geometry?.getAttribute('position');
    if (!position || !material?.visible || material.opacity <= 0) return;
    const alpha = material.transparent ? material.opacity : 1;
    viewModel.multiplyMatrices(camera.matrixWorldInverse, obj.matrixWorld);
    // All spheres in these labs are sample/endpoint markers. Draw one disk per
    // marker instead of sorting hundreds of tiny triangles for every sample.
    if (geometry.type === 'SphereGeometry') {
      const a = project(new THREE.Vector3().setFromMatrixPosition(viewModel));
      if (!a) return;
      const radius = geometry.parameters.radius * viewModel.getMaxScaleOnAxis();
      const pixels = radius * camera.projectionMatrix.elements[5] * height / (-2 * a.point.z);
      queue.push({a, z: a.z, radius: Math.max(2, pixels), style: material.color.getStyle(), alpha});
      return;
    }
    const points = Array.from({length: position.count}, (_, i) =>
      project(new THREE.Vector3().fromBufferAttribute(position, i).applyMatrix4(viewModel)));
    const index = geometry.index;
    const at = i => index ? index.getX(i) : i;
    const count = index ? index.count : points.length;
    const colors = material.vertexColors && geometry.getAttribute('color');
    const size = obj.isMesh ? 3 : obj.isLine ? 2 : 1;
    const step = obj.isLine && !obj.isLineSegments ? 1 : size;
    for (let i = 0; i + size <= count; i += step) {
      const a = points[at(i)], b = size >= 2 && points[at(i+1)], c = size === 3 && points[at(i+2)];
      if (!a || (size >= 2 && !b) || (size === 3 && !c)) continue;
      color.copy(material.color);
      if (colors) {
        tint.setRGB(0, 0, 0);
        for (let j = 0; j < size; j++) tint.add(color.fromBufferAttribute(colors, at(i+j)));
        color.copy(tint).multiplyScalar(1 / size).multiply(material.color);
      }
      if (c && material.isMeshStandardMaterial) {
        normal.subVectors(b.point, a.point).cross(edge.subVectors(c.point, a.point)).normalize();
        if (normal.dot(a.point) > 0) normal.negate();
        color.multiplyScalar(0.40 + 0.60 * Math.max(0, normal.dot(light)));
      }
      // A grid line can span the whole scene. Its midpoint alone would make
      // it paint over data that sits above the grid.
      const z = obj.type === 'GridHelper' ? 2 : c ? (a.z + b.z + c.z) / 3 : b ? (a.z + b.z) / 2 : a.z;
      queue.push({a, b, c, z, style: color.getStyle(), alpha, dashed: material.isLineDashedMaterial,
        thin: obj.isLineSegments, radius: 2});
    }
  });

  queue.sort((a, b) => b.z - a.z);
  ctx.fillStyle = '#061720';
  ctx.fillRect(0, 0, width, height);
  ctx.lineJoin = 'round';
  for (const {a, b, c, alpha, style, radius, dashed, thin} of queue) {
    ctx.globalAlpha = alpha;
    ctx.beginPath();
    if (!b) {
      ctx.arc(a.x, a.y, radius, 0, 2 * Math.PI);
      ctx.fillStyle = style;
      ctx.fill();
      continue;
    }
    ctx.moveTo(a.x, a.y);
    ctx.lineTo(b.x, b.y);
    ctx.strokeStyle = style;
    if (c) {
      ctx.lineTo(c.x, c.y);
      ctx.closePath();
      ctx.fillStyle = style;
      ctx.fill();
      ctx.lineWidth = 0.55;
    } else {
      ctx.lineWidth = thin ? 0.8 : 1.75;
      if (dashed) ctx.setLineDash([5, 4]);
    }
    ctx.stroke();
    if (dashed) ctx.setLineDash([]);
  }
  ctx.globalAlpha = 1;
  return queue.length;
}
