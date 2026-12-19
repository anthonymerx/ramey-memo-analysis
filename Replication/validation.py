"""Validation of the original exploratory similarity scores in the Ramey study."""
from pathlib import Path
import numpy as np, json, csv
root=Path(__file__).resolve().parent
alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
cases=[(1,7,'FORT'),(1,12,'WORTH'),(4,41,'STORY'),(5,28,'WEATHER'),(5,36,'BALLOONS'),
       (0,13,'VICTIMS'),(0,13,'REMAINS'),(0,13,'FINDING'),(0,13,'VIEWING'),(0,13,'VIOLINS'),(0,13,'FISHING'),
       (0,28,'WRECK'),(2,14,'DISC'),(2,14,'DISK'),(3,43,'ROSWELL'),(6,16,'LAND'),(7,37,'TEMPLE')]
def evaluate(payload):
    scores=np.array(payload['score']).mean(0)
    darkness=np.array(payload['density'])
    levels=(darkness[0]+.47*darkness[1])/2
    xx=np.array(payload['X'])
    lines=payload['lines']
    ok=np.array([(xx[l].round()>=a[0][0]+24)&(xx[l].round()<a[-1][0]-24) for l,a in enumerate(lines)])
    rows=[]
    for line,j,w in cases:
        ix=np.array([alphabet.index(c) for c in w]); k=np.arange(len(w))
        tile=scores[line,j+k,:]
        top=''.join(alphabet[i] for i in tile.argmax(1))
        greater=(tile>tile[k,ix][:,None]).sum(1)
        actual=tile[k,ix].mean()
        other=[]
        for thresh in [12,15,18]:
            eligible=(levels>thresh)&ok
            v,u=np.where(np.lib.stride_tricks.sliding_window_view(eligible,len(w),axis=1).all(-1))
            test=scores[v[:,None],u[:,None]+k,ix].mean(-1)
            included=bool(np.any((v==line)&(u==j)))
            other.append(dict(above=int(np.sum(test>actual+1e-6)),n=int(len(v)),included=included))
        rows.append(dict(phrase=w,top=top,agree=int(sum(greater==0)),singleBetter=int(sum(greater)),totalAlternatives=int(25*len(w)),score=round(float(actual),2),rank=(greater+1).tolist(),locations=other))
    return rows
def write_csv(rows,path):
    with open(path,'w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['test_word','unconstrained','matching_letters','better_one_letter_changes','possible_changes','shape_score','rank_by_position','better_spans_at_15','all_spans_at_15'])
        for r in rows:
            w.writerow([r['phrase'],r['top'],r['agree'],r['singleBetter'],r['totalAlternatives'],r['score'],' '.join(map(str,r['rank'])),r['locations'][1]['above'],r['locations'][1]['n']])
if __name__=='__main__':
    d=json.loads((root/'audit.json').read_text())
    d['X']=json.loads((root/'cells.json').read_text())['X'];d['lines']=json.loads((root/'centers.json').read_text())
    items=evaluate(d)
    for r in items:
        print(r['phrase'],r['top'],r['agree'],r['singleBetter'],[(s['above']+1 if s['included'] else None,s['n']) for s in r['locations']])
    (root/'benchmark.json').write_text(json.dumps(items))
    write_csv(items, root/'letter-check.csv')

