import sys;from blend import *;from assets import *;import math
which=sys.argv[1];out=sys.argv[2];s=scene(1500,1000 if which!='chars' else 900,24);mt=mat('m',.7,.3)
def put(m,x,y=0,z=0,k=1,rz=0): o=mesh('a',m,mt);o.location=(x,y,z);o.scale=(k,)*3;o.rotation_euler[2]=rz;return o
def cam(p,t,f=60):
    from mathutils import Vector
    c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);bpy.context.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();c.lens=f;s.camera=o;c.clip_end=5000
if which=='chars':
    h=hero();b=M()
    for k,(m,p) in h.items():
        q=m.copy()
        if k=='wingR':q.R('y',35)
        if k=='wingL':q.R('y',-35)
        b.add(q.T(*p))
    put(b,-3.1,0,0,1.15);put(b,-4.6,.5,0,1.15,math.pi*.8)
    for i,f in enumerate((sakura,kurage,kuri,yuki)):
        m,(a,hp)=f();put(m.copy().add(a),-1.6+i*1.25,0,.1);put(m.copy().add(hp),-1.6+i*1.25,2.0,1.05,1,.15)
    m,(a,hp)=dragon_head();put(m.copy().add(a),3.7,0,.0,1.25,-.3);put(m.copy().add(hp),4.6,2,1.2,1.2,.2);put(otedama(),-2.2,-.9,.2);cam((0,-11,2.2),(0,0,.95),46)
elif which=='trees':
    for i,(k,f) in enumerate(TREES.items()): put(f(1),-3.6+i*1.2,0,0,1.1)
    put(sunflower(),4.4,-.6,0,.7);put(bush(['#57a844','#3f8f3a'],1),5,-.6,0,.5);cam((.4,-11,1.8),(.4,0,.5),42)
else:
    put(candle(),-46);put(torii(),-22,-14);put(gate(),-4);put(hall(),32,10,0,.9,.5);put(hall(snow=True),70,20,0,.9,.5);put(train(),-14,-24,0,1,1.2);put(station(),8,-34,0,.6,-.2);put(boat(),-34,-26,0,1.2,.8);put(bigstation(),20,60,0,1);cam((-10,-150,45),(8,0,16),52)
g=put(M([(-500,-500,0),(500,-500,0),(500,500,0),(-500,500,0)],[[0,1,2],[0,2,3]],'#cfe0d2'),0)
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.75,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.7
l=bpy.data.lights.new('s','SUN');l.energy=3.6;l.angle=.03;l.color=(1,.94,.84);o=bpy.data.objects.new('s',l);o.rotation_euler=(.85,.15,-.6);bpy.context.collection.objects.link(o)
s.render.filepath=out;bpy.ops.render.render(write_still=True)
