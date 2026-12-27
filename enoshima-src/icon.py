"""data/load.png: Piro on a transparent ground, shown while a stage loads"""
import sys;from blend import *;import assets as A,math
s=scene(360,300,48);s.render.film_transparent=True;s.render.image_settings.color_mode='RGBA';s.view_settings.view_transform='Khronos PBR Neutral'
m=mat('soft',.55,.3);r=bpy.data.objects.new('r',None);bpy.context.collection.objects.link(r)
for k,(q,p) in A.hero().items(): o=mesh(k,q,m);o.location=p;o.parent=r;o.rotation_euler=(0,{'wingR':-.35,'wingL':.35}.get(k,0),0)
r.rotation_euler=(0,0,.35)
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.85,.93,1,1)
d=bpy.data.lights.new('s','SUN');d.energy=3.2;d.angle=.2;o=bpy.data.objects.new('s',d);o.rotation_euler=(.8,0,-.5);bpy.context.collection.objects.link(o)
c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));bpy.context.collection.objects.link(c);c.location=(0,-9,1.0);c.rotation_euler=(math.radians(88),0,0);c.data.lens=70;s.camera=c;s.render.filepath=sys.argv[1];bpy.ops.render.render(write_still=True)
