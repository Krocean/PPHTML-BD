import sys; sys.path.insert(0, '/tmp/claude-0/s/062179889096/scratchpad/y26/tools'); import fonts as F
f = F.npm_file('@expo-google-fonts/noto-serif-kr'); print(f)
for x in sorted(f.parent.iterdir()): print(x.name, x.stat().st_size)
