"""c11-coin 의 문이 열린 장면만 다시 굽기(나머지 장은 그대로 둔다)"""
import sys, runpy; sys.argv = ['c11-coin.py', '--full', '--fast', '--resume']; runpy.run_path('c11-coin.py', run_name='__main__')
