import sys; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes/p07']
import numpy as np, p07 as P, grass
q=np.array([(-7.4, 1.6, 5.6, .20, 2.9, .8), (-8.8, 3.4, 6.6, .16, 3.0, .7), (7.6, 1.6, 6.2, .20, .3, .9), (9.2, 3.6, 7.0, .14, .1, .8), (10.6, .8, 2.3, .30, -.2, 1.0), (-10.4, .4, 5.2, .28, 3.3, 1.0), (-3.4, 8.2, 5.2, .18, 2.0, .7), (4.4, 8.6, 5.6, .18, 1.0, .8), (12.6, 4.6, 2.3, .18, .5, .7)])
B=P.MEAT[:2]+q[:,:2]; V,Fc,at,tip,C=grass.blades(B,q[:,2],np.full(9,.40),q[:,3],q[:,4],q[:,5],seg=20,seed=7)
for i in range(9):
    d=C[i]-P.CAMP; z=d@P.FW; x=P.CIRCLE[0]+P.F*(d@P.RT)/z; y=P.CIRCLE[1]-P.F*(d@P.UP)/z; print(i,'밑',x[0].round(),y[0].round(),'끝',x[-1].round(),y[-1].round(),'가운데',x[10].round(),y[10].round())
