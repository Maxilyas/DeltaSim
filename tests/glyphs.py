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

