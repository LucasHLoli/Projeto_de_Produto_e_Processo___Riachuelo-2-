"""Imagens da v4: cada peça na orientação de impressão, a montagem explodida e o corte do mecanismo.

Rodar: python renders_v4.py   (grava em 2-fabricacao/renders/)
"""
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import tagandgo_v4 as V

CORES = {'V4-1_base': '#94a3b8', 'V4-2_corpo': '#e2e8f0', 'V4-3_tampa': '#cbd5e1', 'V4-4_garra': '#f97316',
         'V4-5_lingueta': '#16a34a', 'V4-6_braco': '#2563eb', 'V4-7_eixo': '#f97316'}


def desenhar(ax, t, cor, alpha=1.0):
    luz = np.array([0.4, -0.6, 0.7])
    luz = luz / np.linalg.norm(luz)
    sh = 0.45 + 0.55 * np.clip(t.face_normals @ luz, 0, 1)
    base = np.array(matplotlib.colors.to_rgb(cor))
    cores = np.clip(base[None, :] * sh[:, None], 0, 1)
    pc = Poly3DCollection(t.triangles, facecolors=cores, edgecolors='none', alpha=alpha)
    ax.add_collection3d(pc)


def enquadrar(ax, lo, hi):
    c = (lo + hi) / 2
    r = (hi - lo).max() / 2
    ax.set_xlim(c[0] - r, c[0] + r)
    ax.set_ylim(c[1] - r, c[1] + r)
    ax.set_zlim(c[2] - r, c[2] + r)
    ax.set_box_aspect((1, 1, 1))
    ax.set_axis_off()


def pecas(destino):
    fig = plt.figure(figsize=(15, 9))
    for i, (nome, (f, rot)) in enumerate(V.PECAS.items()):
        t = V.malha(V.para_mesa(f(), rot))
        ax = fig.add_subplot(2, 4, i + 1, projection='3d')
        desenhar(ax, t, CORES[nome])
        enquadrar(ax, t.bounds[0], t.bounds[1])
        ax.view_init(28, -60)
        e = t.extents
        ax.set_title(f'{nome}\n{e[0]:.0f} x {e[1]:.0f} x {e[2]:.0f} mm, como vai na mesa', fontsize=10)
    fig.suptitle('Tag&Go v4: as 7 peças impressas, na orientação de impressão (sem suporte)', fontsize=13)
    fig.tight_layout()
    fig.savefig(os.path.join(destino, 'v4_01_pecas_na_mesa.png'), dpi=110)
    plt.close(fig)


def explodida(destino):
    comp = V.comprados()
    fig = plt.figure(figsize=(14, 10))
    ax = fig.add_subplot(111, projection='3d')
    dz = {'V4-1_base': 0, 'V4-2_corpo': 40, 'V4-3_tampa': 95, 'V4-4_garra': 125, 'V4-5_lingueta': 70, 'V4-6_braco': 50, 'V4-7_eixo': 135}
    partes = {'V4-1_base': V.base(), 'V4-2_corpo': V.corpo(), 'V4-3_tampa': V.tampa(), 'V4-4_garra': V.garra(35),
              'V4-5_lingueta': V.lingueta(0), 'V4-6_braco': V.braco(-V.ANG), 'V4-7_eixo': V.eixo_garra()}
    lo, hi = np.array([1e9] * 3), np.array([-1e9] * 3)
    for nome, m in partes.items():
        t = V.malha(m.translate([0, 0, dz[nome]]))
        desenhar(ax, t, CORES[nome], 0.95 if nome != 'V4-3_tampa' else 0.8)
        lo, hi = np.minimum(lo, t.bounds[0]), np.maximum(hi, t.bounds[1])
    for nome, cor, d in (('power bank', '#111827', 0), ('servo', '#1d4ed8', 50), ('expansor + ESP32 + jumpers', '#0f766e', 40),
                         ('semáforo', '#b91c1c', 40), ('chave', '#7c3aed', 40)):
        desenhar(ax, V.malha(comp[nome].translate([0, 0, d])), cor, 0.9)
    enquadrar(ax, lo, hi)
    ax.view_init(24, -58)
    ax.set_title('Montagem explodida: base, corpo com os comprados, lingueta e braço, tampa, garra', fontsize=12)
    fig.tight_layout()
    fig.savefig(os.path.join(destino, 'v4_02_montagem_explodida.png'), dpi=110)
    plt.close(fig)


def corte(destino):
    """Corte em y = linha da garra: gancho, entalhe, lingueta, trilho, braço, servo e chave."""
    fig, axs = plt.subplots(1, 2, figsize=(16, 6))
    for ax, (titulo, b, ang_g) in zip(axs, (('Travada (servo -25°)', -V.ANG, 0), ('Liberada (servo +25°) e garra abrindo 20°', V.ANG, 20))):
        off = (V.XS + V.R_BIELA * np.sin(np.radians(b))) - V.X_PINO_T
        itens = [('tampa', V.tampa(), '#cbd5e1'), ('corpo', V.corpo(), '#e2e8f0'), ('garra', V.garra(ang_g), '#f97316'),
                 ('lingueta', V.lingueta(off), '#16a34a'), ('braço', V.braco(b), '#2563eb'),
                 ('chave', V.comprados()['chave'], '#7c3aed'), ('servo', V.servo_modelo('alto'), '#1d4ed8')]
        for nome, m, cor in itens:
            for yc in (V.GY, V.Y_BRACO0 + 2):
                if nome in ('braço', 'servo') and yc == V.GY:
                    continue
                if nome not in ('braço', 'servo') and yc != V.GY:
                    continue
                cs = m.translate([0, -yc, 0]).rotate([-90, 0, 0]).slice(0.0)
                for poly in cs.to_polygons():
                    p = np.asarray(poly)
                    ax.fill(p[:, 0], p[:, 1], color=cor, alpha=0.85, lw=0.4, ec='k')
        ax.set_xlim(85, 175)
        ax.set_ylim(25, 75)
        ax.set_aspect('equal')
        ax.set_title(titulo)
        ax.set_xlabel('x (mm)')
        ax.set_ylabel('z (mm)')
    fig.suptitle('Corte na linha da garra (y = 25,5): gancho, entalhe, lingueta no trilho da tampa; braço e servo em y = 31', fontsize=12)
    fig.tight_layout()
    fig.savefig(os.path.join(destino, 'v4_03_corte_mecanismo.png'), dpi=110)
    plt.close(fig)



# ---------------------------------------------------------------- visualizador 3D interativo (HTML)
def _pack(m):
    import base64
    k = m.to_mesh()
    v = np.round(np.asarray(k.vert_properties)[:, :3] * 20).astype(np.int16)
    f = np.asarray(k.tri_verts).astype(np.uint32)
    return {'v': base64.b64encode(v.tobytes()).decode(), 'f': base64.b64encode(f.tobytes()).decode()}


def _comprados_realistas():
    import montagem_v4 as MV
    arv = MV.conjunto()
    res = {}
    for g in ('2 Comprados', '3 Fiação', '4 Fixadores'):
        for item, subs in arv[g].items():
            embaixo = item.startswith(('Power bank', 'Receptor Qi')) or item.startswith('Cabo USB')
            for sub, m, cor in subs:
                if 'M3x40' in sub or 'M3x10' in sub:
                    continue
                res[f'{item} / {sub}'] = dict(m=_pack(m), cor=cor, exp=0 if embaixo else 45)
    return res


def visualizador(caminho):
    import json
    comp = V.comprados()
    dados = {
        'pecas': {
            'base': dict(m=_pack(V.base()), cor='#94a3b8', nome='V4-1 Base', exp=0),
            'corpo': dict(m=_pack(V.corpo()), cor='#e5e7eb', nome='V4-2 Corpo', exp=45),
            'tampa': dict(m=_pack(V.tampa()), cor='#cbd5e1', nome='V4-3 Tampa', exp=110),
            'garra': dict(m=_pack(V.garra_global_sem_giro()), cor='#f97316', nome='V4-4 Garra', exp=150),
            'lingueta': dict(m=_pack(V.lingueta(0.0)), cor='#16a34a', nome='V4-5 Lingueta', exp=85),
            'braco': dict(m=_pack(V.braco(0.0)), cor='#2563eb', nome='V4-6 Braço', exp=45),
        },
        'comprados': _comprados_realistas(),
        'eixo_garra': [V.XA, V.ZA], 'eixo_servo': [V.XS, V.ZSV], 'R': V.R_BIELA, 'ang': V.ANG, 'x_pino_t': V.X_PINO_T,
        'preso': 1.75,
    }
    html = HTML.replace('__DADOS__', json.dumps(dados))
    with open(caminho, 'w', encoding='utf-8') as fh:
        fh.write(html)


HTML = r'''<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><title>Tag&Go v4: visualizador</title>
<style>body{margin:0;font-family:system-ui,sans-serif;background:#f8fafc;overflow:hidden}
#ui{position:absolute;top:10px;left:10px;background:#fff;border:1px solid #cbd5e1;border-radius:8px;padding:10px 12px;font-size:13px;width:250px}
#ui h3{margin:0 0 6px;font-size:14px} #ui label{display:block;margin:2px 0} button{margin:4px 4px 0 0;padding:4px 8px}
#msg{margin-top:6px;color:#b91c1c;min-height:16px}</style></head><body>
<div id="ui"><h3>Tag&amp;Go v4</h3>
<div id="lista"></div><label><input type="checkbox" id="cmp" checked> comprados, fios e parafusos</label>
<label>explodir <input type="range" id="exp" min="0" max="1" step="0.01" value="0"></label>
<label>abrir a garra <input type="range" id="gar" min="0" max="60" step="0.5" value="0"></label>
<button id="trv">Liberar</button> <span id="est">travada</span>
<div id="msg"></div></div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
<script>
const D = __DADOS__;
function geo(p){const v=new Int16Array(Uint8Array.from(atob(p.v),c=>c.charCodeAt(0)).buffer);
 const f=new Uint32Array(Uint8Array.from(atob(p.f),c=>c.charCodeAt(0)).buffer);
 const pos=new Float32Array(v.length);for(let i=0;i<v.length;i++)pos[i]=v[i]/20;
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(pos,3));g.setIndex(new THREE.BufferAttribute(f,1));
 g.computeVertexNormals();return g;}
const cena=new THREE.Scene();cena.background=new THREE.Color('#f8fafc');
const cam=new THREE.PerspectiveCamera(35,innerWidth/innerHeight,1,3000);cam.up.set(0,0,1);cam.position.set(-120,-260,220);
const r=new THREE.WebGLRenderer({antialias:true});r.setSize(innerWidth,innerHeight);document.body.appendChild(r.domElement);
const ctl=new THREE.OrbitControls(cam,r.domElement);ctl.target.set(85,36,35);ctl.update();
cena.add(new THREE.HemisphereLight(0xffffff,0x667788,0.9));const sol=new THREE.DirectionalLight(0xffffff,0.6);sol.position.set(100,-200,300);cena.add(sol);
const grupos={};
function malha(p,cor,op){const m=new THREE.Mesh(geo(p),new THREE.MeshStandardMaterial({color:cor,roughness:0.7,metalness:0,transparent:op<1,opacity:op,side:THREE.DoubleSide}));return m;}
const lista=document.getElementById('lista');
for(const [k,p] of Object.entries(D.pecas)){const g=new THREE.Group();const m=malha(p.m,p.cor,k==='tampa'?0.85:1);
 if(k==='garra'){m.position.set(-D.eixo_garra[0],0,-D.eixo_garra[1]);const piv=new THREE.Group();piv.position.set(D.eixo_garra[0],0,D.eixo_garra[1]);piv.add(m);g.add(piv);g.piv=piv;}
 else if(k==='braco'){m.position.set(-D.eixo_servo[0],0,-D.eixo_servo[1]);const piv=new THREE.Group();piv.position.set(D.eixo_servo[0],0,D.eixo_servo[1]);piv.add(m);g.add(piv);g.piv=piv;}
 else g.add(m);
 g.exp=p.exp;cena.add(g);grupos[k]=g;
 const l=document.createElement('label');l.innerHTML=`<input type="checkbox" checked> ${p.nome}`;l.firstChild.onchange=e=>g.visible=e.target.checked;lista.appendChild(l);}
const comprados=new THREE.Group();
for(const [k,p] of Object.entries(D.comprados)){const m=malha(p.m,p.cor||'#334155',1);m.userData.exp=p.exp;comprados.add(m);}
cena.add(comprados);document.getElementById('cmp').onchange=e=>comprados.visible=e.target.checked;
let b=-D.ang, alvo=-D.ang, gar=0;
function off(b){return D.eixo_servo[0]+D.R*Math.sin(b*Math.PI/180)-D.x_pino_t;}
function aplicar(){const e=+document.getElementById('exp').value;
 for(const g of Object.values(grupos))g.position.z=e*g.exp;
 comprados.children.forEach(m=>m.position.z=e*m.userData.exp);
 grupos.braco.piv.rotation.y=b*Math.PI/180;grupos.lingueta.position.x=off(b);
 grupos.garra.piv.rotation.y=gar*Math.PI/180;}
document.getElementById('exp').oninput=aplicar;
document.getElementById('gar').oninput=e=>{let v=+e.target.value;const msg=document.getElementById('msg');
 if(b<D.ang-0.5&&v>D.preso){v=D.preso;e.target.value=v;msg.textContent='Travada: o gancho para na lingueta.';}else msg.textContent='';gar=v;aplicar();};
document.getElementById('trv').onclick=()=>{if(gar>0.5&&alvo>0){document.getElementById('msg').textContent='Feche a garra antes de travar.';return;}
 alvo=-alvo;document.getElementById('trv').textContent=alvo>0?'Travar':'Liberar';document.getElementById('est').textContent=alvo>0?'liberada':'travada';};
function loop(){requestAnimationFrame(loop);if(Math.abs(b-alvo)>0.1){b+=Math.sign(alvo-b)*1.0;aplicar();}r.render(cena,cam);}
aplicar();loop();addEventListener('resize',()=>{cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix();r.setSize(innerWidth,innerHeight);});
</script></body></html>'''


if __name__ == '__main__':
    import caminhos
    os.makedirs(caminhos.RENDERS_V4, exist_ok=True)
    pecas(caminhos.RENDERS_V4)
    explodida(caminhos.RENDERS_V4)
    corte(caminhos.RENDERS_V4)
    visualizador(os.path.join(caminhos.FERRAMENTAS, 'visualizador_v4.html'))
    print('ok')
