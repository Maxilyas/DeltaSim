// Original painted icons for the CurseForge page: metal, leather, cloth and gems lit from the upper left. Nothing comes from the game.
//     node tools/promo/icons.js <folder>     one sheet, KINDS down and VARIANTS across, 192 pixels each, and its index
const fs=require('fs'),path=require('path');
const M={ // light, middle, dark, outline
 steel:['#F4F8FC','#93A5BB','#3C4A60','#141A24'],dark:['#A9B6C6','#56647A','#222B3A','#0C1018'],gold:['#FFF0B0','#DDA436','#7A4710','#2A1605'],
 bronze:['#F2C48C','#A8672E','#54290E','#1E0D04'],leather:['#D39A62','#7E4C28','#3A1F10','#140A05'],hide:['#A9B27A','#5B6634','#272E14','#0D1006'],
 plum:['#C3A2F2','#6B46B0','#2C1858','#10071F'],azure:['#A6D2FF','#3F78C4','#16305F','#071022'],crimson:['#FF9E8A','#B4322A','#54100F','#1E0505'],
 emerald:['#A8F2C0','#2F9A62','#0E4430','#04170F'],wood:['#C99B63','#7A5029','#38210F','#140B04'],bone:['#FFF8E4','#CDBB93','#6E5D3D','#241C10'],
 cyan:['#E6FFFF','#4AD0E0','#0D5E7A','#032029'],ruby:['#FFD9D2','#F0453A','#7A0D14','#290305'],topaz:['#FFF6CE','#FFB72E','#8A4A06','#2B1502'],night:['#6C7C96','#2B3446','#11161F','#06080C']};
const GROUNDS=[['#2E8E92','#0C2C33'],['#6A4AB4','#1E1140'],['#2F69B4','#0C1E40'],['#A8602C','#33160A'],['#2F8A60','#0B2A1E']];
const COATS=[['steel','gold','azure'],['plum','gold','steel'],['leather','bronze','bone'],['dark','gold','crimson'],['hide','bronze','leather'],['azure','steel','gold']];
const GEMS=['cyan','ruby','topaz','emerald','plum'];
let n=0;
const defs=[];
function paint(m,x1=.15,y1=.05,x2=.8,y2=1){const id='g'+(++n),c=M[m];defs.push(`<linearGradient id="${id}" x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}"><stop offset="0" stop-color="${c[0]}"/><stop offset=".45" stop-color="${c[1]}"/><stop offset="1" stop-color="${c[2]}"/></linearGradient>`);return `url(#${id})`}
// A solid piece: outline, colour, relief. A line on it, sunk in the matter. A shine.
const solid=(d,m,o={})=>`<g filter="url(#${o.soft?'cloth':o.gem?'gem':'metal'})"><path d="${d}" fill="${paint(m,...(o.at||[]))}" stroke="${M[m][3]}" stroke-width="${o.edge??1.2}" stroke-linejoin="round" ${o.more||''}/></g>`;
const cut=(d,m='night',w=1.1)=>`<path d="${d}" fill="none" stroke="${M[m][3]}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" opacity=".8"/><path d="${d}" fill="none" stroke="${M[m][0]}" stroke-width="${w*.45}" stroke-linecap="round" opacity=".45" transform="translate(.55,.75)"/>`;
const shine=(d,o=.75)=>`<path d="${d}" fill="#fff" opacity="${o}" filter="url(#blur)"/>`;
// The other side: its points move, not the picture, or the light would come from the right.
const flip=d=>d.replace(/([MLHVCAZlz])([^MLHVCAZlz]*)/g,(_,c,rest)=>{const v=(rest.match(/-?\d*\.?\d+/g)||[]).map(Number);
 if(c==='H')return 'H'+v.map(x=>64-x).join(' ');if(c==='V'||c==='Z'||c==='z')return c+v.join(' ');
 if(c==='A')return 'A'+v.map((x,i)=>i%7===5?64-x:i%7===4?1-x:x).join(' ');
 return c+v.map((x,i)=>i%2?x:c==='l'?-x:64-x).join(' ')});
const both=(f)=>f+f.replace(/ d="([^"]+)"/g,(_,d)=>` d="${flip(d)}"`).replace(/ cx="([^"]+)"/g,(_,x)=>` cx="${64-x}"`);
const stud=(x,y,r,m)=>`<g filter="url(#metal)"><circle cx="${x}" cy="${y}" r="${r}" fill="${paint(m)}" stroke="${M[m][3]}" stroke-width="1"/></g>`;
const jewel=(x,y,r,m)=>`<g filter="url(#gem)"><path d="M${x} ${y-r}L${x+r*.86} ${y-r*.3}L${x+r*.6} ${y+r*.75}L${x} ${y+r}L${x-r*.6} ${y+r*.75}L${x-r*.86} ${y-r*.3}Z" fill="${paint(m)}" stroke="${M[m][3]}" stroke-width="1.1" stroke-linejoin="round"/></g><path d="M${x} ${y-r}L${x-r*.3} ${y-r*.1}L${x} ${y+r}M${x} ${y-r}L${x+r*.32} ${y-r*.1}L${x} ${y+r}M${x-r*.86} ${y-r*.3}L${x-r*.3} ${y-r*.1}L${x+r*.32} ${y-r*.1}L${x+r*.86} ${y-r*.3}" stroke="#fff" stroke-width=".5" fill="none" opacity=".55"/>`+shine(`M${x-r*.5} ${y-r*.42}l${r*.42} ${-r*.28}l${r*.06} ${r*.3}l${-r*.4} ${r*.3}Z`,.9);
const turn=(a,f,x=32,y=32)=>`<g transform="rotate(${a} ${x} ${y})">${f}</g>`;
const KINDS={
 helm:(a,b,c,g)=>solid('M14 48C9 30 14 12 32 8C50 12 55 30 50 48L42 56L40 40L36 36L32 44L28 36L24 40L22 56Z',a)+both(solid('M14 30C5 25 4 14 8 6C11 16 17 19 23 20L19 32Z',b))+solid('M29 7L35 7L36 34L32 39L28 34Z',b)+both(cut('M17 34C21 30 25 31 28 34M18 41L22 50'))+both(`<path d="M18.5 35.5C22 32 26 33 28 36.5C24 39 20.5 38.5 18.5 35.5Z" fill="#070605"/>`)+jewel(32,17,5.2,g),
 neck:(a,b,c,g)=>`<g filter="url(#metal)"><path d="M10 6C14 26 22 34 32 37C42 34 50 26 54 6" fill="none" stroke="${M[b][3]}" stroke-width="5.5"/><path d="M10 6C14 26 22 34 32 37C42 34 50 26 54 6" fill="none" stroke="${paint(b,0,0,1,0)}" stroke-width="3.2" stroke-dasharray="3.6 1.1"/></g>`+solid('M32 28L44 38L40 54L32 61L24 54L20 38Z',b)+jewel(32,45,11,g)+both(stud(21.5,35,2.3,b)),
 shoulders:(a,b,c,g)=>solid('M20 51C34 53 48 46 57 33L62 43C54 56 38 63 24 61Z',a)+solid('M13 45C30 47 46 40 56 26L60 37C50 50 32 55 16 54Z',a)+cut('M22 58C36 59 50 52 59 42M16 51C32 52 48 45 58 33',a,1)+solid('M12 22L3 1L27 11Z',b)+solid('M44 13L60 1L56 25Z',b)+solid('M4 38C3 19 18 6 35 7C47 8 55 16 57 27C48 40 30 47 11 47C7 46 4 43 4 38Z',a)+solid('M26 10L31 -6L39 9Z',b)+shine('M10 32C12 20 21 13 32 12C24 16 17 23 14 34Z',.5)+solid('M5 40C25 43 46 35 56 21L59 28C49 42 28 50 9 48Z',b)+both('')+stud(14,45.3,1.7,c)+stud(26,43,1.7,c)+stud(38,38,1.7,c)+stud(49,30.5,1.7,c)+jewel(33,23,9,g),
 cloak:(a,b,c,g)=>solid('M20 10C28 6 36 6 44 10C53 22 58 42 61 58C54 62 50 57 45 61L38 57L32 61L26 57L19 61C14 57 10 62 3 58C6 42 11 22 20 10Z',a,{soft:1})+solid('M27 13C30 11 34 11 37 13C41 28 43 44 44 59L38 56L32 60L26 56L20 59C21 44 23 28 27 13Z','night',{soft:1})+both(cut('M19 17C15 30 12 44 10 57',a,1.8)+cut('M23 18C19 32 17 46 16 58',a,1.4))+solid('M17 8C26 3 38 3 47 8L50 17C38 10 26 10 14 17Z',b)+both(stud(19,12.5,2.6,b))+jewel(32,11,5.5,g),
 chest:(a,b,c,g)=>solid('M8 18L21 8C25 15 39 15 43 8L56 18L52 30L46 28L47 52C38 60 26 60 17 52L18 28L12 30Z',a)+both(solid('M8 18L21 8L25 16L15 30L12 30Z',b))+cut('M32 18V54M20 34C26 40 38 40 44 34M19 45C26 51 38 51 45 45')+both(shine('M22 22C26 21 29 22 30 24L29 33C25 32 22 29 22 22Z',.42))+solid('M17 51C26 58 38 58 47 51L48 57C38 64 26 64 16 57Z',b)+jewel(32,27,5.5,g),
 wrist:(a,b,c,g)=>turn(18,solid('M17 12C26 6 40 6 48 12L44 54C37 59 27 59 21 54Z',a)+solid('M15 10C26 3 40 3 50 10L49 19C40 13 25 13 16 19Z',b)+solid('M20 46C27 51 38 51 45 46L44 56C37 61 27 61 21 56Z',b)+cut('M24 20L26 46M41 20L39 46')+shine('M22 22L26 21L27 43L24 43Z',.45)+jewel(32.5,32,7.5,g)),
 hands:(a,b,c,g)=>solid('M17 40L9 27C7 22 13 19 16 24L20 30L17 12C17 7 23 7 24 12L27 26L28 8C29 3 35 3 35 8L36 26L40 11C42 6 47 8 46 13L43 30L49 22C53 19 57 23 54 27L46 43L44 52H20Z',a)+cut('M24 26L27 34M35 26L35 34M43 30L40 36M18 38C26 42 38 42 45 40')+solid('M15 44C25 48 39 48 48 44L52 60C40 64 24 64 12 60Z',b)+both(stud(20,54,2,c))+jewel(32,53,4.8,g),
 waist:(a,b,c,g)=>solid('M1 24C20 18 44 18 63 24V42C44 48 20 48 1 42Z',a)+cut('M2 28C20 22 44 22 62 28M2 38C20 44 44 44 62 38')+both(stud(8,33,2.2,b)+stud(15,33.5,2.2,b))+solid('M20 16H44L48 32L44 50H20L16 32Z',b)+solid('M25 22H39L42 32L39 44H25L22 32Z',a)+jewel(32,33,8.5,g),
 legs:(a,b,c,g)=>solid('M15 8H49L54 58H37L32 28L27 58H10Z',a)+solid('M14 6H50L51 16H13Z',b)+both(solid('M12 34C16 30 24 30 28 34L26 45C22 49 15 49 11 45Z',b))+cut('M32 17V28')+both(cut('M20 18L18 30M16 50L15 57'))+both(shine('M18 18H22L19 30H16Z',.4))+jewel(32,11,4,g),
 feet:(a,b,c,g)=>solid('M18 5H42L40 34C46 40 58 44 59 52L58 58H16L18 34Z',a)+solid('M15 4H45L44 15H16Z',b)+solid('M14 54H60L59 61H15Z',b)+cut('M20 26H40M19 34H41M22 41C30 40 38 42 44 47')+shine('M22 17H26L25 32H21Z',.5)+solid('M38 40C46 42 56 45 58 53L46 53C42 49 39 45 38 40Z',b)+stud(30,10,2.2,c),
 ring:(a,b,c,g)=>`<g filter="url(#metal)"><circle cx="32" cy="40" r="17" fill="none" stroke="${M[b][3]}" stroke-width="10"/><circle cx="32" cy="40" r="17" fill="none" stroke="${paint(b)}" stroke-width="7.4"/></g>`+cut('M19 34A15 15 0 0 0 24 53M45 34A15 15 0 0 1 40 53',b,.9)+solid('M20 22L25 12H39L44 22L37 30H27Z',b)+jewel(32,16,11,g),
 trinket:(a,b,c,g)=>solid('M32 3L41 13L55 12L54 26L62 34L52 43L51 56L37 54L32 62L27 54L13 56L12 43L2 34L10 26L9 12L23 13Z',b)+`<circle cx="32" cy="33" r="17.5" fill="${M[b][3]}"/>`+`<g filter="url(#gem)"><circle cx="32" cy="33" r="15.5" fill="${paint(g,.3,.1,.7,1)}"/></g>`+`<path d="M22 38C24 28 34 40 32 28C38 32 44 34 40 42C34 48 24 46 22 38Z" fill="${M[g][0]}" opacity=".5" filter="url(#blur)"/>`+shine('M23 27C25 22 30 20 34 20C30 22 27 25 25 31Z',.95),
 sword:(a,b,c,g)=>turn(45,solid('M27 41V6L32 -5L37 6V41Z','steel',{at:[0,0,1,.15]})+cut('M32 2V38','steel',1.6)+shine('M28.5 8L30.5 3V38H28.5Z',.7)+solid('M15 40C24 44 40 44 49 40L50 46C40 50 24 50 14 46Z',b)+solid('M29 47H35V60H29Z','leather')+cut('M29 51H35M29 55H35','leather',1)+stud(32,63,4,b)+jewel(32,44.5,4.2,g),32,32),
 dagger:(a,b,c,g)=>turn(45,`<g transform="translate(-6 -5) scale(1.18)">`+solid('M26 38C24 26 27 12 34 2C40 14 39 28 37 38Z','steel',{at:[0,0,1,.2]})+cut('M32.5 9C31 20 31 28 31.5 36','steel',1.5)+shine('M28 32C27 22 29 14 32 8C31 18 30 26 30 34Z',.65)+solid('M19 37C27 42 36 42 44 37L46 43C37 48 27 48 18 43Z',b)+solid('M28.5 44H35L34 58H29.5Z','leather')+cut('M29 48.5H35M29 53H34.5','leather',1)+jewel(32,60,5,g)+'</g>'),
 axe:(a,b,c,g)=>turn(45,`<g transform="translate(3.20 7.20) scale(0.9)">`+solid('M29.5 4H34.5V66H29.5Z','wood')+cut('M29.5 50H34.5M29.5 55H34.5M29.5 60H34.5','leather',1.3)+solid('M35 8C44 9 54 2 57 -1C62 14 61 30 55 41C51 33 43 29 35 30Z','steel',{at:[0,.2,1,.5]})+solid('M29 12L16 17L29 27Z',b)+cut('M54 6C57 16 56 27 53 34','steel',1.3)+solid('M27 7H38V31H27Z',b)+jewel(32.5,19,5,g)+shine('M39 12C45 12 50 9 54 5C51 11 45 15 39 16Z',.6)+'</g>'),
 mace:(a,b,c,g)=>turn(45,`<g transform="translate(4.48 10.48) scale(0.86)">`+solid('M29.5 24H34.5V66H29.5Z','wood')+cut('M29.5 50H34.5M29.5 55H34.5M29.5 60H34.5','leather',1.3)+both(solid('M28 -3L12 2L16 13L10 18L18 27H28Z',a==='leather'||a==='hide'?'steel':a))+solid('M26 -7H38L40 28H24Z',b)+cut('M25 2H39M24.5 21H39.5',b,1.3)+jewel(32,11,6.5,g)+stud(32,65,3.2,b)+'</g>'),
 fist:(a,b,c,g)=>[0,1,2].map(i=>solid(`M${16+i*12} 34C${10+i*12} 22 ${13+i*12} 10 ${24+i*12} 1C${21+i*12} 14 ${23+i*12} 24 ${26+i*12} 33Z`,'steel')+shine(`M${17.5+i*12} 28C${15+i*12} 20 ${17+i*12} 12 ${20+i*12} 8C${18+i*12} 16 ${19+i*12} 22 ${20+i*12} 28Z`,.6)).join('')+solid('M9 33C22 28 44 28 56 33L54 46C42 50 24 50 11 46Z',b)+solid('M15 47C26 50 40 50 50 47L46 62H20Z','leather')+jewel(32.5,39,6,g),
 staff:(a,b,c,g)=>turn(40,`<g transform="translate(4.48 10.48) scale(0.86)">`+solid('M30 14H34.5V72H30Z','wood')+cut('M30 40H34.5M30 45H34.5M30 58H34.5','gold',1.3)+both(solid('M30 22C16 18 14 4 23 -6C22 4 25 10 31 13Z',b))+`<circle cx="32.3" cy="4" r="12" fill="${M[g][1]}" opacity=".45" filter="url(#glow)"/>`+jewel(32.3,3,10,g)+'</g>'),
 polearm:(a,b,c,g)=>turn(45,`<g transform="translate(5.76 14.76) scale(0.82)">`+solid('M30 18H34V74H30Z','wood')+solid('M32 -14L39 4L36 18H28L25 4Z','steel',{at:[0,0,1,.2]})+both(solid('M28 12C18 12 14 4 15 -3C20 3 25 4 29 4Z','steel'))+cut('M32 -7V14','steel',1.3)+solid('M26 16H38L37 23H27Z',b)+jewel(32,19.5,4,g)+solid('M29 24L20 38L29 34Z','crimson',{soft:1})+'</g>'),
 shield:(a,b,c,g)=>solid('M32 3C42 9 52 10 58 9C59 34 50 52 32 62C14 52 5 34 6 9C12 10 22 9 32 3Z',b)+solid('M32 10C41 15 47 16 52 15.5C52 34 45 47 32 55C19 47 12 34 12 15.5C17 16 23 15 32 10Z',a)+cut('M32 11V54M13 28C24 33 40 33 51 28')+jewel(32,31,9,g)+shine('M16 19C21 20 26 18 30 16L30 26C24 27 18 26 16 25Z',.4)+both(stud(17,13,1.8,b)+stud(13,34,1.8,b)+stud(21.5,49,1.8,b)),
 offhand:(a,b,c,g)=>solid('M18 46C24 52 40 52 46 46L52 60H12Z',b)+`<circle cx="32" cy="27" r="25" fill="${M[g][1]}" opacity=".35" filter="url(#glow)"/><g filter="url(#gem)"><circle cx="32" cy="27" r="19" fill="${paint(g,.3,.1,.7,1)}" stroke="${M[g][3]}" stroke-width="1.3"/></g>`+`<path d="M20 34C22 20 36 34 34 18C42 24 46 32 40 38C32 44 22 42 20 34Z" fill="${M[g][0]}" opacity=".5" filter="url(#blur)"/>`+shine('M20 20C23 14 28 11 34 11C28 14 24 18 22 26Z',.95)+both(solid('M17 48C9 40 9 30 14 24C15 34 19 40 25 45Z',b)),
 bow:(a,b,c,g)=>`<path d="M14 10L54 50" stroke="#F3EBD6" stroke-width="1.2"/>`+solid('M10 4C30 2 46 8 52 14C58 20 62 36 60 54L55 51C55 38 52 26 46 20C40 14 27 10 13 10Z','wood')+solid('M41 11L55 25L49 27L39 17Z',b)+both('')+turn(0,`<path d="M10 54L46 18" stroke="${M.wood[2]}" stroke-width="3.4"/><path d="M10 54L46 18" stroke="${M.bone[1]}" stroke-width="1.7"/>`)+solid('M42 13L56 8L51 22L46 18Z','steel')+solid('M4 60L6 50L14 49L15 57Z','crimson',{soft:1}),
 // What a class does, for the lists of abilities.
 slash:(a,b,c,g)=>`<path d="M4 58C26 50 48 30 60 4C56 34 34 56 4 58Z" fill="#fff" filter="url(#glow)" opacity=".8"/>`+solid('M6 57C26 49 46 30 58 7C54 34 34 54 6 57Z','steel')+solid('M4 40C18 36 32 24 40 8C38 26 24 40 4 40Z','crimson'),
 poison:(a,b,c,g)=>`<circle cx="32" cy="38" r="22" fill="#6BE04A" opacity=".4" filter="url(#glow)"/><g filter="url(#gem)"><path d="M32 4C38 20 52 28 52 42A20 20 0 0 1 12 42C12 28 26 20 32 4Z" fill="${paint('emerald',.3,.1,.7,1)}" stroke="#04170F" stroke-width="1.4"/></g>`+`<circle cx="25" cy="42" r="4.5" fill="#04170F"/><circle cx="39" cy="42" r="4.5" fill="#04170F"/><path d="M28 51H36M30 48V54M34 48V54" stroke="#04170F" stroke-width="1.8"/>`+shine('M20 34C22 28 26 24 29 20C28 28 24 32 22 38Z',.8),
 bolt:(a,b,c,g)=>`<path d="M38 2L14 36H28L22 62L50 26H36Z" fill="${M[g][0]}" filter="url(#glow)" opacity=".9"/>`+`<g filter="url(#gem)"><path d="M38 2L14 36H28L22 62L50 26H36Z" fill="${paint(g)}" stroke="${M[g][3]}" stroke-width="1.4" stroke-linejoin="round"/></g>`+shine('M34 10L20 33H26L30 24Z',.7),
 star:(a,b,c,g)=>`<circle cx="32" cy="32" r="22" fill="${M[g][0]}" filter="url(#glow)" opacity=".55"/>`+solid('M32 2L38 24L62 32L38 40L32 62L26 40L2 32L26 24Z',b)+jewel(32,32,9.5,g),
 eye:(a,b,c,g)=>solid('M3 33C14 14 50 14 61 33C50 52 14 52 3 33Z',b)+`<path d="M9 33C18 20 46 20 55 33C46 46 18 46 9 33Z" fill="#0A0806"/>`+`<g filter="url(#gem)"><circle cx="32" cy="33" r="11" fill="${paint(g,.3,.1,.7,1)}"/></g><path d="M32 23C35 29 35 37 32 43C29 37 29 29 32 23Z" fill="#050302"/>`+shine('M25 28C27 25 29 24 31 24C29 26 27 28 26 32Z',.9)+both(solid('M8 24L2 8L20 18Z',b)),
};
const VARIANTS=30;
function icon(kind,v){
 const ground=GROUNDS[v%5],coat=COATS[Math.floor(v/5)%6],gem=GEMS[(v+Math.floor(v/5)*2+1)%5];
 const id='b'+(++n);defs.push(`<radialGradient id="${id}" cx=".42" cy=".34" r=".85"><stop offset="0" stop-color="${ground[0]}"/><stop offset="1" stop-color="${ground[1]}"/></radialGradient>`);
 return `<rect width="64" height="64" fill="url(#${id})"/><rect width="64" height="64" filter="url(#smoke)" opacity=".34"/><g transform="translate(32 33) scale(.95) translate(-32 -32)" filter="url(#drop)">${KINDS[kind](coat[0],coat[1],coat[2],gem)}</g><rect width="64" height="64" fill="url(#vignette)"/>`;
}
const FILTERS=`
<radialGradient id="vignette" cx=".5" cy=".45" r=".78"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".62"/></radialGradient>
<filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation=".7"/></filter>
<filter id="glow" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="4"/></filter>
<filter id="drop" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="1.2" dy="2.2" stdDeviation="1.8" flood-color="#000" flood-opacity=".75"/></filter>
<filter id="smoke" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".045 .06" numOctaves="4" seed="7"/><feColorMatrix values="0 0 0 0 .9  0 0 0 0 .95  0 0 0 0 1  0 0 0 1.7 -.72"/></filter>
${[['metal',1.15,3.1,1.05,34,.6],['cloth',2.2,2.6,.3,16,.8],['gem',2.4,3.6,1.3,40,.25]].map(([id,blur,deep,spec,sharp,grain])=>`
<filter id="${id}" x="-15%" y="-15%" width="130%" height="130%" color-interpolation-filters="sRGB">
 <feGaussianBlur in="SourceAlpha" stdDeviation="${blur}" result="h"/>
 <feDiffuseLighting in="h" surfaceScale="${deep}" diffuseConstant="1.18" lighting-color="#fff" result="d"><feDistantLight azimuth="232" elevation="52"/></feDiffuseLighting>
 <feTurbulence type="fractalNoise" baseFrequency=".14 .2" numOctaves="3" seed="3" result="t"/><feColorMatrix in="t" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 ${grain*1.6} ${-grain*.62}" result="t"/>
 <feComposite in="SourceGraphic" in2="d" operator="arithmetic" k1="1.16" k2="0" k3="0" k4="0" result="lit"/>
 <feComposite in="t" in2="SourceAlpha" operator="in" result="t"/>
 <feSpecularLighting in="h" surfaceScale="${deep}" specularConstant="${spec}" specularExponent="${sharp}" lighting-color="#FFF4D8" result="s"><feDistantLight azimuth="232" elevation="46"/></feSpecularLighting>
 <feComposite in="s" in2="SourceAlpha" operator="in" result="s"/>
 <feMerge result="m"><feMergeNode in="lit"/><feMergeNode in="t"/><feMergeNode in="s"/></feMerge>
 <feComposite in="m" in2="SourceAlpha" operator="in"/>
</filter>`).join('')}`;
module.exports={KINDS,VARIANTS,icon};
if(require.main===module)(async()=>{
 const out=process.argv[2],only=process.argv[3]?.split(','),size=192,kinds=only||Object.keys(KINDS),across=only?6:VARIANTS;
 fs.mkdirSync(out,{recursive:true});
 const cells=kinds.map((k,j)=>[...Array(across).keys()].map(v=>{const code=icon(k,only?v*7%30:v);return `<svg x="${v*size}" y="${j*size}" width="${size}" height="${size}" viewBox="0 0 64 64">${code}</svg>`}).join('')).join('');
 const w=across*size,h=kinds.length*size;
 const {chromium}=require('playwright');const browser=await chromium.launch();const page=await browser.newPage({viewport:{width:w,height:h}});
 await page.setContent(`<body style="margin:0;background:#000"><svg width="${w}" height="${h}" style="display:block"><defs>${FILTERS}${defs.join('')}</defs>${cells}</svg></body>`);
 await page.screenshot({path:path.join(out,'icons.png')});await browser.close();
 fs.writeFileSync(path.join(out,'icons.json'),JSON.stringify({kinds,variants:across,size}));
 console.log(kinds.length,'icons,',across,'variants');
})();
