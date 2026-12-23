"""What the CurseForge page shows, drawn from the windows of the addon: nothing here is painted by hand but the captions.

    python tools/showcase.py animation     docs/media/en/deltasim.gif and docs/media/deltasim.gif, for the page and the README
    python tools/showcase.py gallery       docs/curseforge/1-….jpg to 8-….jpg, 1920 x 1080, and the pictures of the text.
                                           Captures of the game go to docs/curseforge/captures, under the same names, .png

The animation follows one blue item of a level 60 Rogue: the loot roll, the tooltip in the bag, its slot, a trial, then
the map. Every window is the one that the addon draws, with the numbers of its own fights (tests/ui.py). The letters
and the icons stand in for those of the game, and each picture says so. Sizes: CurseForge refuses images of 2 MB."""
import sys
from pathlib import Path
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import branding
from branding import GOLD,CREAM,DIM,font
LIMIT=2_000_000
MEDIA,PAGE=ROOT/'docs/media',ROOT/'docs/curseforge'
GROUND='#2B2622' # what tests/ui.py draws the windows on

# --- the animation ---

WIDTH,HEIGHT=836,470 # the column of a project page, so that a letter keeps its size
BLUE=12927 # Truestrike Shoulders
WORDS=dict(
 en=dict(drop='A blue drops. Need or pass?',answer='The answer comes by itself.',hover='Or hover any item.',slot='Its slot, from easy to hard.',
  trial='Try it. Nothing is equipped.',total='Your new total, at once.',map='Then, where to go next.',end='Is it an upgrade?',classes='All nine classes, from level 1 to 60',
  bag='Backpack',small='Drawn outside the game: demo character, stand-in icons'),
 fr=dict(drop='Un bleu tombe. Besoin ou passer ?',answer='La réponse arrive toute seule.',hover='Ou survole n’importe quel objet.',slot='Son emplacement, du facile au dur.',
  trial='Essaie-la. Rien n’est équipé.',total='Ton nouveau total, aussitôt.',map='Et ensuite, où aller.',end='Est-ce mieux ?',classes='Les neuf classes, du niveau 1 au niveau 60',
  bag='Sac à dos',small='Dessiné hors jeu : personnage et icônes de démonstration'))

def story(language,pages=False):
    """Plays the scene in the mock client. Returns its pictures, at twice the size of the game."""
    import classes,display,goals,ingame,pictures,rolls,ui
    pictures.PREFIX='en-' if language=='en' else ''
    vm=ingame.session();g=vm.globals();g.mockWidth,g.mockGoals,g.length=ui.game_width,True,45
    vm.execute(goals.ROGUE,name='goals setup');vm.execute(pictures.client()+'function UnitFactionGroup() return "Alliance" end',name='names')
    # The French names of tests/pictures.py are made up, and two pairs of shoulders got the same one.
    if language=='fr':vm.execute('local name=C_Item.GetItemNameByID;local other={[12082]="Épaulières du lynx",[14503]="Épaulières de minuit"};C_Item.GetItemNameByID=function(id) return other[id] or name(id) end')
    vm.execute('''
mockBags[0]={mockItem(15063),mockItem(17768),mockItem(12082),mockItem(12590),mockItem(8250),mockItem(13965),mockItem(18821),mockItem(9492),mockItem(118),mockItem(18814)}
S=DeltaSim;login();S.context.write(DeltaSimDB,"dungeon");S.changed()
DeltaSimDB.iterations=200;W=S.workshop
-- An evening in a dungeon: poisons, and none of the raid buffs that the sheet of a Rogue starts with.
for _,k in ipairs({"sunder","curseOfRecklessness","curseOfElements","giftOfArthas"}) do DeltaSimDB.target[k]=false end
W.change(function(b) b.buffs,b.consumes,b.stones={},{},{} end);S.changed()
function calm() S.Draw();mockDrain(400000);S.Draw() end
function step(check,seconds) mockTime=mockTime+(seconds or 0);for i=1,60000 do if check() then return end;advance() end error("never happened",2) end
function fights() local r=L.active and L.active.item and L.active.item.result;return r and r.n or 0 end
mockDrain(400000)''')
    out={}
    def shot(name,draw):
        draw('%sshow-%s'%(pictures.PREFIX,name));out[name]=Image.open('apercus/%sshow-%s.png'%(pictures.PREFIX,name)).convert('RGB')
    def page(name):
        def draw(file):
            ui.bind(vm);vm.execute('S.message=nil;S.Draw();assert(not S.lastDrawError,tostring(S.lastDrawError))')
            ui.draw(None,file,commands=display.checked_layout(vm,file),dims=tuple(ui.s.extent()),scale=2)
        shot(name,draw)
    def roll(name,reached):
        vm.execute(reached);shot(name,lambda file:rolls.picture(vm,file))
    roll('waiting','mockStart(1,mockItem(%d),60);step(function() return L.active and L.active.item and S.rollFrame and S.rollFrame:IsShown() end)'%BLUE)
    roll('estimate','step(function() return fights()>=12 end,1)')
    roll('answer','step(function() return fights()>=60 end,1);L.calculate(L.active.item,200);step(function() return fights()>=200 and not S.busy end,1)')
    # The player won it.
    vm.execute('mockEnd(1);mockBags[0][11]=mockItem(%d);mockEvent("BAG_UPDATE_DELAYED");mockDrain(400000);openBags(true)'%BLUE)
    shot('bag',lambda file:ingame.bag_picture(vm,file,WORDS[language]['bag'],4))
    out['tip']=ingame.shot(vm,BLUE)
    vm.execute('SlashCmdList.DELTASIM("");search();mockDrain(400000);E.navigate(1);E.pickSlot(3);search();calm();E.pickSlot(3,"own%d/0");calm()'%BLUE);page('slot')
    vm.execute('S.essentialModel().action.run();mockFinish();calm()');page('trial')
    if pages:vm.execute('E.lab("pieces",16);calm()');page('workshop')
    vm.execute('W.reset();mockFinish();E.navigate(2);search();calm()');page('map')
    if pages:
        # A trinket whose rival has a short name: the page cuts the long ones.
        vm.execute('E.navigate(1);search();for _,i in ipairs(L.bags) do if i.id==13965 then L.select(i) end end;calm()');page('gear')
        vm.execute('E.navigate(3);calm()');page('combat')
        vm=classes.session('DRUID',27);vm.execute(pictures.client()+'begin();E.navigate(3)');page('role')
    return out
def leveling():
    """A level 22 Warrior in front of a real choice, the rewards of The Defias Brotherhood, then the card of a Rogue who
    reaches level 22, with what trainers teach there. The client gives the names: here the scene does."""
    import classes,leveling as card,pictures,quests,reminders
    pictures.PREFIX='en-'
    vm=classes.session('WARRIOR',22)
    vm.execute(pictures.client()+'''begin();S.frame:Hide();worn[7],worn[5]=4800,14730;reread()
turnIn({{id=6087,name="Chausses of Westfall",quality=3},{id=2041,name="Tunic of Westfall",quality=3},{id=2042,name="Staff of Westfall",quality=3}})''')
    quests.picture(vm,'en-show-reward')
    vm=card.session(21,card.GEAR,'{mockItem(1491),mockItem(1978)}')
    vm.execute(pictures.client()+'''taught[22]={1856,1725};spells={[1856]={"Vanish","Rank 1"},[1725]={"Distract","Rank 1"}}
start();free=1;levelUp(22);for i=1,40 do advance() end;settle();assert(shown())''')
    reminders.picture(vm,'en-show-level')
    return [Image.open('apercus/en-show-%s.png'%n).convert('RGB') for n in ('reward','level')]

def part(img,x,y,w,h):
    """A part of a window, in the units of the game."""
    return img.crop((round(x*2),round(y*2),round((x+w)*2),round((y+h)*2)))
def fit(img,w,h):
    k=min(w/img.width,h/img.height);return img.resize((round(img.width*k),round(img.height*k)),Image.Resampling.LANCZOS)
def edge(img,color=(104,88,58)):
    ImageDraw.Draw(img).rectangle((0,0,img.width-1,img.height-1),outline=color);return img
def pointer(img,x,y,pressed=False):
    """A plain arrow, with a ring when it clicks."""
    big=Image.new('RGBA',(40*4,40*4));d=ImageDraw.Draw(big)
    if pressed:d.ellipse((2*4,2*4,30*4,30*4),outline=GOLD+(255,),width=9)
    d.polygon([(4*q[0],4*q[1]) for q in ((16,16),(16,35),(20.5,31),(24,38.5),(27.5,37),(24,29.6),(30,29.3))],fill=(250,246,236,255),outline=(20,16,12,255),width=6)
    big=big.resize((40,40),Image.Resampling.LANCZOS);img.paste(big,(round(x)-16,round(y)-16),big)

def animation(language):
    words=WORDS[language];shots=story(language)
    base=Image.new('RGB',(WIDTH,HEIGHT),'#1C1815');branding.mark(base,24,20,34);branding.frame(base,6)
    steps=5
    def scene(caption,step,*parts):
        img=base.copy();d=ImageDraw.Draw(img)
        d.text((72,41),caption,font=font(30),fill=CREAM,anchor='lm')
        for j in range(steps):
            x=WIDTH-28-(steps-1-j)*20;d.ellipse((x-5,36,x+5,46),fill=GOLD if j==step else (92,78,54))
        for picture,x,y in parts:img.paste(picture,(round(x),round(y)))
        return img
    def centred(caption,step,picture,top=78,room=374):return scene(caption,step,(picture,(WIDTH-picture.width)/2,top+(room-picture.height)/2))
    frames=[];current=[0]
    def hold(img,ms):frames.append((img,ms,current[0]))
    # 1. The roll.
    window={k:fit(bare(shots[k]),780,374) for k in ('waiting','estimate','answer')}
    hold(centred(words['drop'],0,window['waiting']),1400)
    hold(centred(words['drop'],0,window['estimate']),500)
    hold(centred(words['answer'],0,window['answer']),1800)
    current[0]=1
    # 2. The bag, then the tooltip under the pointer: the item is in the third row, third column.
    bag=fit(shots['bag'],400,374);k=bag.width/shots['bag'].width;x0,y0=36,78+(374-bag.height)/2
    at=(x0+(14+2*42+20)*3*k,y0+(40+2*42+20)*3*k)
    tip=edge(fit(shots['tip'],440,300),(141,134,114))
    for x,y,ms in ((330,-60,300),(190,-35,70),(70,-12,70)):
        img=scene(words['hover'],1,(bag,x0,y0));pointer(img,at[0]+x,at[1]+y);hold(img,ms)
    img=scene(words['hover'],1,(bag,x0,y0),(tip,WIDTH-26-tip.width,at[1]-tip.height+8));pointer(img,*at);hold(img,1800)
    current[0]=2
    # 3 and 4. The page of the slot, from its chart down to the total, where the trial shows.
    wide,room,left=792,374,440
    def look(shot,y):return edge(part(shot,left,y,wide,room).resize((wide,room),Image.Resampling.LANCZOS))
    def put(caption,step,shot,y):return scene(caption,step,(look(shot,y),(WIDTH-wide)/2,80))
    high,low=78,280
    hold(put(words['slot'],2,shots['slot'],high),2000)
    for y in (100,150,210,258):hold(put(words['trial'],3,shots['slot'],y),60)
    before=put(words['trial'],3,shots['slot'],low);button=((WIDTH-wide)/2+1144-left,80+498-low)
    for x,y,ms in ((-150,60,450),(-60,25,70)):
        img=before.copy();pointer(img,button[0]+x,button[1]+y);hold(img,ms)
    img=before.copy();pointer(img,*button,pressed=True);hold(img,220)
    img=put(words['total'],3,shots['trial'],low);pointer(img,*button);hold(img,2000)
    current[0]=3
    # 5. The map and the place to start with.
    whole=Image.new('RGB',(1568,824),'#1C1815');whole.paste(part(shots['map'],444,80,784,288),(0,0));whole.paste(part(shots['map'],444,476,784,116),(0,590))
    hold(centred(words['map'],4,fit(whole,790,374)),2200)
    current[0]=4
    # 6. The name.
    img=branding.stone(WIDTH,HEIGHT,1.05);branding.mark(img,WIDTH/2-52,58,104);d=ImageDraw.Draw(img)
    for text,y,size,color in (('DeltaSim',222,58,GOLD),(words['end'],284,32,CREAM),(words['classes'],332,24,DIM),(words['small'],432,17,DIM)):
        d.text((WIDTH/2,y),text,font=font(size),fill=color,anchor='mm')
    branding.frame(img,6);hold(img,1500)
    save(frames,MEDIA/('en/deltasim.gif' if language=='en' else 'deltasim.gif'))

def colours(img,count=255):
    """The palette of a scene. The square root of each area counts, so that a small green number weighs beside the stone."""
    import numpy as np
    pixels=np.asarray(img).reshape(-1,3).astype(np.uint32)>>2
    shades,areas=np.unique(pixels[:,0]<<12|pixels[:,1]<<6|pixels[:,2],return_counts=True)
    weights=np.sqrt(areas);weights=np.maximum(1,np.round(weights*160000/weights.sum())).astype(int)
    pool=np.repeat(np.stack([(shades>>k&63)*255//63 for k in (12,6,0)],1).astype(np.uint8),weights,0)
    side=int(len(pool)**.5);return Image.fromarray(pool[:side*side].reshape(side,side,3)).quantize(count,method=Image.Quantize.MEDIANCUT)
def save(frames,path):
    """One palette for each scene, so that what does not move keeps its exact colours and costs nothing."""
    drawn=[]
    for scene in sorted({q[2] for q in frames}):
        images=[img for img,_,j in frames if j==scene]
        whole=Image.new('RGB',(WIDTH,HEIGHT*len(images)))
        for j,img in enumerate(images):whole.paste(img,(0,j*HEIGHT))
        table=colours(whole)
        drawn+=[img.quantize(palette=table,dither=Image.Dither.NONE) for img in images]
    drawn[0].save(path,save_all=True,append_images=drawn[1:],duration=[q[1] for q in frames],loop=0,optimize=True,disposal=1)
    size=path.stat().st_size;assert size<LIMIT,(path,size)
    print(path.relative_to(ROOT).as_posix(),len(frames),'frames',sum(q[1] for q in frames)/1000,'s',size,'bytes')

# --- the pictures of the page ---

# File, then the title and the caption of the gallery, in English and in French. docs/PUBLIER.md repeats them.
GALLERY=[
 ('1-need-or-pass','Need or pass?','The answer shows during the roll, in your bags and on any item you hover.',
  'Besoin ou passer ?','La réponse s’affiche pendant le jet, dans tes sacs et au survol de n’importe quel objet.'),
 ('2-your-bags','What you own that is better','Your bags, your loot and your bank, sorted: the gain, its margin and what changes.',
  'Ce que tu as déjà de mieux','Tes sacs, ton butin et ta banque, triés : le gain, sa marge et ce qui change.'),
 ('3-one-slot','One slot, from easy to hard','Your item is at zero. Higher brings more, further right is harder to get.',
  'Un emplacement, du facile au dur','Ta pièce est à zéro. Plus haut rapporte plus, plus à droite est plus dur à obtenir.'),
 ('4-where-to-go','Where to go next','Places from the easiest to the hardest, based on the bosses you already killed.',
  'Où aller ensuite','Les lieux du plus facile au plus dur, selon les boss que tu as déjà tués.'),
 ('5-workshop','What if?','Any item, enchant, poison, talent or target on your trial character. Nothing changes in the game.',
  'Et si ?','N’importe quel objet, enchantement, poison, talent ou adversaire sur ton personnage d’essai. Rien ne change en jeu.'),
 ('6-your-damage','Where your damage comes from','The same character solo, in a dungeon and in a raid, and what each stat is worth.',
  'D’où viennent tes dégâts','Le même personnage en solo, en donjon et en raid, et ce que vaut chaque statistique.'),
 ('7-leveling','On the road to 60','Quest rewards side by side, and one small card for each new level.',
  'Sur la route du niveau 60','Les récompenses de quête côte à côte, et une petite carte à chaque niveau.'),
 ('8-nine-classes','All nine classes','Cat, bear, caster or healer: your role decides which stats count.',
  'Les neuf classes','Chat, ours, lanceur de sorts ou soigneur : ton rôle décide des statistiques qui comptent.'),
]
WINDOWS={'2-your-bags':'gear','3-one-slot':'slot','4-where-to-go':'map','5-workshop':'workshop','6-your-damage':'combat','8-nine-classes':'role'}
SMALL='Drawn outside the game: demo character, stand-in icons and letters'
def bare(img):
    """A window without the ground around it."""
    return img.crop((22,22,img.width-22,img.height-22))
def gallery():
    PAGE.mkdir(exist_ok=True);shots=story('en',pages=True);small=leveling()
    def keep(img,name):
        out=PAGE/(name+'.jpg');img.save(out,quality=90,optimize=True,progressive=True)
        size=out.stat().st_size;assert size<LIMIT,(out,size);print(out.relative_to(ROOT).as_posix(),img.size,size,'bytes')
    for name,title,line,*_ in GALLERY:
        img=Image.new('RGB',(1920,1080),GROUND);img.paste(branding.stone(1920,150,.9),(0,0));branding.mark(img,56,36,76);d=ImageDraw.Draw(img)
        d.text((160,60),title,font=font(56),fill=GOLD,anchor='lm');d.text((162,112),line,font=font(29),fill=CREAM,anchor='lm')
        # A capture of the game under the same name takes the place of the drawing, and of the line that says it is one.
        real=PAGE/'captures'/(name+'.png')
        if not real.exists():d.text((1864,1052),SMALL,font=font(19),fill=(140,130,112),anchor='rm')
        if real.exists():
            one=fit(Image.open(real).convert('RGB'),1808,880);img.paste(one,((1920-one.width)//2,162+(880-one.height)//2))
        elif name=='1-need-or-pass':
            roll=fit(bare(shots['answer']),1010,900);img.paste(roll,(64,(170+1030-roll.height)//2))
            bag=fit(shots['bag'],560,700);k=bag.width/shots['bag'].width;x,y=1130,230;img.paste(bag,(x,y))
            tip=edge(fit(shots['tip'],600,400),(141,134,114));at=(x+(14+2*42+20)*3*k,y+(40+2*42+20)*3*k)
            img.paste(tip,(1864-tip.width,round(at[1])+34));pointer(img,*at)
        elif name=='7-leveling':
            pair=[fit(bare(one),872,860) for one in small]
            for j,one in enumerate(pair):img.paste(one,(56+j*(1864-56-pair[1].width),(170+1030-one.height)//2))
        else:
            one=fit(bare(shots[WINDOWS[name]]),1808,866);img.paste(one,((1920-one.width)//2,164))
        branding.frame(img,10);keep(img,name)
    # The pictures inside the text: the part that speaks, at twice the width it is shown at in docs/curseforge/page.html.
    for name,shot,tall in (('page-slot','slot',572),('page-map','map',572),('page-workshop','workshop',628)):keep(edge(part(shots[shot],436,24,800,tall)),name)
    keep(bare(small[1]),'page-level')

if __name__=='__main__':
    if 'animation' in sys.argv:
        for language in [a for a in sys.argv if a in WORDS] or WORDS:animation(language)
    if 'gallery' in sys.argv:gallery()
