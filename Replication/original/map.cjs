const fs=require('fs'),zlib=require('zlib');
function plot(out,w,h,get){let bytes=Buffer.alloc((w+1)*h),meta=Buffer.alloc(13);meta.writeUInt32BE(w);meta.writeUInt32BE(h,4);meta[8]=8;
for(let y=0;y<h;y++)for(let x=0;x<w;x++)bytes[y*(w+1)+1+x]=Math.max(0,Math.min(255,Math.round(get(x,y)))); 
function chunk(type,data=Buffer.alloc(0)){let c=Buffer.alloc(data.length+12);c.writeUInt32BE(data.length);c.write(type,4);data.copy(c,8);c.writeUInt32BE(zlib.crc32(c.subarray(4,-4)),c.length-4);return c}
fs.writeFileSync(out+".png",Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk("IHDR",meta),chunk("IDAT",zlib.deflateSync(bytes)),chunk("IEND")]))}
function read(f,w){let a=fs.readFileSync(f+".jpg.raw"),h=a.length/3/w;return (x,y)=>a[(Math.round(x)+w*Math.round(y))*3]??0}
function avg(fn,x,y,R=2){let z=0;for(let j=-R;j<=R;j++)for(let i=-R;i<=R;i++)z+=fn(x+i,y+j);return z/(R*2+1)**2}
module.exports={plot,read,avg};
if(require.main==module){
const s=read('fig81',2200), f=read('memo',2976);
plot("overview",1650,1100,(x,y)=>avg(s,y*2,3299-x*2,3))
plot("main",1488,485,(x,y)=>avg(f,x*2,y*2,2))
}
