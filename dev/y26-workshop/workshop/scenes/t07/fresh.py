"""fresh.py <t06|t07> <out|in|all> [keys] : 내 시험 폴더의 이어 놓은 장(fr)을 지운다. keys 를 주면 열쇠 그림도"""
import sys, glob, os
n, s = sys.argv[1], sys.argv[2]; assert n in ('t06', 't07') and s in ('out', 'in', 'all', 'hill', 'leap', 'land', 'yard', 'dive', 'hull', 'rest'); D = f'/tmp/claude-0/s/062179889096/scratchpad/y26/film/{n}-480-6-15'
for d in ('fr', *(['keys'] if 'keys' in sys.argv else [])):
    f = glob.glob(f'{D}/{d}/{"" if s == "all" else s + "-"}*.npz'); [os.remove(x) for x in f]; print(d, len(f), '지움')
