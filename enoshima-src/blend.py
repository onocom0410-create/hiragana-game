import bpy,numpy as np
def scene(w=540,h=960,spp=16):
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.05
    c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=4;c.diffuse_bounces=2;c.glossy_bounces=2;c.transmission_bounces=2;c.caustics_reflective=False;c.caustics_refractive=False;c.sample_clamp_indirect=4
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.use_persistent_data=True;s.render.threads_mode='FIXED';s.render.threads=4
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.render.image_settings.file_format='PNG';return s
def mat(name,rough=.85,spec=.25,grain=0.,emit=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF']
    a=n.new('ShaderNodeAttribute');a.attribute_name='Col';b.inputs['Roughness'].default_value=rough;b.inputs['Specular IOR Level'].default_value=spec
    l.new(a.outputs['Color'],b.inputs['Base Color'])
    if emit: l.new(a.outputs['Color'],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=emit
    if grain:
        t=n.new('ShaderNodeTexCoord');q=n.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=grain;q.inputs['Detail'].default_value=2;bp=n.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.25;bp.inputs['Distance'].default_value=.15
        l.new(t.outputs['Object'],q.inputs['Vector']);l.new(q.outputs['Fac'],bp.inputs['Height']);l.new(bp.outputs['Normal'],b.inputs['Normal'])
    return m
def lin(c): c=np.asarray(c);return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def mesh(name,m,mt=None,link=True):
    me=bpy.data.meshes.new(name);nf=len(m.f);me.vertices.add(len(m.v));me.vertices.foreach_set('co',m.v.astype('f4').ravel());me.loops.add(nf*3);me.loops.foreach_set('vertex_index',m.f.astype('i4').ravel())
    me.polygons.add(nf);me.polygons.foreach_set('loop_start',np.arange(0,nf*3,3,dtype='i4'))
    me.update(calc_edges=True);me.polygons.foreach_set('use_smooth',m.s.astype(bool))
    a=me.color_attributes.new('Col','FLOAT_COLOR','CORNER');a.data.foreach_set('color',np.c_[np.repeat(lin(m.c),3,0),np.ones(nf*3)].astype('f4').ravel())
    if mt: me.materials.append(mt)
    if not link: return me
    o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);return o
