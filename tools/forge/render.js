// Renders the SVG pieces listed in a JSON file to transparent PNG at twice their size.
//   node tools/forge/render.js pieces.json outputFolder
const fs=require('fs'),path=require('path'),{chromium}=require('playwright');
(async()=>{
 const [,,source,out]=process.argv,list=JSON.parse(fs.readFileSync(source,'utf8')),b=await chromium.launch();
 await Promise.all([0,1,2,3].map(async k=>{
  const page=await b.newPage({deviceScaleFactor:2});
  for(let i=k;i<list.length;i+=4){
   const t=list[i],f=path.join(out,t.name+'.html');
   await page.setViewportSize({width:Math.ceil(t.w),height:Math.ceil(t.h)});
   fs.writeFileSync(f,'<!doctype html><meta charset=utf-8><style>html,body{margin:0;background:transparent}svg{display:block}</style>'+t.svg);
   await page.goto('file://'+f);await page.screenshot({path:path.join(out,t.name+'.png'),omitBackground:true});fs.unlinkSync(f);
  }}));
 await b.close();
})();
