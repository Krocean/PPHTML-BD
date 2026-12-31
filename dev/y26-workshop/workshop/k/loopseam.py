"""loopseam: 되풀이 영화의 끝을 처음에 매끈하게 붙인다.   P k/loopseam.py l01 [--k 30] [--try]
첫 그림은 열쇠라 멈춰 있는 것들의 질감(유리 조각, 벽)이 앞 그림들과 조금 다르다. 그래서 되풀이할 때마다 화면이 한 번 움찔한다.
멈춰 있는 곳에서만, 그 차이를 마지막 k장에 조금씩 나누어 더해 둔다(말과 불티처럼 움직이는 곳은 그대로). 원본은 film/raw/<이름>.mp4 에 남긴다"""
import os, shutil, subprocess, sys, numpy as np, cv2
Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; n = sys.argv[1]; K = int(sys.argv[sys.argv.index('--k') + 1]) if '--k' in sys.argv else 30
f = f'{Y}/film/{n}.mp4'; raw = f'{Y}/film/raw/{n}.mp4'; os.makedirs(os.path.dirname(raw), exist_ok=True)
if not os.path.exists(raw): shutil.copy2(f, raw)
W, H, r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height,r_frame_rate', '-of', 'csv=p=0', raw], capture_output=True, text=True).stdout.strip().split(','); W, H = int(W), int(H)
b = subprocess.run(['ffmpeg', '-v', 'error', '-i', raw, '-vf', 'scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int,format=bgr24', '-f', 'rawvideo', '-'], capture_output=True).stdout
L = np.frombuffer(b, np.uint8).reshape(-1, H, W, 3).copy(); N = len(L); g = lambda i: L[i % N].astype(np.float32); mx = lambda a: np.abs(a).max(2)
E = g(N) - g(N - 1) - .5 * (g(N - 1) - g(N - 2) + g(N + 1) - g(N))                       # 저절로 바뀌는 몫(말의 불빛)을 뺀, 이음새에서만 튀는 몫
move = np.maximum.reduce([cv2.GaussianBlur(mx(g(i) - g(i - 1)), (0, 0), 2.2) for i in (N - 2, N - 1, N + 1, N + 2)]); still = np.clip((13. - move) / 6., 0, 1)       # 이음새 앞뒤의 두 장씩에서 거의 멈춰 있는 곳(이음새에서 튀는 것은 세지 않는다)
still = cv2.GaussianBlur(cv2.erode(still, np.ones((7, 7))), (0, 0), 2.)[..., None]; E = np.clip(E, -45, 45) * still; print('튀는 몫의 평균', round(float(np.abs(E).mean()), 2), ' 멈춘 넓이', round(float(still.mean()) * 100), '%')
def seam(): return [round(float(np.abs(g(i + 1) - g(i)).mean()), 2) for i in (N - 3, N - 2, N - 1, N, N + 1)]
print('앞', seam())
for k in range(K):                                                                       # k = 0 이 마지막 그림
    i = N - 1 - k; w = 1 - k / K; w = w * w * (3 - 2 * w); here = np.clip((16. - cv2.GaussianBlur(mx(g(i) - g(i - 1)), (0, 0), 2.2)) / 7., 0, 1)[..., None] if k > 2 else 1.; L[i] = np.uint8(np.clip(g(i) + E * w * here + .5, 0, 255))
print('뒤', seam())
if '--try' not in sys.argv:
    o = f'{Y}/film/raw/{n}-new.mp4'; p = subprocess.Popen(['nice', '-n', '5', 'ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', r, '-i', '-', '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'medium', '-crf', '12', '-bf', '0', '-refs', '2', '-g', '9999', '-keyint_min', '9999', '-sc_threshold', '0', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-movflags', '+faststart', o], stdin=subprocess.PIPE)
    for a in L: p.stdin.write(a.tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(o, f); print(f, N, '장', round(os.path.getsize(f) / 1e6, 1), 'MB')
