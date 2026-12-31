"""i01end: 여는 영화의 새 끝(5.4초부터)만 다시 그린다. 그리는 줄(line.py)에서 부르려고 둔 덮개. 다 되면 bash k/i01join.sh 로 앞과 잇는다"""
import os, sys, subprocess
Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'
sys.exit(subprocess.run([sys.executable, f'{Y}/scenes/i01/i01.py', '--final', '--spp', '8', '--crf', '17', '--dir', f'{Y}/film/i01end-1600-8-60', '--out', f'{Y}/film/i01end', '--resume'], cwd=Y, env={**os.environ, 'I01_END': '1', 'FILM_NOLOCK': '1'}).returncode)
