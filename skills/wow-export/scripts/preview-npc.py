import json, struct, sys
from pathlib import Path
import numpy as np
from PIL import Image
obj=Path(sys.argv[1]).resolve(); out=obj.parent
name=obj.stem
glb=(out/(name+".glb")).read_bytes()
magic,v,size,n,kind=struct.unpack_from("<4sIIII",glb)
assert magic==b"glTF" and v==2 and size==len(glb)
g=json.loads(glb[20:20+n])
assert g["meshes"] and g.get("images") and all("bufferView" in im for im in g["images"])
vertices=[]; texcoords=[]; faces=[]; mats={}
for line in (out/(name+".mtl")).read_text("utf8").splitlines():
    bits=line.split()
    if not bits: continue
    if bits[0]=="newmtl": mat=bits[1]
    if bits[0]=="map_Kd": mats[mat]=np.asarray(Image.open(out/line.partition(' ')[2].strip()).convert("RGBA"))
for line in (out/(name+".obj")).read_text("utf8").splitlines():
    bits=line.split()
    if not bits: continue
    if bits[0]=="v": vertices.append([float(x) for x in bits[1:4]])
    if bits[0]=="vt": texcoords.append([float(x) for x in bits[1:3]])
    if bits[0]=="usemtl": mat=bits[1]
    if bits[0]=="f": faces.append((mat,np.array([[int(x)-1 for x in t.split("/")[:2]] for t in bits[1:]])))
P=np.array(vertices); UV=np.array(texcoords)
def draw(direction):
    view=np.array(direction,dtype=float);view/=np.linalg.norm(view)
    right=np.cross([0,1,0],view);right/=np.linalg.norm(right)
    up=np.cross(view,right)
    xyz=P @ np.array([right,-up,view]).T
    size=560; scale=(size-52)/np.ptp(xyz[:,:2],axis=0).max()
    xyz[:,:2]=(xyz[:,:2]-(xyz[:,:2].min(0)+xyz[:,:2].max(0))/2)*scale+size/2
    canvas=np.zeros((size,size,3),np.uint8)+34
    depth=np.full((size,size),-np.inf)
    for mat,idx in faces:
        xy=xyz[idx[:,0]]
        a,b,c=xy
        lo=np.maximum(0,np.floor(xy[:,:2].min(0)).astype(int));hi=np.minimum(size-1,np.ceil(xy[:,:2].max(0)).astype(int))
        X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1)+.5,np.arange(lo[1],hi[1]+1)+.5)
        det=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(det)<1e-7:continue
        u=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/det
        v=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/det; w=1-u-v
        z=u*a[2]+v*b[2]+w*c[2];sl=np.s_[lo[1]:hi[1]+1,lo[0]:hi[0]+1]
        uv=UV[idx[:,1]]
        tex=mats[mat];h,tw=tex.shape[:2]
        tx=((u*uv[0,0]+v*uv[1,0]+w*uv[2,0])*tw).astype(int)%tw
        ty=((1-u*uv[0,1]-v*uv[1,1]-w*uv[2,1])*h).astype(int)%h
        col=tex[ty,tx]; mask=(u>=0)&(v>=0)&(w>=0)&(z>depth[sl])&(col[:,:,3]>20)
        norm=np.cross(P[idx[1,0]]-P[idx[0,0]],P[idx[2,0]]-P[idx[0,0]])
        light=.84+.25*abs(np.dot(norm,np.array([.4,.8,.4]))/(np.linalg.norm(norm)+1e-9))
        canvas[sl][mask]=np.clip(col[:,:,:3][mask]*light,0,255);depth[sl][mask]=z[mask]
    return canvas
Image.fromarray(np.hstack([draw([1,.22,.58]),draw([-.7,.18,1])])).save(out/"模型预览.jpg",quality=93)
print(len(faces),"triangles",len(g["images"]),"embedded images",set(mat for mat,_ in faces))

