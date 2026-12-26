// Plays tools/promo/stage.html in Chromium, frame by frame, and writes the film.
//     node tools/promo/film.js <folder> still  <en|fr> <second,second,…> [out.png]     one or more moments, on one sheet
//     node tools/promo/film.js <folder> gallery <en|fr> <folder of the pictures>             the pictures of the gallery
//     node tools/promo/film.js <folder> loop   <en|fr> <out.gif>            the first scenes, 836 wide, without dust, for a GIF
//     node tools/promo/film.js <folder> film   <en|fr> <out.mp4> [frames a second]     1920 x 1080, four pages at once
// The folder is the one that icons.js and shots.py filled.
const fs=require('fs'),path=require('path'),{spawn}=require('child_process'),{chromium}=require('playwright');
const [,,folder,what,lang,...rest]=process.argv,root=path.resolve(__dirname,'../..'),dir=path.resolve(folder);
const read=f=>JSON.parse(fs.readFileSync(path.join(dir,f),'utf8'));
const DATA={base:'file://'+dir,icons:read('icons.json'),...read(lang+'/hero.json'),...read(lang+'/bag.json'),...read(lang+'/quest.json'),...read(lang+'/paladin.json')};
const FONT=`@font-face{font-family:Marcellus;src:url(data:font/ttf;base64,${fs.readFileSync(path.join(root,'.ref/fonts/Marcellus-Regular.ttf')).toString('base64')})}`;
let opened=0;
async function open(browser,query='',size={width:1920,height:1080}){
 const page=await browser.newPage({viewport:size});page.on('pageerror',e=>{console.error(e.message);process.exitCode=1});
 await page.addInitScript(([d,font])=>{window.DATA=d;const f=new FontFace('Marcellus',`url(${font})`);document.fonts.add(f);window.fontReady=f.load()},[DATA,'data:font/ttf;base64,'+fs.readFileSync(path.join(root,'.ref/fonts/Marcellus-Regular.ttf')).toString('base64')]);
 // The text is measured while the page builds itself: the font has to be there before.
 let html=fs.readFileSync(path.join(__dirname,'stage.html'),'utf8').replace('<style>','<style>'+FONT).replace('<script>','<script type="module">await window.fontReady;await document.fonts.ready;').replace('</script>','window.built=true</script>');
 const made=path.join(dir,`stage-${process.pid}-${++opened}.html`);fs.writeFileSync(made,html);await page.goto(`file://${made}?lang=${lang}${query}`);await page.waitForFunction('window.built===true',null,{timeout:60000});
 await page.evaluate(()=>Promise.all([...document.images].map(i=>i.decode())));return page;
}
module.exports={open,DATA,dir,lang,rest,root};
if(require.main===module)(async()=>{
 const browser=await chromium.launch({args:['--allow-file-access-from-files']});
 if(what==='still'){
  const page=await open(browser,rest[2]||''),times=rest[0].split(',').map(Number),shots=[];console.log(JSON.stringify(await page.evaluate(()=>[film.total,film.scenes])));
  for(const [i,t] of times.entries()){await page.evaluate(t=>film.seek(t),t);await page.screenshot({path:path.join(dir,`still-${i}.png`)})}
 }else if(what==='gallery'){
  const page=await open(browser),to=path.resolve(rest[0]);fs.mkdirSync(to,{recursive:true});
  for(const n of await page.evaluate(()=>film.posters)){await page.evaluate(n=>film.poster(n),n);await page.screenshot({path:path.join(to,n+'.jpg'),type:'jpeg',quality:90})}
 }else if(what==='loop'){
  // Fifteen pictures a second, quiet ones: a GIF only keeps what moves.
  const fps=15,page=await open(browser,'&lite'),end=await page.evaluate(()=>film.scenes[2][1]),n=Math.round(end*fps),out=path.resolve(rest[0]);
  const ff=spawn('ffmpeg',['-loglevel','error','-y','-f','image2pipe','-framerate',String(fps),'-i','-','-vf','scale=836:470:flags=lanczos,split[a][b];[a]palettegen=max_colors='+(rest[1]||256)+':stats_mode=full[p];[b][p]paletteuse=dither=none:diff_mode=rectangle','-loop','0',out],{stdio:['pipe','inherit','inherit']});
  for(let i=0;i<n;i++){await page.evaluate(t=>film.seek(t),i/fps);const shot=await page.screenshot({type:'png'});if(!ff.stdin.write(shot))await new Promise(r=>ff.stdin.once('drain',r))}
  ff.stdin.end();await new Promise(r=>ff.on('close',r));console.log(rest[0],n,'pictures',(fs.statSync(out).size/1e6).toFixed(2),'MB');
 }else{
  const fps=+(rest[1]||60),probe=await open(browser),total=await probe.evaluate(()=>film.total),n=Math.round(total*fps),pages=[probe,...await Promise.all([1,2,3].map(()=>open(browser)))],tmp=path.join(dir,'frames-'+lang);
  fs.rmSync(tmp,{recursive:true,force:true});fs.mkdirSync(tmp);const share=Math.ceil(n/pages.length);
  // Each page draws its own quarter of the film, then the quarters are joined without coding them again.
  await Promise.all(pages.map(async(page,k)=>{const a=k*share,b=Math.min(n,a+share),ff=spawn('ffmpeg',['-loglevel','error','-y','-f','image2pipe','-framerate',String(fps),'-c:v','mjpeg','-i','-','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p','-color_range','tv','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','1',path.join(tmp,k+'.mp4')],{stdio:['pipe','inherit','inherit']});
   for(let i=a;i<b;i++){await page.evaluate(t=>film.seek(t),i/fps);const shot=await page.screenshot({type:'jpeg',quality:97});if(!ff.stdin.write(shot))await new Promise(r=>ff.stdin.once('drain',r))}
   ff.stdin.end();await new Promise((r,j)=>ff.on('close',c=>c?j(new Error('ffmpeg '+c)):r()))}));
  fs.writeFileSync(path.join(tmp,'list.txt'),pages.map((_,k)=>`file '${k}.mp4'`).join('\n'));
  await new Promise(r=>spawn('ffmpeg',['-loglevel','error','-y','-f','concat','-i',path.join(tmp,'list.txt'),'-c','copy','-movflags','+faststart',path.resolve(rest[0])],{stdio:'inherit'}).on('close',r));
  fs.rmSync(tmp,{recursive:true,force:true});console.log(rest[0],n,'frames',total.toFixed(2),'s');
 }
 await browser.close();for(const f of fs.readdirSync(dir))if(f.startsWith(`stage-${process.pid}-`))fs.unlinkSync(path.join(dir,f));
})();
