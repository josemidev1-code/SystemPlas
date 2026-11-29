// Visor de producto: no se importa Three.js ni se solicita el GLB hasta pulsar «Ver en 3D».
// Se usa un único contexto por apertura y se libera al cerrar.
for (const widget of document.querySelectorAll('[data-product3d]')) {
  const dialog = widget.querySelector('[data-product3d-dialog]');
  const open = widget.querySelector('[data-product3d-open]');
  const close = widget.querySelector('[data-product3d-close]');
  const stage = widget.querySelector('[data-product3d-stage]');
  const status = widget.querySelector('[data-product3d-status]');
  const inline = widget.querySelector('[data-product3d-inline]');
  const reset = widget.querySelector('[data-product3d-reset]');
  let session = null;

  function setState(state, message = '') {
    stage.dataset.state = state;
    stage.setAttribute('aria-busy', String(state === 'loading'));
    status.textContent = message;
    reset.disabled = state !== 'ready';
  }

  function disposeModel(model) {
    const geometries = new Set(), materials = new Set(), textures = new Set();
    model?.traverse(o => {
      if (o.geometry) geometries.add(o.geometry);
      for (const m of Array.isArray(o.material) ? o.material : o.material ? [o.material] : []) {
        materials.add(m);
        for (const value of Object.values(m)) if (value?.isTexture) textures.add(value);
      }
    });
    for (const tx of textures) { tx.dispose(); tx.image?.close?.(); }
    for (const m of materials) m.dispose();
    for (const geo of geometries) geo.dispose();
  }

  function destroy(s) {
    if (!s || s.disposed) return;
    s.disposed = true;
    s.abort.abort();
    if (s.frame) cancelAnimationFrame(s.frame);
    s.observer?.disconnect();
    s.controls?.dispose();
    disposeModel(s.model);
    s.environment?.dispose();
    if (s.renderer) {
      const canvas = s.renderer.domElement;
      canvas.removeEventListener('webglcontextlost', s.onLost);
      s.renderer.dispose();
      s.renderer.forceContextLoss();
      canvas.remove();
    }
  }

  function error(s) {
    if (session !== s || s.disposed) return;
    destroy(s);
    setState('fallback', 'El 3D no está disponible en este dispositivo. Puede seguir viendo la fotografía y consultar la ficha.');
  }

  async function launch(s) {
    const active = () => session === s && dialog.open && !s.disposed;
    try {
      // La comprobación de WebGL se hace antes de descargar bibliotecas o modelos.
      const canvas = document.createElement('canvas');
      const gl = canvas.getContext('webgl2');
      if (!gl) { error(s); return; }
      gl.getExtension('WEBGL_lose_context')?.loseContext();
      const [THREE, { GLTFLoader }, { OrbitControls }, { RoomEnvironment }, { MeshoptDecoder }] = await Promise.all([
        import('three'), import('three/addons/loaders/GLTFLoader.js'),
        import('three/addons/controls/OrbitControls.js'), import('three/addons/environments/RoomEnvironment.js'),
        import('three/addons/libs/meshopt_decoder.module.js'),
      ]);
      if (!active()) return;
      const lightDevice = matchMedia('(pointer: coarse)').matches || (navigator.deviceMemory || 8) <= 4;
      s.renderer = new THREE.WebGLRenderer({ antialias: !lightDevice, powerPreference: 'low-power' });
      s.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, lightDevice ? 1 : 1.5));
      s.renderer.outputColorSpace = THREE.SRGBColorSpace;
      s.renderer.toneMapping = THREE.ACESFilmicToneMapping;
      s.renderer.toneMappingExposure = 1.05;
      const scene = new THREE.Scene();
      scene.background = new THREE.Color(0xf1f4f3);
      const pmrem = new THREE.PMREMGenerator(s.renderer);
      const room = new RoomEnvironment();
      try { s.environment = pmrem.fromScene(room, 0.04); scene.environment = s.environment.texture; }
      finally { room.dispose(); pmrem.dispose(); }
      const key = new THREE.DirectionalLight(0xffffff, 2);
      key.position.set(3, 4, 5);
      scene.add(key, new THREE.HemisphereLight(0xffffff, 0x899b9b, 1.2));
      const camera = new THREE.PerspectiveCamera(34, 1, 0.01, 100);
      const renderCanvas = s.renderer.domElement;
      renderCanvas.className = 'product3d__canvas';
      renderCanvas.setAttribute('role', 'img');
      renderCanvas.setAttribute('aria-label', 'Modelo 3D interactivo del accesorio');
      s.onLost = event => { event.preventDefault(); error(s); };
      renderCanvas.addEventListener('webglcontextlost', s.onLost);
      stage.append(renderCanvas);

      const response = await fetch(widget.dataset.model, { signal: s.abort.signal });
      if (!response.ok) throw new Error('No se pudo descargar el modelo');
      const buffer = await response.arrayBuffer();
      if (!active()) return;
      const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
      const gltf = await loader.parseAsync(buffer, new URL(widget.dataset.model, location.href).href);
      if (!active()) { disposeModel(gltf.scene); return; }
      s.model = gltf.scene;
      // Centrar y enmarcar el modelo en la vista individual, no alterar sus datos de montaje.
      const bounds = new THREE.Box3().setFromObject(s.model);
      const sphere = bounds.getBoundingSphere(new THREE.Sphere());
      if (!Number.isFinite(sphere.radius) || sphere.radius <= 0) throw new Error('Modelo vacío');
      s.model.position.sub(sphere.center);
      scene.add(s.model);
      const viewDir = new THREE.Vector3(...JSON.parse(widget.dataset.direction)).normalize();
      s.controls = new OrbitControls(camera, renderCanvas);
      s.controls.target.set(0, 0, 0);
      s.controls.minDistance = sphere.radius * 0.6;
      s.controls.maxDistance = sphere.radius * 10;
      s.controls.enableDamping = false;
      s.controls.enablePan = false;
      s.controls.zoomSpeed = 0.8;
      camera.near = Math.max(0.0001, sphere.radius * 0.01);
      camera.far = sphere.radius * 30;
      const draw = () => {
        if (!active() || s.frame) return;
        s.frame = requestAnimationFrame(() => { s.frame = 0; if (active()) s.renderer.render(scene, camera); });
      };
      function fit() {
        const fov = THREE.MathUtils.degToRad(camera.fov) / 2;
        const horizontal = Math.atan(Math.tan(fov) * camera.aspect);
        const distance = sphere.radius / Math.sin(Math.min(fov, horizontal)) * 1.12;
        camera.position.copy(viewDir).multiplyScalar(distance);
        s.controls.target.set(0, 0, 0);
        camera.updateProjectionMatrix();
        s.controls.update();
        draw();
      }
      let previousAspect = 0;
      function resize() {
        if (!active()) return;
        const w = stage.clientWidth, h = stage.clientHeight;
        if (!w || !h) return;
        s.renderer.setSize(w, h, false);
        camera.aspect = w / h;
        camera.updateProjectionMatrix();
        // En orientación vertical, encuadrar de nuevo si cambia mucho el formato.
        if (!previousAspect || Math.abs(previousAspect - camera.aspect) > 0.25) fit();
        previousAspect = camera.aspect;
        draw();
      }
      s.controls.addEventListener('change', draw);
      s.fit = fit;
      s.observer = new ResizeObserver(resize);
      s.observer.observe(stage);
      resize();
      setState('ready');
      draw();
    } catch (e) {
      if (active()) { console.warn('Visor de producto 3D:', e); error(s); }
    }
  }

  let opener = open;
  function openViewer(from) {
    if (dialog.open) return;
    opener = from || open;
    if (typeof dialog.showModal !== 'function') {
      inline.hidden = false;
      inline.textContent = 'Este navegador no admite el visor 3D. La fotografía y la ficha están disponibles.';
      return;
    }
    dialog.showModal();
    close.focus();
    const s = { abort: new AbortController(), frame: 0 };
    session = s;
    setState('loading', 'Cargando modelo 3D…');
    launch(s);
  }
  open.addEventListener('click', () => openViewer(open));
  // Accesos secundarios: el botón sobre la foto principal y el enlace «#ver-3d» desde la máquina interactiva
  for (const b of document.querySelectorAll('[data-product3d-open-ext]')) b.addEventListener('click', () => openViewer(b));
  if (location.hash === '#ver-3d') openViewer(open);
  close.addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => {
    if (event.target === dialog) {
      const r = dialog.getBoundingClientRect();
      if (event.clientX < r.left || event.clientX > r.right || event.clientY < r.top || event.clientY > r.bottom) dialog.close();
    }
  });
  dialog.addEventListener('close', () => {
    destroy(session);
    session = null;
    setState('idle');
    opener.focus({ preventScroll: true });
    if (location.hash === '#ver-3d') history.replaceState(null, '', location.pathname + location.search);
  });
  reset.addEventListener('click', () => session?.fit?.());
}
