"""Run from original/ after the optional complete image pipeline has created scores.npy."""
from audit import fonts, Z1, group
import numpy as np
from pathlib import Path
names=[f.stem.split('-')[0] for f in fonts[::2]]
assert names==['Arial','Consolas','Courier New','Georgia','Lucida Console','Times New Roman']
assert [f.stem for f in fonts]==[name+'-'+weight for name in names for weight in ['Bold','Regular']]
u=np.stack([group(Z1[:,:2],1,13,w)*1000 for w in ('VICTIMS','REMAINS')],axis=2)
reference=Path('../letter-templates.npz')
if reference.exists():
    np.testing.assert_allclose(np.load(reference,allow_pickle=False)['scores'],u,atol=.01)
    print('Per-template scores match the published array within 0.01 units.')
else:
    np.savez_compressed(reference,scores=u,fonts=names)
