# try19.py : the switches of the logged pack: which way keeps a hidden page awake (t: its title changes, a: a second of noise that nobody hears), page by page; what held every page up in the first four seconds ('turn'), and the notes 9.6 s after every arrival
import json; A = {1: 'ta', 2: 't', 3: 'a', 4: 'ta', 5: '', 6: 't', 7: 'a', 8: 'ta', 9: '', 10: 't', 11: 'a', 12: 'ta', 13: 't'}
print(json.dumps({str(k): {'turn': True, 'awake': A[k], 'notes': [12000, 12000, 12000] if k == 1 else [92000, 92000] if k == 13 else [9600, 9600]} for k in range(1, 14)}))
