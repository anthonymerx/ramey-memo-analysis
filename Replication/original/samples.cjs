const {plot,read,avg}=require('./map.cjs'),a=require("./mapping.json"),p=read('fig81',2200),f=read('memo',2976);
function q(x,y,i){return a[0][i]+a[1][i]*x+a[2][i]*y+a[3][i]*x*x+a[4][i]*x*y+a[5][i]*y*y}
const g=(x,y)=>p(q(x,y,1),3299-q(x,y,0))
if(require.main===module){
plot('second',2240,740,(xx,yy)=>avg(g,xx+730,yy+190,4))
}
module.exports={g,f,plot,avg,q}
