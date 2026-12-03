"""Página 3D da v4 (2-fabricacao/stl_bambu/modelo_3d.html): a mesa de PLA da Bambu e o modelo montado, para girar no navegador.

Lê a MESA_BAMBU_tudo.3mf (as 10 peças de PLA já arrumadas na mesa) e o pacote do Fusion (peças na posição de montagem,
gerado por fusion_v4.py). As malhas vão dentro do HTML; só o three.js vem da internet.
Rodar depois do fusion_v4.py:  python modelo_3d_v4.py
"""
import os
import re
import glob
import json
import base64
import zipfile
import xml.etree.ElementTree as ET
import numpy as np
import caminhos
from passo_a_passo_v4 import ARQ, COR_NOVA, IMPRESSAS, STL

PASTA = os.path.join(caminhos.FABRICACAO, 'stl_bambu')
MESA_3MF = os.path.join(PASTA, 'MESA_BAMBU_tudo.3mf')
SAIDA = os.path.join(PASTA, 'modelo_3d.html')
LADO_MESA = 256          # P1S, X1C, A1
COMPRADA = '#a3acb9'

NOMES = {'base': 'Base', 'corpo': 'Corpo', 'lamina': 'Lâmina da chave', 'tampa': 'Tampa', 'garra': 'Garra',
         'lingueta': 'Lingueta', 'braco': 'Braço do servo', 'eixo': 'Eixo da garra', 'esp': 'ESP32 no expansor',
         'servo': 'Servo MG90S', 'chave': 'Chave fim de curso', 'alavanca': 'Alavanca da chave',
         'semaforo': 'Semáforo LED', 'pb': 'Power bank', 'qi': 'Receptor Qi', 'usb': 'Cabo USB',
         'cap': 'Capacitor 1000 µF', 'f_servo_s': 'Fio do servo, sinal', 'f_servo_v': 'Fio do servo, 5 V',
         'f_servo_g': 'Fio do servo, GND', 'f_chave_out': 'Fio da chave, OUT', 'f_chave_gnd': 'Fio da chave, GND',
         'f_sem_r': 'Fio do semáforo, vermelho', 'f_sem_y': 'Fio do semáforo, amarelo',
         'f_sem_g': 'Fio do semáforo, verde', 'f_sem_gnd': 'Fio do semáforo, GND', 'f_cap_v': 'Fio do capacitor, +',
         'f_cap_g': 'Fio do capacitor, GND'}
# quanto cada peça anda quando a vista é separada (mm, com o controle no máximo)
SEPARAR = {'base': (0, 0, -40), 'qi': (0, 0, -40), 'pb': (0, 0, -40), 'usb': (0, 0, -40),
           'tampa': (0, 0, 45), 'lingueta': (0, 0, 45), 'garra': (30, 0, 75), 'eixo': (30, 0, 75)}


def b64(a):
    return base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()


def malha(v, f):
    v = np.asarray(v, np.float32)
    f = np.asarray(f, np.int64)
    usados, f = np.unique(f, return_inverse=True)
    v, f = v[usados], f.reshape(-1, 3)
    i = f.astype(np.uint16 if len(v) < 65536 else np.uint32)
    lo, hi = v.min(0), v.max(0)
    return {'v': b64(v), 'i': b64(i), 'i32': i.dtype == np.uint32,
            'dim': [round(float(x), 1) for x in hi - lo], 'min': lo.tolist(), 'max': hi.tolist()}


def ler_stl(arq):
    d = open(arq, 'rb').read()
    n = int.from_bytes(d[80:84], 'little')
    if 84 + 50 * n != len(d):
        raise ValueError(f'{arq}: o STL não é binário')
    t = np.frombuffer(d, np.dtype([('n', '<f4', 3), ('p', '<f4', (3, 3)), ('a', '<u2')]), count=n, offset=84)
    v, inv = np.unique(t['p'].reshape(-1, 3), axis=0, return_inverse=True)
    return v, inv.reshape(-1, 3)


def ler_3mf(arq):
    ns = {'m': 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
    raiz = ET.fromstring(zipfile.ZipFile(arq).read('3D/3dmodel.model'))
    objs = {}
    for o in raiz.iterfind('m:resources/m:object', ns):
        v = np.array([[float(x.get(c)) for c in 'xyz'] for x in o.find('m:mesh/m:vertices', ns)], np.float64)
        f = np.array([[int(x.get(c)) for c in ('v1', 'v2', 'v3')] for x in o.find('m:mesh/m:triangles', ns)])
        objs[o.get('id')] = (o.get('name'), v, f)
    pecas = []
    for it in raiz.iterfind('m:build/m:item', ns):
        nome, v, f = objs[it.get('objectid')]
        t = [float(x) for x in (it.get('transform') or '1 0 0 0 1 0 0 0 1 0 0 0').split()]
        pecas.append((nome, v @ np.array(t[:9]).reshape(3, 3) + np.array(t[9:]), f))
    return pecas


def dados():
    mesa, vistos = [], {}
    for nome, v, f in ler_3mf(MESA_3MF):
        k = re.match(r'V4-\d_([a-z]+)', nome).group(1)
        vistos[k] = vistos.get(k, 0) + 1
        m = malha(v, f)
        m.update(k=k, nome=NOMES[k] + (' (reserva)' if vistos[k] > 1 else ''))
        mesa.append(m)
    montado = []
    for k, pref in ARQ.items():
        arq = glob.glob(os.path.join(STL, pref + '*.stl'))
        assert len(arq) == 1, (k, arq)
        m = malha(*ler_stl(arq[0]))
        gpio = re.search(r'GPIO_(\d+)', arq[0])
        grupo = 'pla' if k in IMPRESSAS else 'fio' if k.startswith('f_') else 'comprada'
        m.update(k=k, nome=NOMES[k] + (f' · GPIO {gpio.group(1)}' if gpio else ''), grupo=grupo,
                 cor=COR_NOVA.get(k, COMPRADA), sep=SEPARAR.get(k, (0, 0, 0)))
        montado.append(m)
    return {'mesa': mesa, 'montado': montado, 'lado': LADO_MESA}


CSS = """
:root{--fundo:#f4f6f9;--papel:#fff;--texto:#0f172a;--suave:#475569;--linha:#e2e8f0;--marca:#ea580c;--marca-fundo:#fff1e6;
--palco1:#eef1f5;--palco2:#d9dee6;--dica:#0f172aee;--dica-texto:#f8fafc}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--fundo:#0b1220;--papel:#111a2b;--texto:#e5e7eb;--suave:#94a3b8;
--linha:#24324a;--marca:#fb923c;--marca-fundo:#2a1a0e;--palco1:#1a2436;--palco2:#0d1422;--dica:#f8fafcee;--dica-texto:#0f172a}}
:root[data-theme=dark]{--fundo:#0b1220;--papel:#111a2b;--texto:#e5e7eb;--suave:#94a3b8;--linha:#24324a;--marca:#fb923c;
--marca-fundo:#2a1a0e;--palco1:#1a2436;--palco2:#0d1422;--dica:#f8fafcee;--dica-texto:#0f172a}
*{box-sizing:border-box}
html,body{height:100%}
body{margin:0;background:var(--fundo);color:var(--texto);font:15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
display:flex;flex-direction:column}
header{display:flex;align-items:center;gap:12px;flex-wrap:wrap;padding:10px 16px;background:var(--papel);border-bottom:1px solid var(--linha)}
header b{font-size:15px}
.abas{display:flex;gap:4px;background:var(--fundo);border:1px solid var(--linha);border-radius:10px;padding:3px}
.abas button{border:0;background:none;color:var(--suave);font:inherit;font-size:14px;padding:5px 12px;border-radius:7px;cursor:pointer}
.abas button[aria-pressed=true]{background:var(--papel);color:var(--texto);box-shadow:0 1px 2px #0002;font-weight:600}
main{flex:1;display:flex;min-height:0}
#palco{position:relative;flex:1;min-width:0;background:radial-gradient(ellipse at 50% 35%,var(--palco1),var(--palco2))}
#palco canvas{display:block;width:100%;height:100%;touch-action:none}
#dica{position:absolute;pointer-events:none;background:var(--dica);color:var(--dica-texto);font-size:13px;padding:4px 8px;
border-radius:6px;white-space:nowrap;display:none;transform:translate(12px,12px)}
#vistas{position:absolute;left:12px;bottom:12px;display:flex;gap:4px;flex-wrap:wrap}
#vistas button,.cores button{font:inherit;font-size:13px;border:1px solid var(--linha);background:var(--papel);color:var(--texto);
border-radius:8px;padding:4px 10px;cursor:pointer}
#aviso{position:absolute;inset:0;display:grid;place-items:center;text-align:center;padding:24px;color:var(--suave)}
aside{width:320px;flex:none;overflow:auto;background:var(--papel);border-left:1px solid var(--linha);padding:14px 16px}
aside h2{font-size:13px;text-transform:uppercase;letter-spacing:.04em;color:var(--suave);margin:16px 0 6px}
aside h2:first-child{margin-top:0}
aside p{margin:4px 0;color:var(--suave);font-size:14px}
.lista{list-style:none;margin:0;padding:0}
.lista li{display:flex;align-items:center;gap:8px;padding:5px 6px;border-radius:7px;cursor:pointer;font-size:14px}
.lista li:hover{background:var(--fundo)}
.lista li[aria-selected=true]{background:var(--marca-fundo);outline:1px solid var(--marca)}
.lista li small{margin-left:auto;color:var(--suave);font-variant-numeric:tabular-nums;white-space:nowrap}
.bola{width:11px;height:11px;border-radius:50%;flex:none;border:1px solid #0003}
label.op{display:flex;align-items:center;gap:8px;font-size:14px;padding:3px 0;cursor:pointer}
input[type=range]{width:100%;accent-color:var(--marca)}
input[type=checkbox]{accent-color:var(--marca)}
.cores{display:flex;gap:6px;flex-wrap:wrap}
.cores button{display:flex;align-items:center;gap:6px}
.cores button[aria-pressed=true]{border-color:var(--marca);background:var(--marca-fundo)}
#info{margin-top:8px;padding:8px 10px;border:1px solid var(--linha);border-radius:8px;font-size:14px;min-height:42px}
[hidden]{display:none!important}
@media (max-width:760px){main{flex-direction:column}#palco{flex:none;height:62vh}
aside{width:auto;border-left:0;border-top:1px solid var(--linha)}}
"""

JS = r"""
import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';

const D = JSON.parse(document.getElementById('dados').textContent);
const $ = s => document.querySelector(s);
const palco = $('#palco');
$('#aviso').remove();

const renderer = new THREE.WebGLRenderer({antialias: true, alpha: true});
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
palco.prepend(renderer.domElement);
const cena = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(32, 1, 1, 5000);
camera.up.set(0, 0, 1);
const ctl = new OrbitControls(camera, renderer.domElement);
ctl.enableDamping = true;
cena.add(new THREE.HemisphereLight(0xffffff, 0x8a8f98, 1.6));
const sol = new THREE.DirectionalLight(0xffffff, 2.2); sol.position.set(1, -1.6, 2.2); cena.add(sol);
const contra = new THREE.DirectionalLight(0xffffff, 0.7); contra.position.set(-1.2, 1, 0.6); cena.add(contra);

function buf(s) { const b = atob(s), u = new Uint8Array(b.length); for (let k = 0; k < b.length; k++) u[k] = b.charCodeAt(k); return u.buffer; }
function peca(m, cor) {
  let g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(buf(m.v)), 3));
  g.setIndex(new THREE.BufferAttribute(m.i32 ? new Uint32Array(buf(m.i)) : new Uint16Array(buf(m.i)), 1));
  const arestas = new THREE.LineSegments(new THREE.EdgesGeometry(g, 28),
    new THREE.LineBasicMaterial({color: 0x0f172a, transparent: true, opacity: 0.3}));
  g = g.toNonIndexed(); g.computeVertexNormals();
  const mat = new THREE.MeshStandardMaterial({color: cor, roughness: 0.65, metalness: 0, polygonOffset: true,
    polygonOffsetFactor: 1, polygonOffsetUnits: 1, side: THREE.DoubleSide});
  const obj = new THREE.Mesh(g, mat);
  obj.add(arestas);
  obj.userData = m;
  return obj;
}
const mm = x => x.toLocaleString('pt-BR', {maximumFractionDigits: 1});
const medida = m => m.dim.map(mm).join(' × ') + ' mm';

// cor do PLA (só muda a tela)
const CORES = [['Branco', '#eeebe4'], ['Cinza', '#8b929c'], ['Preto', '#2b2d31'], ['Laranja', '#f08a24']];
let corPla = CORES[0][1];
try { corPla = localStorage.getItem('tagandgo-cor-pla') || corPla; } catch (e) {}

// ---------- mesa ----------
const mesa = new THREE.Group();
const L = D.lado;
const lo = [Infinity, Infinity], hi = [-Infinity, -Infinity];
D.mesa.forEach(m => { for (const a of [0, 1]) { lo[a] = Math.min(lo[a], m.min[a]); hi[a] = Math.max(hi[a], m.max[a]); } });
const dentro = lo[0] >= -1 && lo[1] >= -1 && hi[0] <= L + 1 && hi[1] <= L + 1;
const c0 = dentro ? [L / 2, L / 2] : [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2];
{
  const placa = new THREE.Mesh(new THREE.BoxGeometry(L, L, 2), new THREE.MeshStandardMaterial({color: 0x30343b, roughness: 0.9}));
  placa.position.set(c0[0], c0[1], -1.02);
  mesa.add(placa);
  const pts = [];
  for (let s = 0; s <= L; s += 10) {
    pts.push(c0[0] - L / 2 + s, c0[1] - L / 2, 0.01, c0[0] - L / 2 + s, c0[1] + L / 2, 0.01);
    pts.push(c0[0] - L / 2, c0[1] - L / 2 + s, 0.01, c0[0] + L / 2, c0[1] - L / 2 + s, 0.01);
  }
  const gg = new THREE.BufferGeometry(); gg.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3));
  mesa.add(new THREE.LineSegments(gg, new THREE.LineBasicMaterial({color: 0x5b616b, transparent: true, opacity: 0.55})));
}
const pecasMesa = D.mesa.map(m => { const o = peca(m, corPla); mesa.add(o); return o; });
cena.add(mesa);

// ---------- montado ----------
const montado = new THREE.Group();
const pecasMont = D.montado.map(m => { const o = peca(m, m.grupo === 'pla' ? corPla : m.cor); montado.add(o); return o; });
cena.add(montado);
const CASCA = new Set(['base', 'corpo', 'tampa']);

// ---------- painel ----------
let aba = 'mesa', sel = null;
const lista = $('#lista');
function preencherLista() {
  const ps = aba === 'mesa' ? pecasMesa : pecasMont.filter(o => o.visible);
  lista.innerHTML = '';
  ps.forEach(o => {
    const li = document.createElement('li');
    const cor = '#' + o.material.color.getHexString(THREE.SRGBColorSpace);
    li.innerHTML = `<span class="bola" style="background:${cor}"></span><span></span><small>${o.userData.dim.map(mm).join(' × ')}</small>`;
    li.children[1].textContent = o.userData.nome;
    li.setAttribute('aria-selected', o === sel);
    li.onclick = () => escolher(o === sel ? null : o);
    o.userData.li = li;
    lista.append(li);
  });
}
function escolher(o) {
  for (const p of [...pecasMesa, ...pecasMont]) p.material.emissive.setHex(0);
  sel = o;
  if (o) o.material.emissive.setHex(0xea580c).multiplyScalar(0.45);
  $('#info').textContent = o ? `${o.userData.nome}: ${medida(o.userData)}` : 'Toque numa peça para ver o nome e a medida.';
  lista.querySelectorAll('li').forEach(li => li.setAttribute('aria-selected', false));
  if (o && o.userData.li) { o.userData.li.setAttribute('aria-selected', true); o.userData.li.scrollIntoView({block: 'nearest'}); }
}

function trocarAba(a) {
  aba = a;
  document.querySelectorAll('.abas button').forEach(b => b.setAttribute('aria-pressed', b.dataset.aba === a));
  mesa.visible = a === 'mesa'; montado.visible = a === 'montado';
  $('#painel-mesa').hidden = a !== 'mesa'; $('#painel-montado').hidden = a !== 'montado';
  escolher(null); preencherLista(); vista('3d');
  try { localStorage.setItem('tagandgo-aba-3d', a); } catch (e) {}
}
document.querySelectorAll('.abas button').forEach(b => b.onclick = () => trocarAba(b.dataset.aba));

// grupos, transparência e separação
function aplicarMontado() {
  const g = {pla: $('#g-pla').checked, comprada: $('#g-comprada').checked, fio: $('#g-fio').checked};
  const op = +$('#casca').value / 100, s = +$('#separar').value / 100;
  pecasMont.forEach(o => {
    const m = o.userData;
    o.visible = g[m.grupo];
    o.position.set(m.sep[0] * s, m.sep[1] * s, m.sep[2] * s);
    const a = CASCA.has(m.k) ? op : 1;
    o.material.opacity = a; o.material.transparent = a < 1; o.material.depthWrite = a >= 1;
    o.children[0].material.opacity = 0.3 * a;
  });
  if (sel && !sel.visible) escolher(null);
  preencherLista();
}
['#g-pla', '#g-comprada', '#g-fio', '#casca', '#separar'].forEach(s => $(s).oninput = aplicarMontado);

// cor do PLA
const caixaCores = $('#cores');
CORES.forEach(([nome, hex]) => {
  const b = document.createElement('button');
  b.innerHTML = `<span class="bola" style="background:${hex}"></span>${nome}`;
  b.setAttribute('aria-pressed', hex === corPla);
  b.onclick = () => {
    corPla = hex;
    caixaCores.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b));
    [...pecasMesa, ...pecasMont.filter(o => o.userData.grupo === 'pla')].forEach(o => o.material.color.set(hex));
    preencherLista();
    try { localStorage.setItem('tagandgo-cor-pla', hex); } catch (e) {}
  };
  caixaCores.append(b);
});

// câmera
const DIRS = {'3d': [0.55, -1, 0.8], frente: [0, -1, 0.06], cima: [0, -0.0001, 1], lado: [1, 0, 0.06]};
function vista(nome) {
  const grupo = aba === 'mesa' ? mesa : montado;
  const caixa = new THREE.Box3();
  grupo.children.forEach(o => { if (o.visible && o.isMesh) caixa.expandByObject(o); });
  if (aba === 'mesa') caixa.expandByObject(mesa.children[0]);
  const esfera = caixa.getBoundingSphere(new THREE.Sphere());
  const d = new THREE.Vector3(...DIRS[nome]).normalize();
  const dist = esfera.radius / Math.sin(THREE.MathUtils.degToRad(camera.fov / 2)) * (camera.aspect < 1 ? 1.25 / camera.aspect : 1.08);
  ctl.target.copy(esfera.center);
  camera.position.copy(esfera.center).addScaledVector(d, dist);
  camera.near = dist / 100; camera.far = dist * 10; camera.updateProjectionMatrix();
  ctl.update();
}
document.querySelectorAll('#vistas button').forEach(b => b.onclick = () => vista(b.dataset.v));

// passar o mouse e tocar
const ray = new THREE.Raycaster(), ptr = new THREE.Vector2(), dica = $('#dica');
function acertar(ev) {
  const r = renderer.domElement.getBoundingClientRect();
  ptr.set((ev.clientX - r.left) / r.width * 2 - 1, -(ev.clientY - r.top) / r.height * 2 + 1);
  ray.setFromCamera(ptr, camera);
  const alvos = (aba === 'mesa' ? pecasMesa : pecasMont).filter(o => o.visible);
  const h = ray.intersectObjects(alvos, false);
  return [h.length ? h[0].object : null, ev.clientX - r.left, ev.clientY - r.top];
}
renderer.domElement.addEventListener('pointermove', ev => {
  if (ev.pointerType !== 'mouse') return;
  const [o, x, y] = acertar(ev);
  dica.style.display = o ? 'block' : 'none';
  if (o) { dica.textContent = o.userData.nome; dica.style.left = x + 'px'; dica.style.top = y + 'px'; }
  renderer.domElement.style.cursor = o ? 'pointer' : '';
});
renderer.domElement.addEventListener('pointerleave', () => dica.style.display = 'none');
let desce = null;
renderer.domElement.addEventListener('pointerdown', ev => desce = [ev.clientX, ev.clientY]);
renderer.domElement.addEventListener('pointerup', ev => {
  if (!desce || Math.hypot(ev.clientX - desce[0], ev.clientY - desce[1]) > 5) return;
  escolher(acertar(ev)[0]);
});

// tamanho e laço
function ajustar() {
  const w = palco.clientWidth, h = palco.clientHeight;
  renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix();
}
new ResizeObserver(ajustar).observe(palco);
ajustar();
aplicarMontado();
let inicial = 'mesa';
try { inicial = localStorage.getItem('tagandgo-aba-3d') || 'mesa'; } catch (e) {}
trocarAba(inicial === 'montado' ? 'montado' : 'mesa');
renderer.setAnimationLoop(() => { ctl.update(); renderer.render(cena, camera); });
"""

HTML = """<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Tag&amp;Go em 3D</title><style>{css}</style>
<script type="importmap">{{"imports":{{"three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
"three/addons/":"https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"}}}}</script></head>
<body><header><b>Tag&amp;Go v4 em 3D</b>
<div class="abas" role="group"><button data-aba="mesa" aria-pressed="true">Mesa de PLA</button><button data-aba="montado" aria-pressed="false">Montado</button></div></header>
<main><div id="palco"><div id="aviso">Carregando o 3D. Se ficar parado aqui, o computador está sem internet: o visualizador baixa o three.js na primeira vez.</div>
<div id="dica"></div>
<div id="vistas"><button data-v="3d">3D</button><button data-v="frente">Frente</button><button data-v="cima">Cima</button><button data-v="lado">Lado</button></div></div>
<aside>
<section id="painel-mesa"><h2>Mesa da Bambu</h2>
<p>As 10 peças de PLA da <code>MESA_BAMBU_tudo.3mf</code>, do jeito que saem na impressora ({lado} × {lado} mm). Lingueta e braço vão 2 vezes: uma é reserva.</p>
<p>Sem suporte, 0,20 mm Standard, bico a 220 °C.</p></section>
<section id="painel-montado" hidden><h2>Mostrar</h2>
<label class="op"><input type="checkbox" id="g-pla" checked> Peças de PLA ({n_pla})</label>
<label class="op"><input type="checkbox" id="g-comprada" checked> Eletrônica comprada ({n_comp})</label>
<label class="op"><input type="checkbox" id="g-fio" checked> Fios ({n_fio})</label>
<h2>Caixa transparente</h2><input type="range" id="casca" min="10" max="100" value="100" aria-label="Opacidade da base, corpo e tampa">
<h2>Separar as partes</h2><input type="range" id="separar" min="0" max="100" value="0" aria-label="Separar base, tampa e garra">
</section>
<h2>Cor do PLA</h2><div class="cores" id="cores"></div>
<h2>Peças</h2><div id="info">Toque numa peça para ver o nome e a medida.</div>
<ul class="lista" id="lista"></ul>
<p style="margin-top:12px">Arraste para girar, role para aproximar, botão direito (ou dois dedos) para mover.</p>
</aside></main>
<script id="dados" type="application/json">{dados}</script>
<script type="module">{js}</script></body></html>"""


def gerar():
    d = dados()
    n = {g: sum(m['grupo'] == g for m in d['montado']) for g in ('pla', 'comprada', 'fio')}
    html = HTML.format(css=CSS, js=JS, dados=json.dumps(d, separators=(',', ':')), lado=d['lado'],
                       n_pla=n['pla'], n_comp=n['comprada'], n_fio=n['fio'])
    with open(SAIDA, 'w', encoding='utf-8') as fh:
        fh.write(html)
    print(f'{SAIDA}  {len(html) / 1e6:.1f} MB · mesa {len(d["mesa"])} peças · montado {len(d["montado"])} peças')
    for m in d['mesa']:
        print(f'  mesa  {m["nome"]:<22} {m["dim"]}  x {m["min"][0]:.0f}..{m["max"][0]:.0f}  y {m["min"][1]:.0f}..{m["max"][1]:.0f}')


if __name__ == '__main__':
    gerar()
