"""The sound of the film, made here from sine waves and noise: no sample, no music of anybody.

    python tools/promo/sound.py <out.wav>

The moments are those of tools/promo/stage.html: move one there, move it here. Needs numpy."""
import sys,wave
import numpy as np
RATE,LENGTH=48000,41.25
N=int(RATE*LENGTH);rng=np.random.default_rng(7)
dry,wet=np.zeros((N,2)),np.zeros((N,2))
D,FS,G,A,B,CS,E=73.42,92.5,98.0,110.0,123.47,138.59,82.41     # D major, second octave
def add(at,sound,level=1.0,room=.35,pan=0.0):
    """One sound at its second, partly sent to the room."""
    i=int(at*RATE);sound=sound[:max(0,N-i)]
    both=sound[:,None]*np.array([min(1,1-pan),min(1,1+pan)])*level
    dry[i:i+len(sound)]+=both*(1-room);wet[i:i+len(sound)]+=both*room
def t(length):return np.arange(int(length*RATE))/RATE
def swell(length,rise,fall):
    q=t(length);return np.clip(q/rise,0,1)**1.5*np.clip((length-q)/fall,0,1)**1.5
def smooth(x,cut):
    """A soft low-pass, twice, by its transform."""
    f=np.fft.rfftfreq(len(x),1/RATE);return np.fft.irfft(np.fft.rfft(x)/(1+(f/cut)**4),len(x))
def band(x,low,high):
    f=np.fft.rfftfreq(len(x),1/RATE);g=1/(1+(f/high)**4)*(1-1/(1+(f/low)**4));return np.fft.irfft(np.fft.rfft(x)*g,len(x))
def pad(at,length,notes,level,cut=900,rise=1.2,fall=1.4):
    """Strings from afar: three voices a note, slightly apart."""
    q=t(length)
    for k,f in enumerate([*notes,*(f*2 for f in notes if f*2>200)]):
        weight=.42*min(1,f/190)
        for v,(cents,pan) in enumerate(((-5,-.5),(0,0),(6,.5))):
            g=f*2**(cents/1200);x=sum(np.sin(2*np.pi*g*h*q+v*1.7+h)/h**1.15 for h in range(1,11))
            add(at,smooth(x*(1+.08*np.sin(2*np.pi*(4.6+.3*v)*q+k)),cut)*swell(length,rise,fall),weight*level/len(notes),.55,pan)
def boom(at,level=1.0,low=46,length=1.7):
    q=t(length);body=np.sin(2*np.pi*(low*q+34*(1-np.exp(-q*22))/22*2))*np.exp(-q*3.1)
    skin=smooth(rng.standard_normal(len(q)),420)*np.exp(-q*16)*6
    add(at,np.tanh((body+skin*.5)*1.3),level,.30)
def tick(at,level=.2,tone=2300):q=t(.05);add(at,np.sin(2*np.pi*tone*q)*np.exp(-q*110)+band(rng.standard_normal(len(q)),2500,7000)*np.exp(-q*160),level,.15)
def bell(at,f,level=.3,length=2.6,pan=0.0):
    q=t(length);x=sum(a*np.sin(2*np.pi*f*r*q)*np.exp(-q*d) for r,a,d in ((1,1,2.0),(2,.42,2.9),(2.76,.22,4.6),(4.07,.12,7),(5.4,.06,10)))
    add(at,x*np.clip(q/.003,0,1),level*1.35,.5,pan)
def whoosh(at,length=.7,level=.35,pan=(-.6,.6),up=True):
    q=t(length);x=rng.standard_normal(len(q));out=np.zeros(len(q));k=q/length
    for i,(low,high) in enumerate(((250,700),(600,1500),(1300,3200),(2600,6000))):
        middle=(i+.5)/4;middle=middle if up else 1-middle;out+=band(x,low,high)*np.exp(-((k-middle)/.24)**2)
    p=pan[0]+(pan[1]-pan[0])*k;out*=np.sin(np.pi*k)**1.3;i=int(at*RATE);n=min(len(q),N-i)
    both=np.stack([out*np.minimum(1,1-p),out*np.minimum(1,1+p)],1)[:n]*level;dry[i:i+n]+=both*.7;wet[i:i+n]+=both*.3
def pluck(at,f,level=.12,pan=0.0):
    level*=1.9
    q=t(.9);x=sum(np.sin(2*np.pi*f*h*q)/h**1.6*np.exp(-q*(4+h*1.6)) for h in range(1,7));add(at,x*np.clip(q/.004,0,1),level,.45,pan)
def fill(at,length,level=.16):
    """The bar that fills: a note that climbs, and the number that counts."""
    q=t(length);f=294*2**(q/length);add(at,smooth(np.sin(2*np.pi*np.cumsum(f)/RATE)+.4*np.sin(4*np.pi*np.cumsum(f)/RATE),2400)*np.sin(np.pi*np.clip(q/length,0,1))**.6,level,.4)
    for i in range(12):tick(at+length*i/12,.05,1900+i*90)
def good(at,level=.26):
    for i,f in enumerate((587.3,740,880,1174.7)):bell(at+i*.07,f,level*(1-.1*i),2.4,(-.3,.1,.3,0)[i])
# A sword falls. Is it better?
pad(0,8.6,(D,A,D*2),.24,520,1.6,1.2);pad(1.8,6.2,(A*2,D*4),.07,1400,2.2,1.6)
whoosh(.1,.62,.42,(0,0),False);boom(.62,.95);bell(.63,293.7,.16,3)
boom(1.9,.34,40);boom(2.35,.22,40);whoosh(2.75,.75,.24,(.5,-.5));whoosh(3.66,.45,.22,(-.2,.5));tick(3.8,.2,1500)
fill(4.3,.95);good(5.2,.30);boom(5.2,.42,55)
# Better, worse, too close
whoosh(7.75,.5,.26)
for at,notes,pan in ((8.22,(587.3,880),-.5),(8.84,(311.1,233.1),0),(9.46,(440,466.2),.5)):
    boom(at,.55,50);fill(at+.2,.75,.07)
    for i,f in enumerate(notes):bell(at+.72+i*.09,f,.2,1.8,pan)
pad(8.1,4.6,(D,A,FS*2),.22,700,.5,1);boom(10.6,.3,42)
# The arrow, three times
whoosh(12.05,.5,.26);pad(12.4,5.1,(G,B,D*2),.24,850,.6,1)
for at,ping,pan in ((12.7,13.25,-.6),(13.55,14.15,0),(14.4,15.0,.6)):
    boom(at,.4,52);bell(ping,880,.22,1.8,pan);bell(ping+.08,1174.7,.18,1.8,pan)
for i in range(7):tick(13.27+i*.06,.07,1500+i*130)
# Keep it
whoosh(16.95,.5,.26);pad(17.3,4.5,(B,D*2,FS*2),.22,750,.5,1);boom(17.4,.5);fill(17.65,.7,.07);good(18.92,.24);boom(18.92,.4,55)
# No setup. No pop-ups. Just the answer.
boom(21.65,.8);boom(22.48,.8);boom(23.24,1.0,44);bell(23.25,587.3,.2);bell(23.25,293.7,.2);pad(21.6,3.0,(A,E*2),.18,600,.4,.6)
# /dsim
pad(24.3,2.2,(A,E*2,A*2),.2,1200,.3,.3)
for i in range(5):tick(24.99+i*.09,.3,1300+37*i)
whoosh(25.45,.95,.5,(-.8,.8))
# The window: the music opens, four bars of 2.6 seconds
for bar,(root,notes) in enumerate(((D,(D*2,FS*2,A*2)),(B/2,(B,D*2,FS*2)),(G/2,(G,B,D*2)),(A/2,(A,CS*2/2,E*2)))):
    at=26.25+bar*2.6;boom(at,.9 if bar==0 else .6,46);pad(at-.1,2.95,notes,.30,1500,.25,.6);pad(at-.1,2.9,(root,root*2),.20,420,.2,.5)
    for i in range(16):
        f=notes[(0,1,2,1)[i%4]]*(4 if i%8>3 else 2);pluck(at+i*.1625,f,.105 if i%4 else .15,(-.45,.45)[i%2])
    for beat in (1,2,3):boom(at+beat*.65,.22,58,.5)
    if bar:whoosh(at-.3,.66,.30,(.7,-.7))
tick(32.81,.34,1500);good(32.95,.2)
# DeltaSim
whoosh(36.2,.5,.34);boom(36.7,1.0,42,2.4);pad(36.6,4.6,(D,A,D*2,FS*2,A*2),.36,1700,.3,2.6);good(36.75,.26);bell(38.4,1174.7,.12,2.6);boom(38.42,.35,48)
for i,f in enumerate((1174.7,1480,1760,2349)):bell(37.45+i*.09,f,.05,2,(-.6,-.2,.2,.6)[i])
# The room: two seconds of noise that dies
n=int(2.2*RATE);q=np.arange(n)/RATE;echo=rng.standard_normal((n,2))*np.exp(-q*3.0)[:,None];size=1<<int(np.ceil(np.log2(N+n)))
hall=np.stack([np.fft.irfft(np.fft.rfft(wet[:,c],size)*np.fft.rfft(smooth(echo[:,c],3800),size),size)[:N] for c in (0,1)],1);hall*=.55*np.sqrt((wet**2).mean()/(hall**2).mean())*1.6
mix=dry+wet*.35+hall;mix*=np.clip((LENGTH-np.arange(N)/RATE)/.5,0,1)[:,None];mix=np.tanh(mix/np.percentile(np.abs(mix),99.9)*.95)*.82
with wave.open(sys.argv[1],'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(RATE);w.writeframes((mix*32767).astype('<i2').tobytes())
power=np.abs(np.fft.rfft(mix.mean(1)))**2;f=np.fft.rfftfreq(N,1/RATE);share=[power[(f>=a)&(f<b)].sum()/power.sum() for a,b in ((0,60),(60,150),(150,500),(500,2000),(2000,20000))]
print('energy below 60, 150, 500, 2000 Hz and above:',' '.join('%.0f%%'%(100*q) for q in share))
print(sys.argv[1],'%.2f s'%LENGTH,'peak %.2f'%np.abs(mix).max())
