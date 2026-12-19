const {f,g,plot,avg}=require('./samples.cjs'),lines=require('./centers.json'), fs=require('fs');
function yc(line,x){let pt=lines[line-1],n=1;while(n<pt.length-1&&x>pt[n][0])n++;let [[u,v],[i,j]]=pt.slice(n-1,n+1);return 190+v+(x-u)*(j-v)/(i-u)}
const X=2240,Y=69;
const maps=[];
for(let l=1;l<=8;l++){
 let ctr=lines[l-1], first=ctr[0][0],last=ctr.at(-1)[0];
 let V=new Float32Array(X*Y*2);maps.push(V)
 for(let x=first;x<last;x++){
  let cy=yc(l,x)
  for(let y=0;y<Y;y++){
   V[y*X+x]=f(x+730,cy+y-34);
   V[(Y+y)*X+x]=g(x+730,cy+y-34);
  }
 }
}
fs.writeFileSync("bands.dat", Buffer.concat(maps.map(m=>Buffer.from(m.buffer))));

