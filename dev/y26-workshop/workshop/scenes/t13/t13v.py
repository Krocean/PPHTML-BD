"""t13 에서 커진 탐사선 곁을 지나는 0.25초만 60장/초로 이어 본다(시험용): python t13v.py --keymul 1 --fps 60"""
from t13 import *
SHOTS = {'dive': dict(SHOTS['dive'], t=(1.375, 1.625))}
if __name__ == '__main__': FL.main(globals())
