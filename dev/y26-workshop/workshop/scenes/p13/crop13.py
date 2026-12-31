"""바다의 한 자리만 크게: python crop13.py out.jpg 폭 표본 x0,y0,x1,y1 [해의 세기]"""
import sys; Y='/tmp/claude-0/s/062179889096/scratchpad/y26/'; sys.path[:0]=[Y+d for d in ('k','assets','scenes/p13')]
import k26 as K, sea as Q, numpy as np, bpy, cv2
o, W, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); x0,y0,x1,y1 = map(float, sys.argv[4].split(',')); K.start(W, W*9//16, spp, threads=2, **getattr(Q,'START',{})); S = Q.build(); Q.pose(S)
if len(sys.argv) > 5: S['key'].data.energy = float(sys.argv[5])
dg = bpy.context.evaluated_depsgraph_get(); print('key', S['key'].evaluated_get(dg).data.energy, 'rim', S['rim'].evaluated_get(dg).data.energy)
r = K.SC().render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0/1280, x1/1280, 1-y1/720, 1-y0/720; L = K.shoot(); h, w = L['z'].shape
im = np.clip(K.finish(L['rgb'].astype(np.float32), **Q.LOOK), 0, 1); cv2.imwrite(o, (im[..., ::-1]*255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95]); print('sec', round(L['sec'],1), im.shape)
