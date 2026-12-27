"""The documents only name what is there: links, anchors, pictures, files, commands, the version. Every document can be
reached from README.md or CLAUDE.md. And no function of the addon takes the name of another. Standard library alone, one second. A new file has to be known to Git first.

    python tests/docs.py

The other suites read an archive with --zip. It holds no document: that option changes nothing here."""
import os,re,subprocess,sys,unicodedata
from fnmatch import fnmatch
from pathlib import Path,PurePosixPath
from posixpath import dirname,normpath
from urllib.parse import unquote
root=Path(__file__).resolve().parents[1]
os.chdir(root)
FIRST=('README.md','CLAUDE.md')

def tracked():
    """The list of Git, or the folder itself for a copy that came without it."""
    done=subprocess.run(['git','ls-files','-z'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,encoding='utf-8')
    names=done.stdout.split('\0')[:-1]
    if not names:
        for folder,below,found in os.walk('.'):
            below[:]=[d for d in below if d not in ('.git','.ref','__pycache__','apercus')]
            names+=[Path(folder,n).as_posix() for n in found]
    return {n for n in names if Path(n).is_file()}
FILES=tracked()
FOLDERS={str(d) for f in FILES for d in PurePosixPath(f).parents}
NAMES={PurePosixPath(f).name for f in FILES}
PAGES=sorted(f for f in FILES if f.endswith('.md'))
# What a reader opens: the pages, and the tables that are not the data of a test.
DOCUMENTS={*PAGES,*(f for f in FILES if f.endswith(('.csv','.txt')) and not f.startswith('tests/'))}
def text(name):return Path(name).read_text(encoding='utf-8-sig').replace('\r\n','\n')
def prose(page):
    """Without its blocks of code: a line of a shell is no title and no link."""
    return re.sub(r'(?ms)^[ \t]*(~~~|```).*?^[ \t]*\1[ \t]*$','',text(page))

# ---- links and anchors
def anchors(page):
    """The names that GitHub gives to the titles of a page, and those written by hand."""
    body,found,seen=prose(page),set(),{}
    for title in re.findall(r'(?m)^#{1,6}[ \t]+(.+?)[ \t]*#*$',body):
        title=re.sub(r'!?\[([^\]]*)\]\([^)]*\)',r'\1',title).lower()
        slug=''.join(c for c in title if c in ' -_' or c.isalnum() or unicodedata.category(c)[0]=='M').replace(' ','-')
        n=seen.get(slug,0);seen[slug]=n+1
        found.add(slug+('-%d'%n if n else ''))
    return found|set(re.findall(r'<a (?:id|name)="([^"]+)"',body))
def links(page):
    """(target, is it a picture) for each link of a page, in Markdown or in HTML. What stands between two ` is an example."""
    body=re.sub(r'`[^`\n]*`',lambda m:re.sub(r'[][()]',' ',m[0]),prose(page))
    pictures=set(re.findall(r'!\[[^\]]*\]\(([^()\s]+)',body))
    out=[(target,target in pictures) for target in re.findall(r'\]\(([^()\s]+(?:\([^()\s]*\))?)(?: "[^"]*")?\)',body)]
    return out+[(target,name=='src') for name,target in re.findall(r'\b(href|src)="([^"]+)"',body)]
def the_links():
    known={page:anchors(page) for page in PAGES};wrong,ways,count={},{},0
    for page in PAGES:
        for target,picture in links(page):
            if re.match(r'[a-z][a-z+.-]*:',target):continue # the rest of the world
            path,_,anchor=unquote(target).partition('#');count+=1
            path=normpath(str(PurePosixPath(dirname(page))/path)) if path else page
            ways.setdefault(page,set()).add(path)
            if path not in FILES and (picture or path not in FOLDERS):wrong.setdefault(page,[]).append(target)
            elif anchor and anchor not in known.get(path,()):wrong.setdefault(page,[]).append(target+' (no such title)')
    assert not wrong,('Links that lead nowhere',wrong)
    reached,todo=set(),list(FIRST)
    while todo:
        page=todo.pop()
        if page not in reached:reached.add(page);todo+=ways.get(page,())
    assert not DOCUMENTS-reached,('No link leads to',sorted(DOCUMENTS-reached))
    shown=set().union(*ways.values(),re.findall(r'docs/[\w./-]+',text('docs/curseforge/page.html')))
    unused=[f for f in FILES if f.startswith('docs/') and f.endswith(('.png','.jpg','.gif')) and f not in shown]
    assert not unused,('No page shows these pictures',sorted(unused))
    print('Links:',count,'of them,',len(DOCUMENTS),'documents, all reached from',' or '.join(FIRST),'OK')

# ---- files named in the text
# What a page may name although it is not here, by the start of its path or by its name, and where it lives.
ELSEWHERE={'DeltaSim.lua':'the file of the saved variables, on the computer of a player','.ref/':'the workspace of the references','apercus/':'the pictures that a check draws',
 'sim/':'WoWSims Forever','ui/':'WoWSims Forever','assets/':'WoWSims Forever','proto/':'WoWSims Forever',
 'Blizzard_':'the interface source of the client','Camelot/':'the same','Shared/':'the same','Mainline/':'the same','Interface/':'the folder of the game'}
OTHERS={'Wow_loader.dll':'the client','db.json':'WoWSims Forever','leftover_db.json':'WoWSims Forever','capabilities_auto_gen.ts':'WoWSims Forever'}
KINDS='lua|py|md|csv|json|go|ts|sh|js|yml|xml|toc|html|tga|png|jpg|gif|dll'
def named(word):
    if word in FILES or word in NAMES or word in OTHERS or word.startswith(tuple(ELSEWHERE)):return True
    if '*' in word:return any(fnmatch(f,word) or fnmatch(f,'*/'+word) for f in FILES)
    if '/' in word:return word.split('/')[0] not in FOLDERS and any(f.endswith('/'+word) for f in FILES)
    # The generated documentation of the client has one file for each of its systems.
    return word.endswith('Documentation.lua')
def the_names():
    wrong,count={},0
    for page in PAGES:
        body=re.sub(r'\]\([^)\s]*\)|(?:href|src)="[^"]*"|https?://\S+',' ',text(page))
        for line in body.split('\n'):
            words=[w.replace('../','') for w in re.findall(r'(?<![\w/<>.*-])((?:\.\./)*(?:[\w.*-]+/)*[\w.*-]*\w\.(?:%s))(?![\w/>])'%KINDS,line)]
            # Beside the path of a file that lives elsewhere, its neighbour goes by its name alone.
            far={PurePosixPath(w).suffix for w in words if w.startswith(tuple(ELSEWHERE))};count+=len(words)
            for word in words:
                if not named(word) and ('/' in word or PurePosixPath(word).suffix not in far):wrong.setdefault(page,set()).add(word)
    # And the other way round: a comment that sends to a page.
    for f in FILES:
        if f.endswith(('.lua','.py','.go','.sh','.yml','.js')):
            for word in re.findall(r'(?:docs/)?\b[A-Z][\w.-]*\.md\b',text(f)):
                count+=1
                if word not in FILES and word not in NAMES:wrong.setdefault(f,set()).add(word)
    assert not wrong,('These files are not in the repository. One that lives elsewhere goes in ELSEWHERE or OTHERS',wrong)
    print('Files:',count,'names, all of them known OK')

# ---- what the player types, and the version he reads
def the_commands():
    """Each word after /dsim is one that the addon reads."""
    modes=text('DeltaSim/Modes.lua');code=modes+text('DeltaSim/UI.lua')+text('DeltaSim/Roles.lua')
    known=set(re.findall(r'cmd=="([^"]+)"',code))
    for table in re.findall(r'(?ms)^(?:local pages|local rooms|D\.words)=\{(.*?)\}$',modes):known|={a or b for a,b in re.findall(r'\["([^"]+)"\]=|\b(\w+)=',table)}
    assert {'objectifs','atelier','goals','favori','role'}<=known,known
    said=[(page,word) for page in PAGES for word in re.findall(r'`/dsim ([a-zà-ÿ]+)',text(page))]
    assert not [q for q in said if q[1] not in known],('The addon does not know these words',[q for q in said if q[1] not in known])
    print('Commands:',len(said),'of them, all read by the addon OK')
def the_version():
    version=re.search(r'(?m)^## Version: (\S+)',text('DeltaSim/DeltaSim.toc'))[1]
    for page in ('README.md','ETAT.md','docs/GUIDE.md','docs/GUIDE.en.md'):
        assert re.search(r'(?<![\d.])'+re.escape(version)+r'(?![\d.])',text(page)[:900]),(page,'does not begin with the version',version)
    assert '\n### '+version+' · ' in text('ROADMAP.md'),('ROADMAP.md has no entry for',version)
    # What the window shows, and what tells the saved numbers of an older version from those of this one.
    assert 'A.build="%s"'%version in text('DeltaSim/Auto.lua'),('DeltaSim/Auto.lua has another version than',version)
    old={(page,v) for page in PAGES for v in re.findall(r'DeltaSim-(\d+\.\d+\.\d+)\.zip',text(page)) if v!=version}
    assert not old,('Older archives',old)
    print('Version:',version,'on the front page, in the state of the project, the history and both guides OK')

# ---- the code itself, for what no suite would name
STUBS={('DeltaSim/Roles.lua','R.other'),('DeltaSim/Roles.lua','R.also')} # written empty first, for the classes with one way to play
def the_functions():
    """Two functions of a file with one name: the second takes the place of the first without a word."""
    twice=[];count=0
    for f in sorted(f for f in FILES if f.startswith('DeltaSim/') and f.endswith('.lua')):
        seen={}
        for i,line in enumerate(text(f).split('\n'),1):
            m=re.match(r'(?:local )?function ([\w.:]+)\(',line)
            if not m:continue
            count+=1
            if m[1] in seen and (f,m[1]) not in STUBS:twice.append('%s:%d and %d %s'%(f,seen[m[1]],i,m[1]))
            seen[m[1]]=i
    assert not twice,('The same name twice',twice)
    print('Functions:',count,'of them, no name twice in a file OK')

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    the_functions();the_links();the_names();the_commands();the_version()
