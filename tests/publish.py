"""The archive and its way to CurseForge, without leaving this machine. Add --zip <archive> to check a release.

A small server on this machine stands in for the API of CurseForge: it answers with the shapes of its documentation
and of two scripts that upload to it every week (BigWigsMods/packager, Questie), and refuses what they say it refuses.
Nothing here opens a connection to the real one."""
import contextlib,io,json,os,re,sys,threading
from email import message_from_bytes
from fnmatch import fnmatch
from http.server import BaseHTTPRequestHandler,HTTPServer
from pathlib import Path
from zipfile import ZipFile
root=Path(__file__).resolve().parents[1]
os.chdir(root);sys.path[:0]=[str(root/'tools'),str(root/'tools/promo')]
import archive,curseforge as cf,proof

VERSION=archive.version()
KEY='not-a-real-key-0123456789'
# Numbers as CurseForge gives them. 1.60.1 also exists under another flavour here, which must never be taken.
VERSIONS=[dict(id=16630,gameVersionTypeID=67408,name='1.15.9',slug='1-15-9'),dict(id=99,gameVersionTypeID=517,name='1.60.1',slug='1-60-1'),
 dict(id=17053,gameVersionTypeID=88568,name='1.60.1',slug='1-60-1'),dict(id=16900,gameVersionTypeID=517,name='12.1.0',slug='12-1-0')]
TYPES=[dict(id=517,name='WoW Retail',slug='wow_retail'),dict(id=67408,name='WoW Classic',slug='wow_classic'),dict(id=88568,name='WoW Forever',slug='wow_forever')]

class Site(BaseHTTPRequestHandler):
    calls=[];versions=VERSIONS;types=TYPES;answer=(200,{'id':20402})
    def log_message(self,*_):pass
    def reply(self,code,data,**headers):
        raw=data if isinstance(data,bytes) else json.dumps(data).encode()
        self.send_response(code)
        for name,value in headers.items():self.send_header(name,value)
        self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
    def known(self):
        key=self.headers.get('X-Api-Token')
        if key==KEY:return True
        # Both answers were read on the real site: no key at all, then one that is not a key, which it repeats. The filler
        # puts the key across the place where the message is cut.
        if key and 'old' not in key:self.reply(400,{'errorCode':400,'errorMessage':'x'*250+' API token is malformed. Token provided: %s.'%key})
        else:self.reply(401,{'errorCode':401,'errorMessage':'You must provide an API token using the `X-Api-Token` header.'})
    def do_GET(self):
        Site.calls.append(('GET',self.path))
        if not self.known():return
        if self.path=='/api/game/wow/versions':self.reply(200,Site.versions)
        elif self.path=='/api/game/version-types' and Site.types is not None:self.reply(200,Site.types)
        else:self.reply(404,b'<html>not found</html>')
    def do_POST(self):
        raw=self.rfile.read(int(self.headers['Content-Length']))
        Site.calls.append(('POST',self.path,self.headers['Content-Type'],raw))
        if not self.known():return
        code,data=Site.answer
        if code==302:self.reply(302,b'<html>moved</html>',Location='http://127.0.0.1:%d/error'%self.server.server_port)
        else:self.reply(code,data)

def play(site,path,dry=False,**env):
    """One upload: its result or its reason to stop, what it printed and what the site received."""
    Site.calls=[];out=io.StringIO();result=reason=None
    with contextlib.redirect_stdout(out):
        try:result=cf.upload(path,dry,env,site)
        except cf.Stop as e:reason=str(e)
    said=out.getvalue()+(reason or '')
    assert KEY not in said,'the key was printed'
    return result,reason,said,Site.calls

def the_archive(path):
    """What CurseForge and the game ask of it, and what the sources give."""
    # Another machine may carry another zlib: the same files are then packed in other bytes, which is no error.
    same=archive.compare(path);assert same in ('identical','same files, compressed by another zlib'),same
    version,manifest=cf.read(path)
    assert version==VERSION and all(n//100==160 for n in cf.interfaces(manifest))
    infos=ZipFile(path).infolist();names=[i.filename for i in infos]
    scripts=['DeltaSim/'+line.strip() for line in manifest.splitlines() if line.strip().endswith('.lua')]
    art=sorted('DeltaSim/Art/'+p.name for p in Path('DeltaSim/Art').glob('*.tga'))
    # The order and the marks of the archives delivered since 0.24.0: the same sources keep the same SHA-256.
    assert names==['DeltaSim/DeltaSim.toc','DeltaSim/Bindings.xml',*scripts,*art,'DeltaSim/LICENSE'] and all(n.isascii() for n in names)
    assert {(i.date_time,i.compress_type,i.create_system,i.external_attr) for i in infos}=={((2026,12,19,0,0,0),8,3,0o100644<<16)}
    print('Archive:',path.name,len(names),'files, against its sources:',same,'OK')

def changelogs():
    """One for this version and for every other title. A line for each change: CurseForge breaks a list that is cut."""
    text=(root/'docs/CURSEFORGE.md').read_text(encoding='utf-8').replace('\r\n','\n')
    titles=re.findall(r'(?m)^## Changelog · (\S+)$',text)
    assert titles[0]==VERSION and len(titles)==len(set(titles)),titles[:2]
    for version in titles:
        lines=cf.notes(version,text).split('\n')
        assert all(re.match(r'- \S',line) for line in lines),(version,'one line for each change, none cut in two')
    try:cf.notes('9.9.9',text)
    except cf.Stop:pass
    else:raise AssertionError('a version without a changelog went through')
    print('Changelogs:',len(titles),'versions, the first one is',VERSION,'OK')

HOME='https://raw.githubusercontent.com/Maxilyas/DeltaSim/main/'
KEPT={'h2','h3','p','ul','li','strong','em','code','hr','img','a'} # what the page needs and CurseForge keeps
def picture(path):
    from PIL import Image
    assert path.is_file() and path.stat().st_size<2_000_000,path
    with Image.open(path) as img:return img.size
def the_page():
    """The text that players read: what CurseForge accepts, pictures that exist, claims that the results still prove."""
    from html.parser import HTMLParser
    page=(root/'docs/curseforge/page.html').read_text(encoding='utf-8');fields=(root/'docs/CURSEFORGE.md').read_text(encoding='utf-8')
    images,links,tags=[],[],set()
    class Reader(HTMLParser):
        def handle_starttag(self,tag,attrs):
            q=dict(attrs);tags.add(tag)
            if tag=='img':images.append(q);assert set(q)=={'src','alt','width','height'} and q['alt'],q
            elif tag=='a':links.append(q['href'])
            else:assert not q,(tag,q)
    Reader().feed(page)
    assert tags<=KEPT and set(links)=={'https://github.com/wowsims/forever','https://github.com/Maxilyas/DeltaSim/issues'},(tags-KEPT,links)
    for q in images:
        assert q['src'].startswith(HOME),q['src']
        wide,high=picture(root/q['src'][len(HOME):]);w,h=int(q['width']),int(q['height'])
        assert w<=836 and wide>=w and abs(high*w/wide-h)<1.5,(q['src'],wide,high,w,h)
    # English comes first. Nothing that a version would date, no address of a person.
    assert 0<page.index('Need or pass?')<page.index('<h2>Français</h2>')<page.index('Besoin ou passer') and VERSION not in page and '@' not in page+fields
    # The classes that fight are those that were measured, within half a percent on one target.
    # The second engine of a class goes by the name of its role.
    names=dict(ROGUE='Rogue',HUNTER='Hunter',PALADIN='Retribution Paladin',MAGE='Mage',WARRIOR='Arms and Fury Warrior',PRIEST='Shadow Priest',SHAMAN='Elemental Shaman',DRUID='Balance Druid',WARLOCK='Warlock',**{'SHAMAN.enhancement':'Enhancement Shaman','DRUID.cat':'Cat Druid','PRIEST.smite':'Smite Priest'})
    # A class of which only some roles fight says which: the lists of the modules are those of the page.
    fights={t:set(re.findall(r'\["(\w+)"\]=true',m[1])) for t in names if '.' not in t for m in [re.search(r'fights=\{(.*?)\}',Path('DeltaSim/%s.lua'%t.capitalize()).read_text(encoding='utf-8')) if t!='ROGUE' else None] if m}
    assert fights==dict(PALADIN={'retribution','holy','tank'},WARRIOR={'arms','fury','tank'},PRIEST={'shadow','smite','disc','holy'},SHAMAN={'elemental','enhancement','restoration'},DRUID={'balance','cat','bear'}),('docs/curseforge/page.html names the roles that fight, in both languages',fights)
    gaps={token:float(gap) for token,gap in re.findall(r'([A-Z]+(?:\.[a-z]+)?)(?:"\])?=\{cases=\d+,gap=([\d.]+)',proof.text())}
    assert proof.fresh() and max(gaps.values())<.5,gaps
    # Kinds of warriors share a name: commas part the classes.
    said=re.search('<strong>(Rogue, .*?):</strong>',page)[1].split(', ')
    # A tank and a healer are asked for something else than damage: they have their own lines.
    holds='Protection Warrior and Paladin, Bear Druid at level 60'
    heals='Discipline and Holy Priest, Holy Paladin, Restoration Shaman at level 60'
    others={'WARRIOR.tank':holds,'PALADIN.tank':holds,'DRUID.tank':holds,'PRIEST.heal':heals,'PALADIN.heal':heals,'SHAMAN.heal':heals}
    assert all('<strong>%s:</strong>'%others[t] in page for t in gaps if t not in names),(list(others.values()),list(gaps))
    assert sorted(said)==sorted(names[t] for t in gaps if t in names),('docs/curseforge/page.html names the classes that fight, in both languages',said,list(gaps))
    # The fields to copy.
    summary=re.search(r'\| Summary \| `(.*?)` \|',fields)[1];assert len(summary)<=150,len(summary)
    assert picture(root/'docs/media/deltasim.png')==(400,400)
    rows=re.findall(r'\| \[(\d-[\w-]+)\.jpg\]\(curseforge/\1\.jpg\) \| (.*?) \| (.*?) \|',fields);import promo
    assert [(a,b,c) for a,b,c in rows]==[q[:3] for q in promo.GALLERY] and all(picture(root/'docs/curseforge'/(a+'.jpg'))==(1920,1080) for a,_,_ in rows),rows
    print('Page:',len(images),'pictures in the text,',len(rows),'in the gallery, summary of',len(summary),'letters, largest gap with WoWSims %.2f %% OK'%max(gaps.values()))

def the_workflow():
    """The rules that keep the key safe. A comment is easy to miss, a red test is not."""
    text=(root/'.github/workflows/release.yml').read_text(encoding='utf-8')
    code='\n'.join(re.sub(r'(^|\s)#.*','',line) for line in text.split('\n'))
    assert '\r' not in text and all(re.fullmatch(r'actions/[\w-]+@[0-9a-f]{40}',name) for name in re.findall(r'uses: (\S+)',code)),'actions of GitHub, each at one commit'
    assert re.search(r'(?m)^on:\n  push:\n    branches: \[main\]\n  workflow_dispatch:',code) and 'pull_request' not in code and re.search(r'(?m)^permissions: \{\}$',code)
    jobs=dict(re.findall(r'(?ms)^  (\w+):\n(.*?)(?=^  \w+:\n|\Z)',code[code.index('\njobs:\n')+7:]))
    assert list(jobs)==['version','checks','release','curseforge','note'],list(jobs)
    assert [n for n,j in jobs.items() if 'secrets.' in j]==['curseforge'] and code.count('secrets.')==1 and 'CF_API_KEY: ${{ secrets.CF_API_KEY }}' in jobs['curseforge']
    assert [n for n,j in jobs.items() if 'contents: write' in j]==['release','note'] and 'pip' not in jobs['curseforge']+jobs['release']+jobs['note']
    assert all("github.ref == 'refs/heads/main' && !github.event.repository.fork" in jobs[n] for n in ('release','curseforge')) and 'environment: curseforge' in jobs['curseforge']
    # Expressions reach a script through its environment: a title or a tag is never read as a command.
    assert not re.search(r'(?m)^\s+run: .*\$\{\{ (?!matrix\.)',code),'an expression inside a script'
    import suites
    parts=[int(n) for n in re.search(r'part: \[([\d, ]+)\]',code)[1].split(',')];n=int(re.search(r'--part "\$\{\{ matrix\.part \}\}/(\d+)"',code)[1])
    assert parts==list(range(1,n+1)) and sorted(s for i in parts for s in suites.share(i,n))==sorted(suites.SUITES)
    # What the suites read of WoWSims is what the job downloads: a file that is missing there only fails after the merge.
    taken=[p.strip("'") for p in re.search(r'sparse-checkout set --no-cone (.*)',code)[1].split()]
    read={(s,p) for s in {s.split()[0] for s in suites.SUITES} for p in re.findall(r"""(?:\.ref/forever/|FOREVER/["'])([\w./-]+)""",Path('tests/%s.py'%s).read_text(encoding='utf-8'))}
    missing=[(s,p) for s,p in sorted(read) if not any(('/'+p+'/').startswith(q) if q.endswith('/') else fnmatch('/'+p,q) for q in taken)]
    assert len(read)>4 and not missing,('Add these to the sparse checkout of release.yml',missing)
    print('Workflow: pinned actions, one job with the key, no pull request,',len(suites.SUITES),'suites in',n,'parts, each once,',len(read),'paths of WoWSims OK')

def versions():
    """The right flavour or nothing."""
    def of(numbers,known=VERSIONS,types=TYPES):
        try:return cf.tags(numbers,known,types)
        except cf.Stop as e:return str(e)
    assert cf.game(16001)=='1.60.1' and cf.game(16010)=='1.60.10'
    assert of([16001])==([('1.60.1',17053)],[]) and of([16001],types=())==([('1.60.1',17053)],[])
    assert of([16001,16002])==([('1.60.1',17053)],['1.60.2'])
    assert 'ne propose pas 1.60.2' in of([16002]) and 'Versions connues : 1.60.1' in of([16002])
    assert 'ne propose pas' in of([16001],[v for v in VERSIONS if v['id']!=17053])
    assert 'ne nomme plus' in of([16001],types=TYPES[:2])
    assert '120100' in of([120100]) and '11509' in of([16001,11509]) and '## Interface' in of([])
    print('Game versions: Forever only, unknown ones said, never the nearest OK')

def uploads(path):
    server=HTTPServer(('127.0.0.1',0),Site);threading.Thread(target=server.serve_forever,daemon=True).start()
    site='http://127.0.0.1:%d'%server.server_port;os.environ['no_proxy']='127.0.0.1'
    good=dict(CF_API_KEY=KEY,CF_PROJECT_ID='1234567')
    result,reason,said,calls=play(site,path,**good)
    assert result==20402 and not reason and [c[:2] for c in calls]==[('GET','/api/game/wow/versions'),('GET','/api/game/version-types'),('POST','/api/projects/1234567/upload-file')],(reason,calls)
    # What the site received, read by another parser than the one that wrote it.
    parts={p.get_param('name',header='content-disposition'):p for p in message_from_bytes(b'Content-Type: '+calls[2][2].encode()+b'\r\n\r\n'+calls[2][3]).get_payload()}
    assert set(parts)=={'metadata','file'} and parts['file'].get_filename()==path.name and parts['file'].get_payload(decode=True)==path.read_bytes()
    sent=json.loads(parts['metadata'].get_payload(decode=True))
    manifest=cf.read(path)[1];tests=cf.interfaces(manifest)[1:]
    assert sent==dict(changelog=cf.notes(VERSION),changelogType='markdown',displayName='DeltaSim '+VERSION,releaseType='beta',gameVersions=[17053]),sent
    # The version that everybody plays, alone. A test realm is said in the log, never to the site.
    assert cf.online(manifest)==cf.interfaces(manifest)[:1] and cf.online('## Interface: 16002, 16001')==[16002]
    if tests:assert 'royaume de test (%s)'%', '.join(map(cf.game,tests)) in said and 'version du jeu : %s'%cf.game(cf.online(manifest)[0]) in said
    # Nothing leaves without a key, without a project or during a rehearsal.
    for env in ({},dict(CF_PROJECT_ID='1234567'),dict(CF_API_KEY=KEY),dict(CF_API_KEY='  ',CF_PROJECT_ID='1234567')):
        for dry in (False,True):
            result,reason,said,calls=play(site,path,dry,**env)
            assert result is None and not reason and not any(c[0]=='POST' for c in calls) and ('Rien n’a été envoyé' in said or dry and 'Répétition' in said),(env,said)
    result,reason,said,calls=play(site,path,True,**good);assert result is None and not reason and [c[0] for c in calls]==['GET','GET'] and '17053' in said
    # The settings of the owner.
    def metadata(**env):
        calls=play(site,path,**good,**env)[3]
        return json.loads(re.search(rb'name="metadata"\r\n\r\n(.*?)\r\n--',calls[2][3],re.S)[1])
    assert metadata(CF_RELEASE_TYPE='release')['releaseType']=='release' and metadata(CF_MANUAL_RELEASE='true')['isMarkedForManualRelease'] is True
    assert 'isMarkedForManualRelease' not in metadata(CF_MANUAL_RELEASE='')
    def refused(word,**env):
        result,reason,_,calls=play(site,path,**{**good,**env});assert result is None and word in (reason or ''),(word,reason);return calls
    assert not refused('CF_RELEASE_TYPE',CF_RELEASE_TYPE='stable') and not refused('doit être un nombre',CF_PROJECT_ID='deltasim')
    assert not any(c[0]=='POST' for c in refused('refuse la clé',CF_API_KEY='an-old-one'))
    broken='pasted-with-a-mistake';said=play(site,path,CF_API_KEY=broken,CF_PROJECT_ID='1')[2]
    assert 'réponse 400' in said and broken[:8] not in said,said
    # What the site answers when something is wrong. A redirection is not followed: the key stays here.
    for code,data,word in ((401,{'errorMessage':'expired'},'refuse la clé'),(403,{'errorMessage':'no'},'pas le droit'),(404,b'<html>','ne connaît pas ce projet'),
      (400,{'errorCode':1018,'errorMessage':'Invalid game version '+KEY},'Invalid game version'),(302,None,'réponse 302'),(500,b'oops','réponse 500'),(200,b'<html>','réponse 200'),(200,{'ok':1},'inattendue')):
        Site.answer=(code,data);calls=refused(word);assert [c[0] for c in calls]==['GET','GET','POST'],(code,calls)
    Site.answer=(200,{'id':20402})
    Site.types=None;assert play(site,path,**good)[0]==20402;Site.types=TYPES
    Site.versions=[v for v in VERSIONS if v['gameVersionTypeID']!=88568];assert not any(c[0]=='POST' for c in refused('ne propose pas'));Site.versions=VERSIONS
    server.shutdown();server.server_close()
    assert 'ne répond pas' in play(site,path,**good)[1]
    print('Uploads: metadata and file, rehearsal, missing key, wrong key, wrong project, refusals, no redirection OK')

def projects(tmp):
    """The number of the project from the archive, and two numbers that disagree."""
    def made(line,name=None,text=None):
        out=tmp/(name or 'DeltaSim-%s.zip'%VERSION)
        manifest=text if text is not None else archive.manifest().replace('## X-License',line+'## X-License')
        with ZipFile(out,'w') as z:z.writestr('DeltaSim/DeltaSim.toc',manifest)
        return out
    def why(path,**env):
        out=io.StringIO()
        with contextlib.redirect_stdout(out):
            try:cf.upload(path,True,env)
            except cf.Stop as e:return str(e)
        return out.getvalue()
    assert 'Projet CurseForge : 42 ' in why(made('## X-Curse-Project-ID: 42\r\n'))
    assert 'Deux numéros' in why(made('## X-Curse-Project-ID: 42\r\n'),CF_PROJECT_ID='43') and 'Projet CurseForge : 42 ' in why(made('## X-Curse-Project-ID: 42\n'),CF_PROJECT_ID='42')
    assert 'contient la version' in why(made('','DeltaSim-1.2.3.zip')) and 'introuvable' in why(tmp/'nothing.zip')
    with ZipFile(tmp/'DeltaSim-0.0.1.zip','w') as z:z.writestr('README.md','x')
    assert 'le seul dossier DeltaSim' in why(tmp/'DeltaSim-0.0.1.zip')
    print('Project number: variable or manifest, never two; damaged and foreign archives refused OK')

def states():
    """What a run has to do, after any interruption."""
    name='DeltaSim-1.2.3.zip'
    def of(found):
        s=cf.state('1.2.3',found);return s['github'],s['curseforge'],s['tag'],s['zip']
    done=dict(id=7,body='x',assets=[dict(name=name)])
    assert of(None)==('true','true','v1.2.3',name) and of(done)==('false','true','v1.2.3',name)
    # The line that note() writes is the one that state() reads.
    store={'v1.2.3':dict(done)}
    def fake(path,*args,text=None):
        class Done:returncode,stdout,stderr=0,'',''
        tag=path.removeprefix('releases/tags/')
        if args:assert path=='releases/7' and args==('--method','PATCH','--input','-');store['v1.2.3'].update(json.loads(text))
        elif tag in store:Done.stdout=json.dumps(store[tag])
        else:Done.returncode,Done.stderr=1,'gh: Not Found (HTTP 404)' if tag=='v9.9.9' else 'gh: Bad gateway (HTTP 502)'
        return Done
    real,cf.gh=cf.gh,fake
    try:
        assert cf.release('v9.9.9') is None
        try:cf.release('v0.0.0');raise AssertionError('an answer that GitHub did not give')
        except cf.Stop as e:assert '502' in str(e)
        cf.note('v1.2.3','77');assert of(cf.release('v1.2.3'))[:2]==('false','false') and store['v1.2.3']['body'].startswith('x\n')
    finally:cf.gh=real
    try:of(dict(done,assets=[]));raise AssertionError('a release without its file')
    except cf.Stop:pass
    print('Runs: new version, already on GitHub, already sent, GitHub silent, release without its file OK')

if __name__=='__main__':
    import tempfile
    path=Path(sys.argv[sys.argv.index('--zip')+1]).resolve() if '--zip' in sys.argv else None
    with tempfile.TemporaryDirectory() as folder:
        if not path:
            path=Path(folder)/('DeltaSim-%s.zip'%VERSION);path.write_bytes(archive.content())
        the_archive(path);changelogs();the_page();the_workflow();versions();uploads(path);states()
        (Path(folder)/'other').mkdir();projects(Path(folder)/'other')
