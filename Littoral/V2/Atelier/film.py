from pathlib import Path
import bpy,math,random,sys,os,time
from math import sin,cos,tan,pi,tau,sqrt,exp,radians,atan2,acos,floor
from mathutils import Vector as V,Matrix as M,Quaternion as Q,noise, Euler
import numpy as np
start=time.time()
here=Path(__file__).parent.resolve()
proj=here.parent
root=proj.parents[1]
src=root/'Etude/Stilt-Echassier.blend'
args=sys.argv[sys.argv.index('--')+1:]
def run(name):exec((here/(name+'.py')).read_text(encoding='utf-8-sig'),globals())
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name='STILT   /   La grève   •   V2'
sc.unit_settings.system='METRIC'
bpy.context.preferences.filepaths.save_version=0
bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
FPS=24;N=600
sc.frame_start=1;sc.frame_end=N;sc.render.fps=FPS
X,Y,Z,O=[V(v) for v in [(1,0,0),(0,1,0),(0,0,1),(0,0,0)]]
def clip(t,a=0,b=1):return min(b,max(a,t))
def mix(a,b,x):return a+(b-a)*x
def ease(t):t=clip(t);return t*t*(3-2*t)
def sstep(a,b,x):return ease((x-a)/(b-a))
def unit(v):return v.normalized()
def col(name,par=None):
    k=bpy.data.collections.new(name)
    (par if par else sc.collection).children.link(k)
    return k
def obj(name,data,c):
    o=bpy.data.objects.new(name,data);c.objects.link(o);return o
def mesh(name,verts,faces,mats,c,ids=None,smooth=True):
    me=bpy.data.meshes.new(name)
    me.from_pydata(verts,[],faces)
    for ma in mats:me.materials.append(ma)
    if ids is not None:me.polygons.foreach_set('material_index',ids)
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(faces))
    me.update();return obj(name,me,c)
def instance(original,p,sz,rot,c,n=''):
    o=obj(n or original.name,original.data,c)
    o.location=p;o.rotation_euler=rot;o.scale=sz
    return o
def spline(vec,t):
    t=clip(t)*(len(vec)-1);i=min(len(vec)-2,int(t));u=t-i
    p,q,r,s=vec[max(i-1,0)],vec[i],vec[i+1],vec[min(len(vec)-1,i+2)]
    return q+((r-p)+(2*p-5*q+4*r-s+(3*(q-r)+s-p)*u)*u)*(.5*u)
def tube(buf,p,q,rr,ma,n=10,r2=None):
    if r2 is None:r2=rr
    d=unit(q-p);e=unit(d.cross(Z if abs(d.z)<.987 else X));h=d.cross(e)
    vs,fs,ms=buf;k=len(vs)
    for t,w in [(p,rr),(q,r2)]:
        vs.extend([t+(e*cos(j*tau/n)+h*sin(j*tau/n))*w for j in range(n)])
    for i in range(n):
        j=(i+1)%n;fs.append((k+i,k+j,k+j+n,k+i+n));ms.append(ma)
    fs.extend([tuple(range(k+n-1,k-1,-1)),tuple(range(k+n,k+n*2))]);ms.extend([ma,ma])
def sphere(buf,p,rr,ma,n=10,aspect=1):
    vs,fs,ms=buf;k=len(vs);l=max(n//2,5)
    for j in range(l+1):
        a=pi*(j/l-.5)
        for i in range(n):
            t=tau*i/n;vs.append(p+V((cos(t)*cos(a),sin(t)*cos(a),sin(a)*aspect))*rr)
    for j in range(l):
        for i in range(n):
            a=k+j*n+i;b=k+j*n+(i+1)%n;fs.append((a,b,b+n,a+n));ms.append(ma)
def batch():return ([],[],[])
def finish(buf,n,mats,c,smooth=True):
    return mesh(n,buf[0],buf[1],mats,c,buf[2],smooth)
def insert(o,path,f):o.keyframe_insert(data_path=path,frame=f)
with bpy.data.libraries.load(str(src)) as (fr,to):to.collections=['STILT   /   Échassier']
walker=to.collections[0];sc.collection.children.link(walker)
walker.name='01   /   Stilt • Marche'
rig=next(o for o in walker.all_objects if o.type=='ARMATURE')
rig.name='STILT   /   Marche au sol'
bpy.context.view_layer.update()
if walker.asset_data: walker.asset_clear()
mats=sorted(list(bpy.data.materials),key=lambda x:x.name)
for mat in mats:
    if mat.asset_data:mat.asset_clear()
    shader=mat.node_tree.nodes.get('Principled BSDF')
    if mat in mats[:4]:
        shader.inputs['Coat Weight'].default_value=.56;shader.inputs['Coat Roughness'].default_value=.115
    if mat==mats[14]:shader.inputs['Emission Strength'].default_value=15
    if mat==mats[13]:shader.inputs['Emission Strength'].default_value=6
random.seed(288)
run('marche')
for name in ['monde','littoral','epaves','ouverture','cadre','controle','pluie','greve','sortie']:
    if (here/(name+'.py')).exists():run(name)

