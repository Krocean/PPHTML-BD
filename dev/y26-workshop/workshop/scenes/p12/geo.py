"""등불의 화면 자리를 잰다"""
import sys; sys.path[:0]=['/tmp/claude-0/s/062179889096/scratchpad/y26/k','/tmp/claude-0/s/062179889096/scratchpad/y26/assets','/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/p12']
import k26 as K, p12 as P, people, numpy as np, math
K.start(320,180,1); P.pose({}); m=people.me('stand',power=110.); m.location=P.at(P.ME); m.rotation_euler=(0,0,math.radians(-16)); print('FLAME px',K.px([people.lantern_pos(m)])[0], 'world', people.lantern_pos(m), 'cam', P.Q['loc'], P.Q['look'], P.Q['lens'])
