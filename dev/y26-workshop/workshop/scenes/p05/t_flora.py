import sys; sys.path[:0]=['/tmp/claude-0/s/062179889096/scratchpad/y26/k','/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/p05']
import k26 as K, flora, bpy
K.start(640,360,16,threads=2,world=(.20,.24,.30))
A=flora.pine('A',4,7.6,(1.0,-.2),.22,12,.40,2.6); B=flora.pine('B',9,6.4,(-.7,.3),.17,10,.46,2.2,pads=4,shoots=34,needles=16,rad=.0045); B.location=(6,1,0); C=flora.azalea('C'); C.location=(2.8,-5,0)
print(A['strands'],B['strands']); bpy.ops.mesh.primitive_plane_add(size=60); K.light('SUN',(0,0,0),(-.6,-.3,-.6),e=2.5,size=3); K.camera((2.5,-14,2.2),(2.5,0,3.8),lens=42); L=K.shoot(); K.save(K.finish(L['rgb'],vignette=0),'_f1.jpg'); print(L['sec'])
