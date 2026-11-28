import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";

const P = window.PORTFOLIO, I = window.I18N;
const $ = (s) => document.querySelector(s);
const t = (x) => I.t(x);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

const STR = {
  pt: { navAbout: "Sobre", navModels: "Modelos 3D", navExp: "Experiência", navProjects: "Projetos", navContact: "Contato", backRoom: "↩ Quarto 3D",
    eyebrow: "desenvolvedora fullstack · modeladora 3d", hi: "Oi, eu sou a", cv: "Currículo (PDF)",
    status: "☕ movida a café · 📚 sempre lendo algo · 🌿 cercada de plantas", dragHint: "arraste para girar",
    offCode: "Fora do código", education: "Formação", languages: "Idiomas", modelsSub: "Feitos por mim no Blender. Clique para girar em 3D.",
    projectsSub: "Alguns repositórios pessoais.", skills: "Habilidades", contactLead: "Aberta a conversas sobre vagas, projetos e, claro, gatos.",
    copy: "Copiar e-mail", copied: "Copiado!", footer: "Feito com café, Blender e a supervisão de 4 gatos.", close: "Fechar", spin: "girar 3D", imageOnly: "abrir o quarto →" },
  en: { navAbout: "About", navModels: "3D models", navExp: "Experience", navProjects: "Projects", navContact: "Contact", backRoom: "↩ 3D room",
    eyebrow: "fullstack developer · 3d artist", hi: "Hi, I'm", cv: "Resume (PDF)",
    status: "☕ powered by coffee · 📚 always reading something · 🌿 surrounded by plants", dragHint: "drag to rotate",
    offCode: "Away from code", education: "Education", languages: "Languages", modelsSub: "Made by me in Blender. Click to spin them in 3D.",
    projectsSub: "A few personal repositories.", skills: "Skills", contactLead: "Open to conversations about roles, projects and, of course, cats.",
    copy: "Copy email", copied: "Copied!", footer: "Made with coffee, Blender and the supervision of 4 cats.", close: "Close", spin: "spin 3D", imageOnly: "open the room →" },
};
const T = (k) => STR[I.lang][k] ?? STR.pt[k] ?? k;

// ------------------------------------------------------------------ conteúdo
function render() {
  document.documentElement.lang = I.lang === "en" ? "en" : "pt-BR";
  document.querySelectorAll("[data-i18n]").forEach((el) => (el.textContent = T(el.dataset.i18n)));
  document.querySelectorAll("[data-lang]").forEach((b) => b.setAttribute("aria-pressed", b.dataset.lang === I.lang));
  const bio = t(P.bio);
  $("#lead").textContent = bio[0];
  $("#bio").innerHTML = bio.map((p) => `<p>${esc(p)}</p>`).join("");
  $("#hobbies").innerHTML = t(P.hobbies).map((h) => `<li>${esc(h)}</li>`).join("");
  $("#edu").innerHTML = P.formacao.map((f) => `<li>${esc(t(f.curso))}<small>${esc(f.instituicao)} · ${esc(f.periodo)}</small></li>`).join("");
  $("#langs").innerHTML = t(P.idiomas).map((l) => `<li>${esc(l)}</li>`).join("");
  $("#cv-link").href = t(P.curriculo);
  $("#li-link").href = P.contato.linkedin;
  $("#gh-link").href = P.contato.github;
  const tags = (a) => `<div class="tags">${(a || []).map((x) => `<span class="tag">${esc(t(x))}</span>`).join("")}</div>`;
  $("#models").innerHTML = P.modelos.map((m, i) => `<article class="model-card">
      <button class="thumb" data-model="${i}" aria-label="${esc(t(m.titulo))}">
        <img src="${esc(m.imagem)}" alt="" loading="lazy"><span class="spin">${m.glb ? "↻ " + T("spin") : T("imageOnly")}</span></button>
      <div class="body"><h3>${esc(t(m.titulo))}</h3><p>${esc(t(m.descricao))}</p>${tags(m.tags)}</div></article>`).join("");
  $("#models").querySelectorAll("[data-model]").forEach((b) => (b.onclick = () => openViewer(P.modelos[+b.dataset.model])));
  $("#timeline").innerHTML = P.experiencia.map((x) => `<li><div class="when">${esc(t(x.periodo))}</div><div>
      <h3>${esc(t(x.cargo))}</h3><div class="org">${esc(x.empresa)}</div><p>${esc(t(x.descricao))}</p>${tags(x.tags)}</div></li>`).join("");
  $("#projects").innerHTML = P.projetos.map((p) => `<a class="project" href="${esc(p.link)}" target="_blank" rel="noopener">
      <h3>${esc(t(p.titulo))}<span>↗</span></h3><p>${esc(t(p.descricao))}</p>${tags(p.tags)}</a>`).join("");
  $("#skills").innerHTML = Object.entries(P.habilidades).map(([g, l]) =>
    `<div><h3 class="h3">${esc(t(g))}</h3><ul>${l.map((s) => `<li>${esc(t(s))}</li>`).join("")}</ul></div>`).join("");
  const c = P.contato;
  $("#mail").textContent = c.email;
  $("#contact-links").innerHTML = [
    c.linkedin && `<li><a href="${esc(c.linkedin)}" target="_blank" rel="noopener">LinkedIn ↗</a></li>`,
    c.github && `<li><a href="${esc(c.github)}" target="_blank" rel="noopener">GitHub ↗</a></li>`,
    c.telefone && `<li><span>${esc(c.telefone)}</span></li>`,
  ].filter(Boolean).join("");
  $("#hero-model-name").textContent = t(P.modelos[0].titulo);
  if (dlg.open) $("#viewer-title").textContent = t(current?.titulo);
}
document.querySelectorAll("[data-lang]").forEach((b) => (b.onclick = () => { I.lang = b.dataset.lang; render(); }));
$("#copy-mail").onclick = async () => {
  const btn = $("#copy-mail");
  try { await navigator.clipboard.writeText(P.contato.email); btn.textContent = T("copied"); }
  catch { const r = document.createRange(); r.selectNodeContents($("#mail")); getSelection().removeAllRanges(); getSelection().addRange(r); }
  setTimeout(() => (btn.textContent = T("copy")), 1600);
};

// ------------------------------------------------------------------ visualizador 3D
const loader = new GLTFLoader();
function loadGLB(url) {
  return new Promise((ok, fail) => {
    if (window.USE_B64) { // prévia hospedada: o .glb vai como texto base64
      fetch(url + ".b64.txt").then((r) => r.text()).then((s) => {
        const bin = atob(s.trim()), buf = new Uint8Array(bin.length);
        for (let i = 0; i < bin.length; i++) buf[i] = bin.charCodeAt(i);
        loader.parse(buf.buffer, "", ok, fail);
      }).catch(fail);
    } else loader.load(url, ok, undefined, fail);
  });
}
function makeViewer(canvas, autoRotate) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  const scene = new THREE.Scene();
  scene.add(new THREE.HemisphereLight(0xffffff, 0x8877aa, 1.6));
  const key = new THREE.DirectionalLight(0xffffff, 2.2); key.position.set(3, 5, 4); scene.add(key);
  const rim = new THREE.DirectionalLight(0xc9b6ff, 1.2); rim.position.set(-4, 3, -3); scene.add(rim);
  const camera = new THREE.PerspectiveCamera(30, 1, 0.01, 100);
  const controls = new OrbitControls(camera, canvas);
  controls.enableDamping = true; controls.enablePan = false; controls.autoRotate = autoRotate; controls.autoRotateSpeed = 1.6;
  let model = null;
  const v = {
    async show(url) {
      const gltf = await loadGLB(url);
      if (model) scene.remove(model);
      model = gltf.scene;
      const box = new THREE.Box3().setFromObject(model), size = box.getSize(new THREE.Vector3()), ctr = box.getCenter(new THREE.Vector3());
      model.position.sub(ctr);
      scene.add(model);
      const r = size.length() / 2;
      camera.position.set(0, r * 0.35, r * 3.2);
      camera.near = r / 50; camera.far = r * 20; camera.updateProjectionMatrix();
      controls.target.set(0, 0, 0); controls.minDistance = r * 1.5; controls.maxDistance = r * 6; controls.update();
    },
    resize() {
      const w = canvas.clientWidth, h = canvas.clientHeight;
      if (!w || !h) return;
      renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix();
    },
    tick() { controls.update(); renderer.render(scene, camera); },
  };
  new ResizeObserver(() => v.resize()).observe(canvas);
  return v;
}

const hero = makeViewer($("#hero-canvas"), !matchMedia("(prefers-reduced-motion: reduce)").matches);
const firstGlb = P.modelos.find((m) => m.glb);
if (firstGlb) hero.show(firstGlb.glb).catch((e) => console.error(e));

const dlg = $("#viewer");
let viewer = null, current = null;
function openViewer(m) {
  if (!m.glb) { location.href = "index.html"; return; }
  current = m;
  $("#viewer-title").textContent = t(m.titulo);
  dlg.showModal();
  viewer ??= makeViewer($("#viewer-canvas"), true);
  viewer.resize();
  viewer.show(m.glb).catch((e) => console.error(e));
}
$("#viewer-close").onclick = () => dlg.close();
dlg.addEventListener("click", (e) => { if (e.target === dlg) dlg.close(); });

function loop() {
  hero.tick();
  if (viewer && dlg.open) viewer.tick();
  requestAnimationFrame(loop);
}
render();
loop();
