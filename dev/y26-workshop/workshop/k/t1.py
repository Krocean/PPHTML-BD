import bpy, sys
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=1; s.render.resolution_x=64; s.render.resolution_y=36
vl=s.view_layers[0]; vl.use_pass_z=True; print('z',vl.use_pass_z,vl.name)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera=cam
bpy.ops.mesh.primitive_plane_add(size=6,location=(0,0,-5))
i=s.render.image_settings; print([e.identifier for e in i.bl_rna.properties['media_type'].enum_items]); i.media_type='MULTI_LAYER_IMAGE'; print(i.file_format)
i.file_format='OPEN_EXR_MULTILAYER'
import OpenEXR
for tag,setup in (('a',lambda:None),('b',lambda:setattr(s.render,'use_compositing',False)),('c',lambda:(setattr(s.cycles,'use_denoising',True)))):
    setup(); s.render.filepath=f'/dev/shm/t1{tag}.exr'; bpy.ops.render.render(write_still=True); print(tag,sorted(OpenEXR.File(f'/dev/shm/t1{tag}.exr',separate_channels=True).channels()))
