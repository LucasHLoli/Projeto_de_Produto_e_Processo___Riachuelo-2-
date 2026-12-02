"""Mesa única da Bambu (256 x 256: P1S, X1C, A1; também cabe na H2): as 9 peças da v4 numa placa só.

Gera:
  2-fabricacao/stl_bambu/MESA_BAMBU_tudo.3mf   (cada peça como objeto separado, já posicionada)
  2-fabricacao/stl_bambu/MESA_BAMBU_tudo.stl   (a mesma mesa num arquivo só)
  2-fabricacao/stl_bambu/TagAndGo_v4_STL.zip    (as 7 peças soltas e o README da pasta, para mandar para a impressora)
  2-fabricacao/renders/v4_20_mesa_bambu.png    (imagem da mesa)
Rodar (de dentro de prototipo/4-ferramentas): python mesa_bambu.py
"""
import os
import zipfile
import numpy as np
import trimesh

import caminhos
import tagandgo_v4 as V

MESA = 256.0
# (peça, giro em z, x, y): canto da peça na mesa depois do giro
LEIAUTE = [
    ('V4-1_base', 0, 6.0, 6.0),
    ('V4-3_tampa', 0, 6.0, 89.0),
    ('V4-2_corpo', 0, 4.0, 172.0),
    ('V4-4_garra', 90, 221.0, 6.0),
    ('V4-7_eixo', 90, 222.0, 96.0),
    ('V4-5_lingueta', 90, 233.0, 96.0),
    ('V4-5_lingueta', 90, 243.0, 96.0),
    ('V4-6_braco', 0, 222.0, 146.0),
    ('V4-6_braco', 0, 236.0, 146.0),
]
COR = {'V4-1_base': '#e9e4da', 'V4-2_corpo': '#e9e4da', 'V4-3_tampa': '#e9e4da', 'V4-4_garra': '#f97316',
       'V4-5_lingueta': '#16a34a', 'V4-6_braco': '#2563eb', 'V4-7_eixo': '#f97316'}


def montar():
    objs = []
    for nome, giro, x, y in LEIAUTE:
        f, rot = V.PECAS[nome]
        m = V.para_mesa(f(), rot).rotate([0, 0, giro])
        b = m.bounding_box()
        m = m.translate([x - b[0], y - b[1], -b[2]])
        objs.append((nome, V.malha(m)))
    # confere: dentro da mesa e sem peças encostadas (5 mm de distância)
    for i, (n1, t1) in enumerate(objs):
        lo, hi = t1.bounds
        assert lo[0] >= 2 and lo[1] >= 2 and hi[0] <= MESA - 2 and hi[1] <= MESA - 2, n1 + ' fora da mesa'
        for n2, t2 in objs[i + 1:]:
            l2, h2 = t2.bounds
            gx = max(l2[0] - hi[0], lo[0] - h2[0])
            gy = max(l2[1] - hi[1], lo[1] - h2[1])
            assert max(gx, gy) >= 3.0, f'{n1} encosta em {n2}'
    return objs


def render(objs, caminho):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import matplotlib.colors as mc
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    fig = plt.figure(figsize=(16, 11), facecolor='white')
    ax = fig.add_subplot(111, projection='3d')
    luz = np.array([-0.35, -0.55, 0.76])
    luz /= np.linalg.norm(luz)
    # placa da impressora (PEI texturizada escura) com a grade
    placa = np.array([[[0, 0, -0.01], [MESA, 0, -0.01], [MESA, MESA, -0.01], [0, MESA, -0.01]]])
    ax.add_collection3d(Poly3DCollection(placa, facecolors='#3b3f45', edgecolors='#202226', linewidths=1.5))
    for k in np.arange(0, MESA + 1, 32):
        ax.plot([k, k], [0, MESA], [0, 0], color='#53585f', lw=0.5)
        ax.plot([0, MESA], [k, k], [0, 0], color='#53585f', lw=0.5)
    for nome, t in objs:
        tri = t.triangles
        n = t.face_normals
        sh = 0.42 + 0.58 * np.clip(n @ luz, 0, 1)
        base = np.array(mc.to_rgb(COR[nome]))
        ax.add_collection3d(Poly3DCollection(tri, facecolors=np.clip(base[None, :] * sh[:, None], 0, 1), edgecolors='none'))
        lo, hi = t.bounds
        ax.text((lo[0] + hi[0]) / 2, lo[1] - 1.5, hi[2] + 3, nome.replace('_', ' '), fontsize=7.5, color='#111', ha='center')
    ax.set_xlim(0, MESA)
    ax.set_ylim(0, MESA)
    ax.set_zlim(0, 120)
    ax.set_box_aspect((1, 1, 120 / MESA))
    ax.set_axis_off()
    ax.view_init(42, -58)
    tot = sum(t.volume for _, t in objs) / 1000
    fig.suptitle(f'Tag&Go v4: todas as peças em PLA numa mesa da Bambu (256 x 256)\n'
                 f'9 peças (lingueta e braço em dobro), sem suporte, {tot:.0f} cm³ de peça', fontsize=14)
    fig.tight_layout()
    fig.savefig(caminho, dpi=130)
    plt.close(fig)


if __name__ == '__main__':
    objs = montar()
    pasta = os.path.join(caminhos.FABRICACAO, 'stl_bambu')
    cena = trimesh.Scene()
    for i, (nome, t) in enumerate(objs):
        cena.add_geometry(t, node_name=f'{nome}_{i + 1}', geom_name=f'{nome}_{i + 1}')
    cena.export(os.path.join(pasta, 'MESA_BAMBU_tudo.3mf'))
    trimesh.util.concatenate([t for _, t in objs]).export(os.path.join(pasta, 'MESA_BAMBU_tudo.stl'))
    render(objs, os.path.join(caminhos.FABRICACAO, 'renders', 'v4_20_mesa_bambu.png'))
    soltas = sorted(f for f in os.listdir(pasta) if f.startswith('V4-') and f.endswith('.stl'))
    with zipfile.ZipFile(os.path.join(pasta, 'TagAndGo_v4_STL.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
        for f in ['README.md'] + soltas:
            z.write(os.path.join(pasta, f), f)
    for nome, t in objs:
        lo, hi = t.bounds
        print(f'{nome:14s} x {lo[0]:5.1f}-{hi[0]:5.1f}  y {lo[1]:5.1f}-{hi[1]:5.1f}  altura {hi[2]:4.1f}')
    print('ok')
