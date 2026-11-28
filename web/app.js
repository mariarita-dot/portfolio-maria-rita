import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";

// se a página for reinjetada (ex.: atualização ao vivo do visualizador), recarrega do zero
if (window.__ROOM_BOOTED__) location.reload();
window.__ROOM_BOOTED__ = true;
const P = window.PORTFOLIO;
const $ = (s) => document.querySelector(s);
const STR = {
  pt: { portfolio: "Portfólio", tipRotate: "🖱️ arraste: girar", tipPan: "🖱️ botão direito / 2 dedos: mover", tipZoom: "🔍 roda: zoom",
    tipPC: "💻 clique no computador", callout: "clique aqui!", opening: "abrindo o PC…", loading: "carregando quarto…", loadError: "erro ao carregar o modelo",
    start: "iniciar", room: "↩ quarto", off: "⏻ Desligar", welcome: "bem-vindo", screenHint: "clique para abrir",
    smDocs: "📂 Meus documentos", smModels: "🧊 Modelos 3D", smExp: "💼 Experiência", smSkills: "⚙️ Habilidades", smContact: "🌐 Contato", smPortfolio: "✨ Portfólio completo",
    wAbout: "Sobre mim", wModels: "Modelos 3D", wExp: "Experiência", wProjects: "Projetos", wSkills: "Habilidades", wContact: "Contato",
    wResume: "Currículo.pdf", wCats: "Gatos.jpg", wTrash: "Lixeira",
    menu: "<span><u>A</u>rquivo</span><span><u>E</u>ditar</span><span><u>E</u>xibir</span><span>Aj<u>u</u>da</span>",
    offCode: "Fora do código", education: "Formação", languages: "Idiomas", talk: "Vamos conversar! Me chama por aqui:",
    resumeTxt: "Meu currículo completo em PDF:", openResume: "Abrir currículo",
    modelsNote: "Modelos feitos por mim no Blender. Para girar em 3D, veja no", 
    catsTxt: "4 gerentes de projeto:<br>3 frajolas e 1 siamesa.<br><small style='color:#666'>Todos aprovam pull requests deitando no teclado.</small>",
    trashTxt: "A lixeira está vazia.<br><small style='color:#666'>(os bugs já foram corrigidos 😎)</small>" },
  en: { portfolio: "Portfolio", tipRotate: "🖱️ drag: rotate", tipPan: "🖱️ right button / 2 fingers: pan", tipZoom: "🔍 wheel: zoom",
    tipPC: "💻 click the computer", callout: "click me!", opening: "opening the PC…", loading: "loading room…", loadError: "could not load the model",
    start: "start", room: "↩ room", off: "⏻ Turn off", welcome: "welcome", screenHint: "click to open",
    smDocs: "📂 My documents", smModels: "🧊 3D models", smExp: "💼 Experience", smSkills: "⚙️ Skills", smContact: "🌐 Contact", smPortfolio: "✨ Full portfolio",
    wAbout: "About me", wModels: "3D models", wExp: "Experience", wProjects: "Projects", wSkills: "Skills", wContact: "Contact",
    wResume: "Resume.pdf", wCats: "Cats.jpg", wTrash: "Recycle Bin",
    menu: "<span><u>F</u>ile</span><span><u>E</u>dit</span><span><u>V</u>iew</span><span><u>H</u>elp</span>",
    offCode: "Away from code", education: "Education", languages: "Languages", talk: "Let's talk! Reach me here:",
    resumeTxt: "My full resume as a PDF:", openResume: "Open resume",
    modelsNote: "Models I made in Blender. To spin them in 3D, see the",
    catsTxt: "4 project managers:<br>3 tuxedo cats and 1 Siamese.<br><small style='color:#666'>They approve pull requests by lying on the keyboard.</small>",
    trashTxt: "The Recycle Bin is empty.<br><small style='color:#666'>(all bugs already fixed 😎)</small>" },
};
const T = (k) => STR[I18N.lang][k] ?? STR.pt[k] ?? k;

// ------------------------------------------------------------------ cena
const canvas = $("#scene");
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x121118);

const camera = new THREE.PerspectiveCamera(32, innerWidth / innerHeight, 0.05, 100);
const HOME_TARGET = new THREE.Vector3(2.4, 0.9, -2.5);
const HOME_OFFSET = new THREE.Vector3(8.5, 7.2, 8.5);
camera.position.copy(HOME_TARGET).add(HOME_OFFSET);

const controls = new OrbitControls(camera, canvas);
controls.target.copy(HOME_TARGET);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 4;
controls.maxDistance = 20;
controls.minPolarAngle = 0.25;
controls.maxPolarAngle = 1.38;
controls.minAzimuthAngle = -0.05;
controls.maxAzimuthAngle = Math.PI / 2 + 0.05;
controls.screenSpacePanning = true;
const PAN_MIN = new THREE.Vector3(0, 0, -5), PAN_MAX = new THREE.Vector3(5, 2.5, 0);
controls.addEventListener("change", () => controls.target.clamp(PAN_MIN, PAN_MAX));

function fitHome() { // afasta a câmera em telas estreitas
  const k = Math.max(1, 1.25 / (innerWidth / innerHeight));
  return HOME_OFFSET.clone().multiplyScalar(Math.min(k, 1.9));
}
camera.position.copy(HOME_TARGET).add(fitHome());

// luzes (Blender: x,y,z  ->  three: x,z,-y)
scene.add(new THREE.HemisphereLight(0xe2ddff, 0x2a2233, 1.25));
const pt = (c, i, x, y, z, d = 0) => { const l = new THREE.PointLight(c, i, d, 2); l.position.set(x, y, z); scene.add(l); return l; };
pt(0xc9a0ff, 4, 2.0, 2.4, -1.5);
pt(0x9dffb5, 2.5, 4.2, 2.4, -4.1);
pt(0x8fb0ff, 1.8, 0.6, 1.7, -3.2);
pt(0xff4fd8, 1.2, 0.3, 0.9, -2.2);
pt(0xbfd8ff, 0.8, 3.95, 1.1, -4.1);
const sun = new THREE.DirectionalLight(0xfff4e8, 1.7);
sun.position.set(8, 10, 5);
sun.target.position.copy(HOME_TARGET);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5, near: 1, far: 30 });
sun.shadow.bias = -0.0005;
scene.add(sun, sun.target);

// pós-processamento (brilho neon)
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(innerWidth, innerHeight), 0.28, 0.4, 0.95);
composer.addPass(bloom);
composer.addPass(new OutputPass());

// ------------------------------------------------------------------ modelo
const COMPUTER_PARTS = ["CRT_Screen", "CRT_Body", "CRT_Bezel", "CRT_Back", "PC_Case", "PC_Drive", "Keyboard", "Mouse"];
const hoverables = [];
let screenMesh = null;

const manager = new THREE.LoadingManager();
manager.onProgress = (_u, a, b) => ($("#loader-fill").style.width = `${(a / b) * 100}%`);
const MODEL_URL = window.MODEL_URL || "assets/room.glb";
function onModel(gltf) {
  const room = gltf.scene;
  room.traverse((o) => {
    if (!o.isMesh) return;
    const isLed = o.name.startsWith("LED_") || (o.material && o.material.emissiveIntensity > 2);
    o.castShadow = !isLed && !o.name.startsWith("Poster");
    o.receiveShadow = true;
    if (COMPUTER_PARTS.some((n) => o.name.startsWith(n))) hoverables.push(o);
    if (o.name === "CRT_Screen") screenMesh = o;
  });
  scene.add(room);
  if (screenMesh) paintScreen(screenMesh);
  $("#loader").classList.add("done");
}
function onModelError(err) { $(".loader-title").textContent = T("loadError"); console.error(err); }
const loader = new GLTFLoader(manager);
if (MODEL_URL.endsWith(".b64.txt")) {
  // variante usada na prévia hospedada: o .glb vai como texto base64
  fetch(MODEL_URL).then((r) => r.text()).then((t) => {
    const bin = atob(t.trim()), buf = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) buf[i] = bin.charCodeAt(i);
    loader.parse(buf.buffer, "", onModel, onModelError);
  }).catch(onModelError);
} else {
  loader.load(MODEL_URL, onModel, (e) => e.total && ($("#loader-fill").style.width = `${(e.loaded / e.total) * 100}%`), onModelError);
}

// tela do CRT: mini-desktop desenhado em canvas
function paintScreen(mesh) {
  const c = document.createElement("canvas");
  c.width = 512; c.height = 400;
  const g = c.getContext("2d");
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.flipY = false; // UVs do glTF já vêm invertidas
  mesh.material = new THREE.MeshBasicMaterial({ map: tex, color: 0xdddddd, toneMapped: false });
  const img = new Image();
  img.onload = () => {
    g.drawImage(img, 0, 0, c.width, c.height);
    const tb = g.createLinearGradient(0, 368, 0, 400);
    tb.addColorStop(0, "#3168d5"); tb.addColorStop(1, "#1941a5");
    g.fillStyle = tb; g.fillRect(0, 368, 512, 32);
    g.fillStyle = "#3c9a3c"; g.beginPath(); g.roundRect(0, 368, 96, 32, [0, 12, 12, 0]); g.fill();
    g.fillStyle = "#fff"; g.font = "italic bold 18px Tahoma, sans-serif"; g.fillText(T("start"), 22, 391);
    g.font = "34px sans-serif";
    ["👤", "📁", "⚙️", "✉️"].forEach((e, i) => g.fillText(e, 18, 52 + i * 72));
    g.fillStyle = "rgba(0,0,0,.45)"; g.fillRect(140, 150, 232, 56);
    g.fillStyle = "#fff"; g.font = "bold 20px Tahoma, sans-serif"; g.textAlign = "center";
    g.fillText(P.nome, 256, 175); g.font = "14px Tahoma, sans-serif"; g.fillText(T("screenHint"), 256, 196);
    tex.needsUpdate = true;
  };
  img.src = "assets/wallpaper_xp.png";
}

// ------------------------------------------------------------------ hover no computador
const ray = new THREE.Raycaster();
const mouse = new THREE.Vector2();
const tag = $("#hover-tag");
let state = "room"; // room | zooming | desktop | leaving
let dwell = null, pointerDown = false, hovering = false;
const DWELL_MS = 700;

canvas.addEventListener("pointerdown", () => (pointerDown = true));
addEventListener("pointerup", () => (pointerDown = false));
canvas.addEventListener("pointermove", (e) => {
  if (state !== "room") return;
  mouse.set((e.clientX / innerWidth) * 2 - 1, -(e.clientY / innerHeight) * 2 + 1);
  ray.setFromCamera(mouse, camera);
  const hit = !pointerDown && ray.intersectObjects(hoverables, false).length > 0;
  tag.style.left = e.clientX + "px"; tag.style.top = e.clientY + "px";
  if (hit && !hovering) startHover();
  if (!hit && hovering) stopHover();
});
canvas.addEventListener("click", (e) => {
  if (state !== "room") return;
  mouse.set((e.clientX / innerWidth) * 2 - 1, -(e.clientY / innerHeight) * 2 + 1);
  ray.setFromCamera(mouse, camera);
  if (ray.intersectObjects(hoverables, false).length) { stopHover(); openComputer(); }
});

function startHover() {
  hovering = true;
  canvas.style.cursor = "pointer";
  tag.innerHTML = `${T("opening")}<i></i>`;
  tag.classList.add("on");
  const bar = tag.querySelector("i");
  bar.animate([{ width: "0%" }, { width: "100%" }], { duration: DWELL_MS, fill: "forwards" });
  dwell = setTimeout(() => { stopHover(); openComputer(); }, DWELL_MS);
}
function stopHover() {
  hovering = false;
  canvas.style.cursor = "";
  tag.classList.remove("on");
  clearTimeout(dwell);
}

// ------------------------------------------------------------------ animação de câmera
let tween = null;
const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
function flyTo(pos, target, ms, done) {
  tween = { p0: camera.position.clone(), t0: controls.target.clone(), p1: pos, t1: target, start: performance.now(), ms, done };
}
function stepTween(now) {
  if (!tween) return;
  const k = Math.min(1, (now - tween.start) / tween.ms), e = ease(k);
  camera.position.lerpVectors(tween.p0, tween.p1, e);
  controls.target.lerpVectors(tween.t0, tween.t1, e);
  camera.lookAt(controls.target);
  if (k >= 1) { const d = tween.done; tween = null; d && d(); }
}

let saved = null;
function openComputer() {
  if (state !== "room" || !screenMesh) return;
  state = "zooming";
  controls.enabled = false;
  saved = { pos: camera.position.clone(), target: controls.target.clone() };
  const box = new THREE.Box3().setFromObject(screenMesh);
  const center = box.getCenter(new THREE.Vector3());
  const size = box.getSize(new THREE.Vector3());
  const normal = new THREE.Vector3().fromBufferAttribute(screenMesh.geometry.attributes.normal, 0)
    .applyMatrix3(new THREE.Matrix3().getNormalMatrix(screenMesh.matrixWorld)).normalize();
  const half = THREE.MathUtils.degToRad(camera.fov / 2);
  const w = Math.max(size.x, size.z), h = size.y;
  const dist = Math.min(h / 2 / Math.tan(half), w / 2 / (Math.tan(half) * camera.aspect)) * 0.98;
  flyTo(center.clone().addScaledVector(normal, dist), center, 1400, showDesktop);
}
function closeComputer() {
  if (state !== "desktop") return;
  state = "leaving";
  hideDesktop();
  flyTo(saved.pos, saved.target, 1200, () => { controls.enabled = true; state = "room"; });
}

// ------------------------------------------------------------------ loop
addEventListener("resize", () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
  composer.setSize(innerWidth, innerHeight);
});
// balão "clique aqui" que segue o computador + brilho pulsante no monitor
const callout = $("#pc-callout");
const calloutPos = new THREE.Vector3();
let crtBody = null;
callout.addEventListener("click", () => { stopHover(); openComputer(); });
$("#hud-open").addEventListener("click", () => { stopHover(); openComputer(); });
function updateCallout(now) {
  if (!screenMesh) return;
  if (!crtBody) {
    crtBody = scene.getObjectByName("CRT_Body");
    if (crtBody) { crtBody.material = crtBody.material.clone(); crtBody.material.emissive = new THREE.Color(0x7dffb0); }
  }
  const show = state === "room";
  callout.hidden = !show;
  if (crtBody) crtBody.material.emissiveIntensity = show ? (hovering ? 0.35 : 0.08 + 0.1 * (0.5 + 0.5 * Math.sin(now / 350))) : 0;
  if (!show) return;
  new THREE.Box3().setFromObject(crtBody || screenMesh).getCenter(calloutPos);
  calloutPos.y += 0.42;
  calloutPos.project(camera);
  callout.style.left = ((calloutPos.x + 1) / 2) * innerWidth + "px";
  callout.style.top = ((1 - calloutPos.y) / 2) * innerHeight + "px";
}
let loopErrors = 0;
renderer.setAnimationLoop((now) => {
  if (state === "desktop") return; // pausa o 3D enquanto o desktop está aberto
  try {
    stepTween(now);
    if (!tween) controls.update();
    updateCallout(now);
    composer.render();
  } catch (err) {
    if (loopErrors++ < 3) console.error("render", err);
    try { renderer.render(scene, camera); } catch (e) {} // sem pós-processamento
  }
});
canvas.addEventListener("webglcontextlost", (e) => { e.preventDefault(); setTimeout(() => location.reload(), 500); });

// ================================================================== DESKTOP estilo XP
const xp = $("#xp"), winLayer = $("#xp-windows"), tasks = $("#xp-tasks");
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const t = (x) => I18N.t(x);
const avatarHTML = () => (P.avatar ? `<img src="${esc(P.avatar)}" alt="">` : "🧑‍💻");
const tags = (arr) => (arr || []).map((x) => `<span class="tag">${esc(t(x))}</span>`).join("");
const expCards = () => P.experiencia.map((x) => `<div class="proj"><b>💼 ${esc(t(x.cargo))}</b><div class="sub">${esc(x.empresa)} · ${esc(t(x.periodo))}</div>
  <p>${esc(t(x.descricao))}</p>${tags(x.tags)}</div>`).join("");

const APPS = {
  about: { icon: "👤", title: () => T("wAbout"), w: 480, body: () => `
    <div class="about"><div class="avatar">${avatarHTML()}</div><div>
      <h2>${esc(P.nome)}</h2><div class="sub">${esc(t(P.cargo))}</div>
      ${t(P.bio).map((p) => `<p>${esc(p)}</p>`).join("")}
    </div></div>
    <h2 style="margin-top:10px">${T("offCode")}</h2><p>${t(P.hobbies).map(esc).join(" &nbsp;·&nbsp; ")}</p>
    <h2>${T("education")}</h2>
    <ul>${P.formacao.map((f) => `<li><b>${esc(t(f.curso))}</b> · ${esc(f.instituicao)} <span style="color:#666">(${esc(f.periodo)})</span></li>`).join("")}</ul>
    <h2>${T("languages")}</h2><p>${t(P.idiomas).map(esc).join(" · ")}</p>` },
  models: { icon: "🧊", title: () => T("wModels"), w: 620, body: () => `
    <div class="model-grid">${P.modelos.map((m) => `<figure class="model"><img src="${esc(m.imagem)}" alt="${esc(t(m.titulo))}" loading="lazy">
      <figcaption><b>${esc(t(m.titulo))}</b><br>${esc(t(m.descricao))}<br>${tags(m.tags)}</figcaption></figure>`).join("")}</div>
    <div class="note">${T("modelsNote")} <a href="portfolio.html#modelos">${T("portfolio")} →</a></div>` },
  experience: { icon: "💼", title: () => T("wExp"), w: 600, body: () => `<div class="proj-grid">${expCards()}</div>` },
  projects: { icon: "📁", title: () => T("wProjects"), w: 560, body: () => `
    <div class="proj-grid">${P.projetos.map((p) => `<div class="proj"><b>📄 ${esc(t(p.titulo))}</b><p>${esc(t(p.descricao))}</p>
      ${tags(p.tags)}<br><a href="${esc(p.link)}" target="_blank" rel="noopener">GitHub ↗</a></div>`).join("")}</div>` },
  skills: { icon: "⚙️", title: () => T("wSkills"), w: 440, body: () => Object.entries(P.habilidades).map(([g, list]) =>
    `<h2 style="font-size:14px;margin:8px 0 4px">${esc(t(g))}</h2><div class="skill-grid">${list.map((s) => `<div class="skill-chip">✔ ${esc(t(s))}</div>`).join("")}</div>`).join("") },
  contact: { icon: "✉️", title: () => T("wContact"), w: 400, body: () => {
    const c = P.contato, rows = [];
    if (c.email) rows.push(`📧 <a href="mailto:${esc(c.email)}">${esc(c.email)}</a>`);
    if (c.telefone) rows.push(`📱 ${esc(c.telefone)}`);
    if (c.linkedin) rows.push(`💼 <a href="${esc(c.linkedin)}" target="_blank" rel="noopener">LinkedIn</a>`);
    if (c.github) rows.push(`🐙 <a href="${esc(c.github)}" target="_blank" rel="noopener">GitHub</a>`);
    return `<p>${T("talk")}</p><ul class="contact-list">${rows.map((r) => `<li>${r}</li>`).join("")}</ul>`;
  } },
  resume: { icon: "📄", title: () => T("wResume"), w: 360, body: () =>
    `<p>${T("resumeTxt")}</p><a class="xp-btn" href="${esc(t(P.curriculo))}" target="_blank" rel="noopener">📄 ${T("openResume")}</a>` },
  trash: { icon: "🗑️", title: () => T("wTrash"), w: 300, body: () => `<p>${T("trashTxt")}</p>` },
};

const iconBox = $("#xp-icons"), smLeft = $("#sm-left");
function buildIcons() {
  iconBox.innerHTML = ""; smLeft.innerHTML = "";
  for (const [id, a] of Object.entries(APPS)) {
    const b = document.createElement("button");
    b.className = "xp-icon";
    b.innerHTML = `<span class="ic">${a.icon}</span><span class="lbl">${a.title()}</span>`;
    b.addEventListener("dblclick", () => openWin(id));
    b.addEventListener("click", (e) => { if (e.detail === 1 && matchMedia("(pointer: coarse)").matches) openWin(id); });
    b.addEventListener("keydown", (e) => e.key === "Enter" && openWin(id));
    iconBox.append(b);
    const li = document.createElement("li");
    li.innerHTML = `${a.icon} ${a.title()}`;
    li.onclick = () => { openWin(id); toggleStart(false); };
    smLeft.append(li);
  }
}
document.querySelectorAll(".sm-right li[data-open]").forEach((li) => (li.onclick = () => { openWin(li.dataset.open); toggleStart(false); }));
$("#sm-portfolio").onclick = () => (location.href = "portfolio.html");

const wins = {};
let zTop = 10, cascade = 0;
function openWin(id) {
  if (wins[id]) { wins[id].el.hidden = false; focusWin(id); return; }
  const a = APPS[id];
  const el = document.createElement("div");
  el.className = "win";
  const x = Math.min(120 + cascade * 34, innerWidth - a.w - 20), y = 40 + cascade * 30;
  cascade = (cascade + 1) % 6;
  Object.assign(el.style, { left: Math.max(8, x) + "px", top: y + "px", width: a.w + "px" });
  el.innerHTML = `<div class="win-bar"><span>${a.icon}</span><span class="t"></span>
    <button class="min" aria-label="_">_</button><button class="max" aria-label="□">□</button><button class="x" aria-label="✕">✕</button></div>
    <div class="win-menu"></div><div class="win-body"></div>`;
  winLayer.append(el);
  const task = document.createElement("button");
  task.className = "task";
  tasks.append(task);
  wins[id] = { el, task, fill() {
    el.querySelector(".t").textContent = a.title();
    el.querySelector(".win-menu").innerHTML = T("menu");
    el.querySelector(".win-body").innerHTML = a.body();
    task.textContent = `${a.icon} ${a.title()}`;
  } };
  wins[id].fill();
  task.onclick = () => {
    const w = wins[id];
    if (w.el.hidden) { w.el.hidden = false; focusWin(id); }
    else if (w.el.style.zIndex == zTop) w.el.hidden = true;
    else focusWin(id);
  };
  el.addEventListener("pointerdown", () => focusWin(id));
  el.querySelector(".x").onclick = () => { el.remove(); task.remove(); delete wins[id]; };
  el.querySelector(".min").onclick = (e) => { e.stopPropagation(); el.hidden = true; task.classList.remove("active"); };
  el.querySelector(".max").onclick = () => {
    if (el.dataset.max) { Object.assign(el.style, JSON.parse(el.dataset.max)); delete el.dataset.max; }
    else { el.dataset.max = JSON.stringify({ left: el.style.left, top: el.style.top, width: el.style.width });
      Object.assign(el.style, { left: "0px", top: "0px", width: "100%" }); }
  };
  drag(el, el.querySelector(".win-bar"));
  focusWin(id);
}
function focusWin(id) {
  for (const [k, w] of Object.entries(wins)) { w.el.classList.toggle("inactive", k !== id); w.task.classList.toggle("active", k === id); }
  wins[id].el.style.zIndex = ++zTop;
}
function drag(el, handle) {
  let sx, sy, ox, oy;
  handle.addEventListener("pointerdown", (e) => {
    if (e.target.tagName === "BUTTON") return;
    sx = e.clientX; sy = e.clientY; ox = el.offsetLeft; oy = el.offsetTop;
    handle.setPointerCapture(e.pointerId);
  });
  handle.addEventListener("pointermove", (e) => {
    if (!handle.hasPointerCapture(e.pointerId)) return;
    el.style.left = Math.min(innerWidth - 60, Math.max(-el.offsetWidth + 80, ox + e.clientX - sx)) + "px";
    el.style.top = Math.min(innerHeight - 70, Math.max(0, oy + e.clientY - sy)) + "px";
  });
}

const startMenu = $("#xp-start-menu");
function toggleStart(force) { startMenu.hidden = force === undefined ? !startMenu.hidden : !force; }
$("#xp-start").onclick = (e) => { e.stopPropagation(); toggleStart(); };
$("#xp-desktop").addEventListener("pointerdown", () => toggleStart(false));
$("#sm-off").onclick = () => { toggleStart(false); closeComputer(); };
$("#xp-exit").onclick = closeComputer;
addEventListener("keydown", (e) => e.key === "Escape" && (startMenu.hidden ? closeComputer() : toggleStart(false)));

const clock = () => ($("#xp-clock").textContent = new Date().toLocaleTimeString(I18N.lang === "en" ? "en-US" : "pt-BR", { hour: "2-digit", minute: "2-digit" }));
setInterval(clock, 15000);

// ------------------------------------------------------------------ idioma
function applyLang() {
  document.documentElement.lang = I18N.lang === "en" ? "en" : "pt-BR";
  document.querySelectorAll("[data-i18n]").forEach((el) => (el.textContent = T(el.dataset.i18n)));
  document.querySelectorAll("[data-lang]").forEach((b) => b.setAttribute("aria-pressed", b.dataset.lang === I18N.lang));
  $("#hud-name").innerHTML = `${esc(P.nome)}<small>${esc(t(P.cargo))}</small>`;
  $("#sm-name").textContent = P.nome;
  $("#sm-avatar").innerHTML = avatarHTML();
  buildIcons();
  Object.values(wins).forEach((w) => w.fill());
  clock();
  if (screenMesh) paintScreen(screenMesh);
}
document.querySelectorAll("[data-lang]").forEach((b) => (b.onclick = () => { I18N.lang = b.dataset.lang; applyLang(); }));
applyLang();

let firstBoot = true;
function showDesktop() {
  state = "desktop";
  xp.classList.add("on");
  xp.setAttribute("aria-hidden", "false");
  const boot = $("#xp-boot");
  if (firstBoot) {
    boot.classList.remove("gone");
    setTimeout(() => { boot.classList.add("gone"); openWin("about"); }, 1100);
    firstBoot = false;
  } else boot.classList.add("gone");
}
function hideDesktop() {
  xp.classList.remove("on");
  xp.setAttribute("aria-hidden", "true");
  toggleStart(false);
}
