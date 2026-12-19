import sys,json
import numpy as np
from pathlib import Path
sys.path.insert(0,str(Path.cwd().parent))
from geometry import band
A=np.fromfile('memo.jpg.raw','u1').reshape(970,2976,3)[:,:,0]
B=np.fromfile('fig81.jpg.raw','u1').reshape(3300,2200,3)[:,:,0]
r=band(A,B,json.load(open('mapping.json')))
ref=np.load('../row-inputs.npz',allow_pickle=False)['luminance']
print('Sample equality',np.mean(r==ref))
s=json.load(open('audit.json'))
orig=json.load(open('../shape-inputs.json'))
for name in ['density','score']:
 print(name,'max absolute change',np.max(np.abs(np.array(s[name])-np.array(orig[name]))))
