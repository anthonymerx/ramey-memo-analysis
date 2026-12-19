"""Recreate the tables in Mercer's Ramey Memo research note from the supplied arrays.
Python 3.9+, NumPy. Optionally give the path to Kaufman's original word list as an argument.
"""
from pathlib import Path
import csv, hashlib, json, io, sys, itertools
import numpy as np
from geometry import trace, prof, grid, groups
from validation import evaluate
from wording_checks import cross_checks
root = Path(__file__).resolve().parent
def save(name, fields, rows):
    stream=io.StringIO()
    w=csv.writer(stream,lineterminator='\n')
    w.writerow(fields.split())
    w.writerows(rows)
    output=stream.getvalue()
    path=root/name
    if path.exists():
        assert output==path.read_text(encoding='utf-8'), name
    else:
        path.write_bytes(output.encode('utf-8'))

def verify_spacing():
    images=np.load(root/'row-inputs.npz',allow_pickle=False)['luminance'].astype(float)
    L=[]; rows=[]; counts=[]
    for key,im in zip('AB',images):
        hits=[]
        for f in (.5,1.,2.):
            track=trace(im,f)
            for r,d in itertools.product([9,12,15],[26,29,32]):
                p=prof(im,track,r,d)
                x=grid(p)
                start=int(np.abs(x-930).argmin())
                for w in (9,12,15):
                    v,t,b=groups(x,p,w)
                    flags=np.array([a=='X' for a in b[start:start+52]])
                    hits.append(flags)
                    L.append([key,f,2*r+1,d,2*w+1,round(float(x[1]-x[0]),3),round(float(t),4),b[start:start+52]])
                    if (f,r,d,w)==(1,12,29,12):
                        rows.extend([[key,i+1,round(float(xx),2),round(float(z),4),round(float(t),4),
                                      'mark' if z>t else 'gap'] for i,(xx,z) in enumerate(zip(x[start:start+52],v[start:start+52]))])
        h=np.array(hits)
        assert h.shape==(81,52)
        local=h[:,22:33]
        for label,s,expected in [('Rudiak',' WRECK YOU ',[]),('Kirby',' MATERIAL Y',[29,32,33]),('Control',' STORY YOU ',[])]:
            mismatch=local!=np.array([q!=' ' for q in s])
            assert all((23+np.where(vec)[0]).tolist()==expected for vec in mismatch)
            print(key,label,'discordant positions in 23-33 for each of 81 settings',expected)
        counts.extend([[key,i+1,int(n),int(81-n)] for i,n in enumerate(h.sum(0))])
    save('spacing-settings.csv','copy smoothness height offset width pitch threshold positions_1_to_52',L)
    save('default-contrast.csv','copy position center_x contrast threshold class',rows)
    save('position-counts.csv','copy position mark gap',counts)
    print('Mark at cell 10, A and B:',counts[9][2],counts[61][2],'of 81')

def verify_letters():
    z=np.load(root/'letter-templates.npz',allow_pickle=False)
    u=z['scores'] # template, image, word (VICTIMS, REMAINS), letter position
    names=z['fonts'].tolist()
    assert u.shape==(36,2,2,7)
    details=json.loads((root/'shape-inputs.json').read_text())
    ref=np.array(details['score'])[:,0,13:20,:]
    for i,w in enumerate(('VICTIMS','REMAINS')):
        target=ref[:,np.arange(7),[ord(c)-65 for c in w]]
        np.testing.assert_array_equal(u[:,:,i,:].mean(0).round(2),target)
    delta=u[:,:,0,:]-u[:,:,1,:]
    byfont=[]
    for name in names+['All']:
        select=np.ones(36,dtype=bool) if name=='All' else np.tile(np.repeat(np.array(names)==name,2),3)
        a=delta[select]
        all7=a.mean((1,2))
        omit3=np.delete(a,2,axis=2).mean((1,2))
        byfont.append([name,len(a),round(float(all7.mean()),4),int((all7>0).sum()),round(float(omit3.mean()),4),int((omit3>0).sum())])
    save('font-sensitivity.csv','family settings full_delta full_favor_VICTIMS omit3_delta omit3_favor_VICTIMS',byfont)
    print('By typeface',byfont)
    leave=[]
    for j in range(8):
        v=u if not j else np.delete(u,j-1,axis=3)
        for tag,a in [('A',v[:,0:1]),('B',v[:,1:2]),('Pooled',v)]:
            values=a.mean((1,3))
            m=values.mean(0)
            ds=values[:,0]-values[:,1]
            assert not any(ds==0)
            leave.append([j if j else 'None',tag,*[round(float(k),4) for k in (m[0],m[1],m[0]-m[1])],int((ds>0).sum()),int((ds<0).sum())])
    save('letter-omissions.csv','omitted copy VICTIMS REMAINS difference favor_VICTIMS favor_REMAINS',leave)
    print('Omissions',leave[2::3])
    assert [r[0] for r in leave[2::3] if r[4]>0]==[3]
    assert (leave[2][-2:]==[11,25] and leave[11][-2:]==[36,0])
    tests=evaluate(details)[:5]
    save('unrestricted.csv','proposal highest_scoring_string letters_agree',
         [[t['phrase'],t['top'],t['agree']] for t in tests])
    assert sum(q['agree'] for q in tests)==8 and sum(len(q['phrase']) for q in tests)==29
    assert not any(q['top']==q['phrase'] for q in tests)
    wc=cross_checks(sys.argv[1] if len(sys.argv)>1 else None)
    save('word-comparisons.csv','line cell proposed score median at_least_as_high alternatives percent',wc)
    print('Verified',len(wc),'comparisons.')

if __name__=='__main__':
    if (root/'SHA256SUMS.txt').exists():
        for line in (root/'SHA256SUMS.txt').read_text().splitlines():
            h, name=line.split('  ',1)
            assert hashlib.sha256((root/name).read_bytes()).hexdigest()==h,name
    verify_spacing()
    verify_letters()
