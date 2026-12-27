# quick Cycles look at a region: view.py x0 y0 x1 y1 season camx camy camh tx ty th out
import sys;from blend import *;import assets as A,world as Wd,region as R,math,time;from mathutils import Vector
a=sys.argv[1:];box=list(map(float,a[:4]));se=None if a[4]=='-' else int(a[4]);c=list(map(float,a[5:11]));out=a[11]
def worldlight(s,sky=(.50,.74,1.),e=.75,sun=3.8,rot=(.9,0,-.7),col=(1,.92,.80)):
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(*sky,1);b.inputs[1].default_value=e
    l=bpy.data.lights.new('s','SUN');l.energy=sun;l.angle=.02;l.color=col;o=bpy.data.objects.new('s',l);o.rotation_euler=rot;bpy.context.collection.objects.link(o)
if __name__=='__main__':
    t=time.time();s=scene(576,1024,24);w=Wd.get();r=R.Region(w,box,se);mt=mat('m');print('masks',time.time()-t)
    v,f,uv=r.ground(4);im=r.texture();from PIL import Image;import numpy as np;Image.fromarray((im[::-1]*255).astype('u1')).save('/tmp/claude-0/tex.png')
    g=M=R.M(v,f,'#fff',True);o=mesh('g',g);ul=o.data.uv_layers.new();ul.data.foreach_set('uv',uv[f].astype('f4').ravel())
    m=bpy.data.materials.new('g');m.use_nodes=True;n=m.node_tree.nodes;ti=n.new('ShaderNodeTexImage');ti.image=bpy.data.images.load('/tmp/claude-0/tex.png');m.node_tree.links.new(ti.outputs[0],n['Principled BSDF'].inputs[0]);n['Principled BSDF'].inputs['Roughness'].default_value=.9;o.data.materials.append(m)
    h,idx,_=r.houses(lambda x,y:math.hypot(x-c[0],y-c[1])<400);mesh('h',h,mt);print('houses',len(h.f),time.time()-t)
    wm=bpy.data.materials.new('w');wm.use_nodes=True;b=wm.node_tree.nodes['Principled BSDF'];b.inputs[0].default_value=(.02,.16,.22,1);b.inputs['Roughness'].default_value=.08
    q,ff=r.river();mesh('rv',R.M(q,ff,'#fff',True)).data.materials.append(wm)
    TR=r.trees();proto={}
    for k,x,y,z,sc,rt in TR:
        i=int(x*7)%3
        if (k,i) not in proto: proto[k,i]=mesh(k,A.TREES[k](i,2.),mt,False)
        o=bpy.data.objects.new('t',proto[k,i]);o.location=(x,y,z);o.scale=(sc,)*3;o.rotation_euler[2]=rt;bpy.context.collection.objects.link(o)
    print('trees',len(TR),time.time()-t);cm=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cm);bpy.context.collection.objects.link(co);z0=r.H(c[0],c[1])[0];co.location=(c[0],c[1],c[2]+z0);T=Vector((c[3],c[4],c[5]+z0));co.rotation_euler=(T-co.location).to_track_quat('-Z','Y').to_euler();cm.lens=26;cm.clip_end=9000;s.camera=co
    worldlight(s);s.render.filepath=out;bpy.ops.render.render(write_still=True);print('done',time.time()-t)
