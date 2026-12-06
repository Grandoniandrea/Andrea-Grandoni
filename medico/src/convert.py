import sys, re, numpy as np, trimesh, fast_simplification, json
sys.path.insert(0,'.')
from classify import classify
STL=sys.argv[2] if len(sys.argv)>2 else '/home/user/kevin-mattheus-moerman/bodyparts3d/assets/BodyParts3D_data/stl/'
R=float(sys.argv[1]) if len(sys.argv)>1 else 0.012
groups={}
for l in open('../names.txt'):
    p=l.split(None,3); fid=p[0]; n=p[3].strip(); g=classify(n)
    m=trimesh.load(STL+fid+'.stl', force='mesh')
    f=len(m.faces)
    cap = 45000 if g=='pelle' else 12000
    tgt=int(min(cap, max(min(f,250), f*R)))
    if tgt < f*0.95:
        v,fa=fast_simplification.simplify(m.vertices.astype(np.float32), m.faces.astype(np.int32), target_reduction=1-tgt/f)
        m=trimesh.Trimesh(v,fa)
    groups.setdefault(g,[]).append(m)
scene=trimesh.Scene(); tot=0
for g,ms in groups.items():
    m=trimesh.util.concatenate(ms); m.merge_vertices()
    v=m.vertices.copy(); m.vertices=np.c_[v[:,0], v[:,2], -v[:,1]]*0.001  # mm->m, z-up -> y-up
    tot+=len(m.faces)
    scene.add_geometry(m, node_name=g, geom_name=g)
print('triangoli', tot)
scene.export('corpo-raw.glb')
