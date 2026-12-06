// Motore 3D del corpo umano. Si compila in ../motore3d.js con:
//   npx esbuild src/motore.js --bundle --minify --format=iife --outfile=motore3d.js
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';

const COLORI_ZONA = {
  aorta: '#c3242c', venecave: '#3d5fbf', vasi: '#a5323b', cuore: '#b3262d',
  fegato: '#7c3324', milza: '#6e2c40', reni: '#8f3d2c', polmoni: '#e7a2ab',
  cervello: '#e7b7b2', cervelletto: '#d99f9a', tronco: '#dcaaa0', midollo: '#f0d8a8',
  denti: '#f8f6ec', occhio: '#f4f2ec', orecchio: '#e8b89a', cistifellea: '#4f8a3f',
  pancreas: '#e7c38c', stomaco: '#d9907c', esofago: '#d48a7c', tenue: '#e2a385',
  crasso: '#c98b6c', retto: '#b9766a', vescica: '#d9a24f', genitali: '#c7826e',
  surreni: '#d9a33a', timo: '#a98bd8', ipofisi: '#8a6bd1', trachea: '#e9d3c6',
  laringe: '#e9d3c6', diaframma: '#b04a40', pelle: '#e2b49a',
};

export function avvia(canvas, { url, sistemiDi, coloriSistema, visibili, onSelect, onProgress, onPronto }) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  const scena = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(35, 1, 0.01, 50);
  scena.add(camera);
  scena.add(new THREE.HemisphereLight(0xffffff, 0x445566, 1.4));
  const luce = new THREE.DirectionalLight(0xffffff, 1.6);
  luce.position.set(0.5, 1, 1);
  camera.add(luce);

  const controlli = new OrbitControls(camera, canvas);
  controlli.enableDamping = true;
  controlli.dampingFactor = 0.08;
  controlli.minDistance = 0.12;
  controlli.maxDistance = 5;

  const parti = {};            // id zona -> mesh
  const sistemaVisibile = { ...visibili };
  let selezionata = null, isolata = null, centro = new THREE.Vector3(), altezza = 1.7;
  let animazione = null, spazio = 0;

  function ridimensiona() {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    if (spazio) camera.setViewOffset(w, h, 0, h * spazio / 2, w, h); else camera.clearViewOffset();
    camera.updateProjectionMatrix();
  }
  new ResizeObserver(ridimensiona).observe(canvas);

  const loader = new GLTFLoader();
  loader.setMeshoptDecoder(MeshoptDecoder);
  loader.load(url, (gltf) => {
    gltf.scene.traverse((o) => {
      if (!o.isMesh) return;
      const id = o.name || o.parent?.name;
      const s = sistemiDi[id];
      o.geometry.computeVertexNormals();
      const pelle = id === 'pelle';
      o.material = new THREE.MeshStandardMaterial({
        color: COLORI_ZONA[id] || coloriSistema[s] || '#cccccc',
        roughness: pelle ? 0.7 : 0.55, metalness: 0,
        transparent: pelle, opacity: pelle ? 0.35 : 1, depthWrite: !pelle,
      });
      if (pelle) o.renderOrder = 10;
      o.material.userData.base = { transparent: pelle, opacity: pelle ? 0.35 : 1, depthWrite: !pelle };
      o.userData = { id, sistema: s };
      parti[id] = o;
    });
    scena.add(gltf.scene);
    const box = new THREE.Box3().setFromObject(gltf.scene);
    box.getCenter(centro);
    altezza = box.max.y - box.min.y;
    aggiornaVisibili();
    vista('davanti', false);
    onPronto && onPronto(Object.keys(parti));
  }, (e) => { if (e.total) onProgress && onProgress(e.loaded / e.total); });

  function aggiornaVisibili() {
    for (const [id, m] of Object.entries(parti)) {
      m.visible = isolata ? id === isolata : !!sistemaVisibile[m.userData.sistema];
    }
  }

  // Vola dolcemente verso un punto
  function vola(target, posizione, animato = true) {
    if (!animato) { controlli.target.copy(target); camera.position.copy(posizione); return; }
    animazione = { t0: performance.now(), d: 700,
      ta: controlli.target.clone(), tb: target.clone(),
      pa: camera.position.clone(), pb: posizione.clone() };
  }

  function vista(dove, animato = true) {
    const dist = altezza * 1.25 / Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)) / 2 * (camera.aspect < 0.7 ? 1.25 : 1);
    const dir = { davanti: [0, 0, 1], dietro: [0, 0, -1], lato: [1, 0, 0] }[dove] || [0, 0, 1];
    const pos = centro.clone().add(new THREE.Vector3(...dir).multiplyScalar(dist));
    vola(centro.clone(), pos, animato);
  }

  function inquadra(id) {
    const m = parti[id]; if (!m) return;
    const box = new THREE.Box3().setFromObject(m);
    const c = box.getCenter(new THREE.Vector3());
    const r = box.getSize(new THREE.Vector3()).length() / 2;
    const dist = Math.max(0.35, r * 4 / Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)) / 2);
    const dir = camera.position.clone().sub(controlli.target).normalize();
    vola(c, c.clone().add(dir.multiplyScalar(dist)));
  }

  // Quando una parte è scelta, le altre diventano trasparenti per vederla anche se è interna
  function fantasmi(attivi) {
    for (const [id, m] of Object.entries(parti)) {
      const mat = m.material, b = mat.userData.base;
      const fantasma = attivi && id !== selezionata;
      mat.transparent = fantasma || b.transparent;
      mat.opacity = fantasma ? (id === 'pelle' ? 0.06 : 0.14) : b.opacity;
      mat.depthWrite = fantasma ? false : b.depthWrite;
      m.renderOrder = fantasma ? 5 : (id === 'pelle' ? 10 : 0);
      mat.needsUpdate = true;
    }
  }

  function seleziona(id, avvisa = true) {
    if (selezionata) parti[selezionata]?.material.emissive.set(0x000000);
    selezionata = id && parti[id] ? id : null;
    fantasmi(!!selezionata);
    if (selezionata) {
      const m = parti[selezionata];
      m.material.emissive.set(0xffb000);
      m.material.emissiveIntensity = 0.3;
      if (!m.visible) { sistemaVisibile[m.userData.sistema] = true; aggiornaVisibili(); }
    }
    if (avvisa) onSelect && onSelect(selezionata);
  }

  // Tocco: distingue il tocco dal trascinamento
  const ray = new THREE.Raycaster();
  let giu = null;
  canvas.addEventListener('pointerdown', (e) => { giu = { x: e.clientX, y: e.clientY, t: performance.now() }; animazione = null; });
  canvas.addEventListener('pointerup', (e) => {
    if (!giu) return;
    const mosso = Math.hypot(e.clientX - giu.x, e.clientY - giu.y);
    const tempo = performance.now() - giu.t;
    giu = null;
    if (mosso > 8 || tempo > 600) return;
    const r = canvas.getBoundingClientRect();
    ray.setFromCamera(new THREE.Vector2(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1), camera);
    const altriVisibili = Object.values(parti).some((m) => m.visible && m.userData.id !== 'pelle');
    const bersagli = Object.values(parti).filter((m) => m.visible && !(altriVisibili && m.userData.id === 'pelle'));
    const hit = ray.intersectObjects(bersagli, false)[0];
    seleziona(hit ? hit.object.userData.id : null);
  });

  renderer.setAnimationLoop(() => {
    if (animazione) {
      let k = Math.min(1, (performance.now() - animazione.t0) / animazione.d);
      k = 1 - Math.pow(1 - k, 3);
      controlli.target.lerpVectors(animazione.ta, animazione.tb, k);
      camera.position.lerpVectors(animazione.pa, animazione.pb, k);
      if (k >= 1) animazione = null;
    }
    controlli.update();
    renderer.render(scena, camera);
  });

  return {
    vista, seleziona, inquadra,
    // parte bassa dello schermo coperta (0-1): il corpo si sposta più in alto
    spazioSotto(f) { spazio = f; ridimensiona(); },
    mostraSistema(s, si) { sistemaVisibile[s] = si; aggiornaVisibili(); },
    isola(id) { isolata = id || null; aggiornaVisibili(); if (id) inquadra(id); },
    get selezionata() { return selezionata; },
    get isolata() { return isolata; },
  };
}

window.Corpo3D = { avvia };
