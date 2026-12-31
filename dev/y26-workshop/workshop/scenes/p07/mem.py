import sys, os, resource, ctypes; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; n=sys.argv[1]; sys.path[:0]=[Y+'/scenes/'+n,Y+'/k',Y+'/assets']
import k26 as K, importlib, numpy as np, bpy
P=importlib.import_module(n)
def rss(tag):
    ctypes.CDLL('libc.so.6').malloc_trim(0); r=[int(l.split()[1])//1024 for l in open('/proc/self/status') if l.startswith('VmRSS')][0]; print(f'{tag:14s} rss {r} MB  peak {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024} MB',flush=True)
rss('import'); K.start(480,270,1,threads=1,**P.START); 
if n=='p07':
    import kit; o0=P.skin_data; S={}
S=P.build(); rss('build'); P.pose(S,0.); K.shoot(); rss('render')
print(sorted([(len(o.data.vertices),o.name) for o in bpy.data.objects if o.type=='MESH'],reverse=True)[:8]); print([(i.name,i.size[:],i.is_float) for i in bpy.data.images])
