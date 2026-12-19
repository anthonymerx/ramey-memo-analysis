"""Compare proposed words and measure the disputed joins. Python 3 and NumPy.
Use no arguments for the published, precomputed comparison distributions.
Pass a path to google-10000-english.txt to reconstruct them from the list.
"""
import sys, csv, hashlib, json
from pathlib import Path
import numpy as np
from geometry import threshold
root=Path(__file__).resolve().parent
words_hash='9c965d384526facc59260e94f8ccff1582633fa385004abe1455ed457062acbc'
cases=[(2,13,'VICTIMS REMAINS DETAILS'),(2,28,'WRECK STORY'),(2,34,'YOU'),
       (2,38,'FORWARDED'),(2,48,'TO'),(2,51,'THE'),(3,7,'FORT'),(3,12,'WORTH'),
       (4,14,'DISC DISK'),(5,40,'AT'),(5,43,'ROSWELL'),(6,38,'OF'),(6,41,'STORY'),
       (7,25,'OF'),(7,28,'WEATHER'),(7,36,'BALLOONS'),(7,45,'WHICH WOULD'),
       (7,51,'WERE HAVE WORK'),(8,16,'LAND'),(8,31,'CREWS')]
def ix(line):
    return [2,3,4,5,6,7,8,10].index(line)
def cross_checks(lexicon=None,save=False):
    frozen=json.loads((root/'shape-inputs.json').read_text())
    # The public input has two decimals. Integer sums make ties exact.
    rates=np.rint(np.array(frozen['score'])*100).astype(np.int64).sum(0)
    if lexicon:
        words=Path(lexicon).read_text(encoding='utf8').lower().strip().splitlines()
        assert len(set(words))==len(words)==10000
        assert hashlib.sha256(('\n'.join(words)+'\n').encode()).hexdigest()==words_hash
        words=[w.upper() for w in words]
    if not save:
        baseline=np.load(root/'reference-scores.npz',allow_pickle=False)
    samples={}
    rows=[]
    for line,j,options in cases:
        for w in options.split():
            m=len(w)
            tile=rates[ix(line),j:j+m]
            def score(s):return sum(int(tile[i,ord(c)-65]) for i,c in enumerate(s))
            key='L%d_cell%d_%s'%(line,j,w)
            val=score(w)
            if lexicon:
                pool=np.array(sorted(score(s) for s in words if len(s)==m and s!=w),dtype=np.int32)
                samples[key]=pool
                if not save:np.testing.assert_array_equal(pool,baseline[key])
            else:pool=baseline[key]
            count=int((pool>=val).sum())
            rows.append([line,j,w,round(val/(200*m),4),round(float(np.median(pool)/(200*m)),4),
                         count,len(pool),round(100*count/len(pool),4)])
    if save:np.savez_compressed(root/'reference-scores.npz',**samples)
    return rows

def joins():
    D=json.loads((root/'shape-inputs.json').read_text())
    # All coordinates in this test refer to the legacy shape model grid.
    # The paper's line-2 figure instead uses the automatically fitted grid.
    lines={}
    out=[]
    for no,first,last in [(4,12,55),(5,0,43),(6,37,46),(7,24,44),(10,36,43)]:
        i=ix(no)
        x=np.rint(D['X'][i])
        valid=(x>=D['lines'][i][0][0]+24)&(x<D['lines'][i][-1][0]-24)
        for scan in (0,1):
            v=np.array(D['density'][scan][i])
            cut=threshold(v[valid])
            bits=''.join('X' if value>cut else '-' for value in v)
            lines[scan,no]=bits
            out.append(['AB'[scan],no,first,last,round(float(cut),4),bits[first:last+1]])
    for s in (0,1):
        assert lines[s,4][12:20]=='-XXXXXX-'
        assert lines[s,4].rindex('X')==53
        assert lines[s,5][39:43]=='-XX-'
        assert lines[s,6][37:47]=='-XX-XXXXX-'
        assert lines[s,7][24:45]=='-XX-XXXXXXX-XXXXXXXX-'
        assert lines[s,10][36:44]=='-XXXXXX-'
    # Intervening passage in the author's requested hypothetical version.
    bridge=('have been instructed to prepare it for shipment by air. '
            'Arrangements are being made to assist with the flights')
    # Line 4 cells 20..53, a single separator and line 5 cells 0..38.
    # The first and last blanks next to the anchors are omitted in both counts.
    mapped=(53-20+1)+1+(38-0+1)
    assert len(bridge)==110 and mapped==74
    print('Internal characters in prior speculative bridge',len(bridge),'mapped slots',mapped)
    return out

def write_table(file,columns,rows):
    with (root/file).open('w',newline='') as f:
        w=csv.writer(f);w.writerow(columns.split());w.writerows(rows)

if __name__=='__main__':
    vals=cross_checks(sys.argv[1] if len(sys.argv)>1 else None)
    write_table('rerun-word-controls.csv','line start_index word score median_control at_least_as_high alternatives percent',vals)
    for row in vals:print(*row)
    write_table('rerun-joins.csv','image line first_index last_index cutoff marks_X_spaces_dash',joins())
