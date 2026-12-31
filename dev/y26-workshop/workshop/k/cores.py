"""cores: 지금 네 코어를 얼마나 쓰는지 1초마다 재서 한 줄로 보인다.  P cores.py 초"""
import sys, time
def rd(): v = list(map(int, open('/proc/stat').readline().split()[1:])); return sum(v[:8]), v[3] + v[4], v[7]
n = int(sys.argv[1]); a = rd(); L = []
for i in range(n):
    time.sleep(1); b = rd(); d = b[0] - a[0]; L.append(4 * (1 - (b[1] - a[1]) / max(d, 1))); a = b
print(''.join('.1234'[min(4, int(round(x)))] for x in L)); print(f'평균 {sum(L)/len(L):.2f} 코어')
