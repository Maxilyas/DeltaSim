"""Original stand-ins for missing game textures in the offline test renderer."""
from PIL import Image,ImageDraw
from functools import lru_cache

@lru_cache(None)
def glyph(n,kind,wt,seed,dim):
    im=Image.new('RGB',(128,128))
    d=ImageDraw.Draw(im)
    col=(92,111,138) if dim else [(62,161,169),(133,105,215),(76,138,209),(205,132,79),(62,171,135)][seed%5]
    for i in range(128):
        shade=.21+.48*(i/128)
        d.line((0,i,128,i),tuple(int(a*shade) for a in col))
    c='#788699' if dim else '#DCEBFA'
    bright='#8794A5' if dim else '#FFDE99'
    dark='#1E2A40'
    def path(coords,color=c,w=2):
        pts=[(x*4,y*4) for x,y in zip(coords[::2],coords[1::2])]
        d.line(pts,fill=color,width=w*4,joint='curve')
    def shape(coords,color=c):
        d.polygon([(x*4,y*4) for x,y in zip(coords[::2],coords[1::2])],color)
    def circle(x,y,r,color=c):
        d.ellipse(((x-r)*4,(y-r)*4,(x+r)*4,(y+r)*4),outline=color,width=8)
    kind={6:8,7:9,8:6,9:7}.get(kind,kind)
    if kind==1:
        shape([5,17,7,9,16,4,25,9,27,17,24,27,20,25,21,17,16,20,11,17,12,25,8,27])
        path([7,13,16,16,25,13],dark)
        shape([16,6,19,10,16,14,13,10],bright)
    elif kind==2:
        path([5,5,8,14,16,20,24,14,27,5])
        shape([16,15,21,20,16,28,11,20],bright)
        shape([16,17,19,20,16,24,13,20],col)
    elif kind==3:
        for x in [3,17]:
            shape([x,21,x+1,13,x+5,9,x+12,11,x+12,20,x+7,24])
            path([x,18,x+7,20,x+12,17],dark)
    elif kind==4:
        shape([12,5,20,5,25,11,27,27,18,24,9,27,5,25,8,11])
        path([12,7,16,11,20,7],col)
        path([12,15,10,24],dark,1)
    elif kind==5:
        shape([4,10,11,5,16,10,21,5,28,10,26,15,23,14,23,26,16,28,9,26,9,14,6,15])
        path([10,14,16,18,22,14],dark)
        path([10,20,16,24,22,20],col)
    elif kind==6:
        shape([3,12,29,12,29,21,3,21])
        path([11,11,21,11,21,22,11,22,11,10],dark)
        shape([13,14,19,14,19,19,13,19],bright)
    elif kind==7:
        shape([8,5,24,5,26,27,19,27,16,14,13,27,6,27])
        path([8,10,24,10],dark)
    elif kind==8:
        shape([6,8,12,4,25,13,21,20,20,27,13,27])
        path([7,12,14,7],dark)
        path([12,22,20,17],col)
    elif kind==9:
        shape([6,11,8,6,11,14,11,5,14,5,15,13,16,3,19,3,19,13,22,7,24,7,23,17,28,13,28,17,21,24,21,28,11,28,10,20])
        path([11,23,21,23],dark)
    elif kind==10:
        shape([8,6,24,6,21,19,28,23,28,27,10,27,9,18])
        path([9,11,23,11],dark)
        path([10,22,19,22],col)
    elif kind==11:
        circle(16,18,9,bright)
        shape([10,8,13,5,19,5,22,8,16,15])
    elif kind==12:
        shape([16,4,26,14,16,28,6,14],bright)
        shape([16,8,22,14,16,23,10,14],col)
        path([16,9,13,14,16,20],c,1)
    elif kind==14:
        path([5,6,15,6,21,10,26,17,26,27,5,6],bright)
        path([9,24,26,7])
        path([21,7,26,7,26,12])
    elif wt=='Axe':
        path([6,27,25,6],bright,3)
        shape([11,7,23,8,26,22,19,19,15,12])
    elif wt=='Mace':
        path([6,27,20,13],bright,3)
        shape([12,9,17,4,27,8,28,16,22,20])
    elif kind==13 or seed%4==0:
        shape([8,21,22,6,28,4,26,11,12,24])
        path([5,27,11,21],bright,3)
        path([5,17,15,27],bright,3)
        path([12,21,26,6],col,1)
    elif seed%4==1:
        shape([18,3,6,18,14,18,11,29,26,12,18,12])
    elif seed%4==2:
        path([4,16,11,9,21,9,28,16,21,23,11,23,4,16])
        circle(16,16,4,bright)
    else:
        shape([16,3,19,13,28,16,19,19,16,29,13,19,4,16,13,13])
        circle(16,16,9,bright)
    return im.resize((n,n),Image.Resampling.LANCZOS)

# The places and the targets of Emblems.lua: a ground of their colour and a simple drawing, never the art of the game.
DRAGON=[4,21,8,15,6,8,12,11,13,4,18,9,24,10,30,16,28,20,22,18,25,23,18,21,15,27,11,24,5,28]
EMBLEMS={"inv_misc_head_dragon_01":("#8E2A1C",DRAGON),"inv_misc_head_dragon_black":("#3A2B4E",DRAGON),"ability_mount_jungletiger":("#A5661C","\u2618"),"inv_misc_ahnqirajtrinket_04":("#8C7320","\u2600"),
 "inv_misc_ahnqirajtrinket_01":("#6E5A2A","\u2600"),"inv_trinket_naxxramas04":("#4A5F34","\u2620"),"inv_staff_2h_raidhyjalc60_d_01":("#2F6B3A","\u2766"),"inv_sword_1h_raidbarrowc60_d_01":("#3B4E86","\u263e"),
 "ability_mount_whitedirewolf":("#5B6572","\u263d"),"inv_misc_head_quillboar_01":("#7A4A32","\u25b2"),"ability_rogue_blackjack":("#5A5146","\u2611"),"spell_nature_sleep":("#2E7059","\u273f"),"inv_misc_shell_01":("#2C5C78","\u2652"),
 "inv_misc_gear_01":("#7A5A28","\u2699"),"inv_misc_bone_humanskull_01":("#59554E","\u2620"),"spell_holy_innerfire":("#9A3B24","\u271a"),"racial_troll_berserk":("#8A6A2C","\u2600"),"inv_misc_stonetablet_04":("#6B6358","\u25a4"),
 "inv_misc_idol_03":("#3E7A3A","\u2638"),"inv_misc_bandana_03":("#93302B","\u2694"),"inv_misc_bone_orcskull_01":("#6B3A2C","\u2620"),"inv_misc_bone_dwarfskull_01":("#7C3F22","\u2692"),"spell_fire_incinerate":("#A1481C","\u2739"),
 "inv_misc_book_09":("#4B3B6B","\u270e"),"inv_misc_gem_amethyst_01":("#6A3A86","\u2666"),"spell_fire_volcano":("#A03A18","\u25b2"),"ability_warrior_savageblow":("#6E4630","\u2694"),"spell_holy_magicalsentry":("#3C4FA0","\u2726"),
 "inv_elemental_primal_water":("#2A5E94","\u2652"),"ability_hunter_pet_bear":("#6B4A30","\u2618"),"inv_crown_01":("#6B6A72","\u265b"),"inv_misc_key_15":("#6E5A2A","\u26bf"),"inv_misc_stonetablet_11":("#40706B","\u25a6"),
 "inv_misc_shovel_01":("#6A5636","\u2692"),"inv_banner_01":("#8A2F26","\u2691"),"inv_hammer_05":("#5C6470","\u2692"),"inv_misc_note_05":("#8A7440","\u270d"),"inv_misc_coin_08":("#8F7420","\u2742"),"inv_hammer_20":("#6A5C48","\u2692"),
 "inv_misc_monsterclaw_04":("#5F3A3A","\u2605"),"inv_jewelry_trinketpvp_01":("#3C5A9A","\u2655"),"spell_shadow_deathscream":("#5A2A2A","\u2620"),"spell_shadow_metamorphosis":("#5A2A7A","\u2638"),"spell_shadow_summonimp":("#7A5A1C","\u2668"),
 "spell_shadow_demonictactics":("#6A2A3A","\u2694"),"spell_shadow_summonfelhunter":("#3A6A3A","\u2618"),"inv_misc_spyglass_01":("#4A4A4A","\u25ce"),
 "inv_sword_04":("#8A3A2A","\u2694"),"inv_shield_04":("#3B5E8E",[16,4,27,8,26,18,16,28,6,18,5,8]),"spell_holy_flashheal":("#8C7320","\u271a"),"inv_potion_76":("#2A5E94","\u2697")}
@lru_cache(None)
def emblem(n,name,dim):
    from PIL import ImageFont
    ground,sign=EMBLEMS[name]
    im=Image.new('RGB',(128,128));d=ImageDraw.Draw(im)
    rgb=tuple(int(ground[i:i+2],16) for i in (1,3,5))
    if dim:rgb=(sum(rgb)//4,)*3
    for i in range(128):d.line((0,i,128,i),tuple(int(a*(1.15-.65*i/128)) for a in rgb))
    ink='#8E8A84' if dim else '#F4E7C8'
    if isinstance(sign,list):
        d.polygon([(x*4,y*4) for x,y in zip(sign[::2],sign[1::2])],ink)
        if sign is DRAGON:d.ellipse((66,52,74,60),fill='#1A1210')
    else:
        try:font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',92)
        except OSError:font=ImageFont.load_default()
        d.text((64,66),sign,font=font,fill=ink,anchor='mm')
    return im.resize((n,n),Image.Resampling.LANCZOS)
