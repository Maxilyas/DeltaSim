"""Sends a release of DeltaSim to CurseForge. Standard library alone, nothing to install.

    python tools/curseforge.py state                    what is left to publish for the version of the manifest
    python tools/curseforge.py notes [version]          its changelog, from docs/CURSEFORGE.md
    python tools/curseforge.py upload <zip> [--dry-run] the archive and its changelog; --dry-run sends nothing
    python tools/curseforge.py note <tag> <file>        writes on the GitHub release that CurseForge has the archive

The archive says everything about itself: its version and the version of the game it is for, the first number of ## Interface.
The numbers after it are test realms: the addon loads there, and CurseForge is not told, for its players are elsewhere.
The settings come from the environment, never from the command line, which a log or another process can show:

    CF_API_KEY         the key of the author. It goes to wow.curseforge.com alone and is never printed.
    CF_PROJECT_ID      the number of the project, or ## X-Curse-Project-ID in the manifest of the archive
    CF_RELEASE_TYPE    release, beta or alpha. Without it the number decides: beta before 1.0.0, release since
    CF_MANUAL_RELEASE  true: once approved, the file waits on CurseForge until its author publishes it

Without a key or without a project number nothing is sent: the reason is said and the command succeeds.
A version of the game that CurseForge does not know under the Forever flavour stops the command. It never falls
back on the nearest one.

.github/workflows/release.yml runs this. tests/publish.py plays it against a stand-in for the API.
API: https://support.curseforge.com/support/solutions/articles/9000197321-curseforge-upload-api"""
import hashlib,json,os,re,secrets,subprocess,sys,urllib.error,urllib.request
from pathlib import Path
from zipfile import ZipFile
root=Path(__file__).resolve().parents[1]
SITE='https://wow.curseforge.com'
PAGE='https://authors.curseforge.com/#/projects'
# Forever among the "game version types" of CurseForge: the number in its own links to the Forever addons
# (curseforge.com/wow/search?gameVersionTypeId=88568) and in the BigWigsMods packager. Checked against the name below.
FOREVER=88568
SENT='Envoyé sur CurseForge : fichier '

class Stop(Exception):
    """A reason to send nothing, in words for the owner of the project."""

# --- what the archive says ---

def field(manifest,name):
    found=re.search(r'(?m)^## '+re.escape(name)+r':[ \t]*(.*?)[ \t]*\r?$',manifest)
    return found[1] if found else None
def interfaces(manifest):return [int(n) for n in re.findall(r'\d+',field(manifest,'Interface') or '')]
def online(manifest):
    """The version that everybody plays: the first one of the line."""
    return interfaces(manifest)[:1]
def game(number):
    """16001 is the version 1.60.1 of the game."""
    return '%d.%d.%d'%(number//10000,number//100%100,number%100)
def read(path):
    """The manifest of an archive that CurseForge and the game would accept."""
    path=Path(path)
    if not path.is_file():raise Stop('Archive introuvable : %s'%path)
    with ZipFile(path) as z:
        if z.testzip():raise Stop('Archive abîmée : %s'%path.name)
        folders={n.split('/')[0] for n in z.namelist()}
        if folders!={'DeltaSim'} or 'DeltaSim/DeltaSim.toc' not in z.namelist():
            raise Stop('L’archive doit contenir le seul dossier DeltaSim, avec DeltaSim.toc. Trouvé : %s'%', '.join(sorted(folders)))
        manifest=z.read('DeltaSim/DeltaSim.toc').decode('utf-8-sig')
    version=field(manifest,'Version') or ''
    if not re.fullmatch(r'\d+\.\d+\.\d+',version):raise Stop('Version illisible dans le manifeste : %r'%version)
    if path.name!='DeltaSim-%s.zip'%version:raise Stop('Le fichier %s contient la version %s.'%(path.name,version))
    return version,manifest

def notes(version,text=None):
    """The changelog of a version: the lines under its title in docs/CURSEFORGE.md."""
    text=(text if text is not None else (root/'docs/CURSEFORGE.md').read_text(encoding='utf-8')).replace('\r\n','\n')
    found=re.search(r'(?ms)^## Changelog · '+re.escape(version)+r'[ \t]*$(.*?)(?=^## |\Z)',text)
    body=found[1].strip() if found else ''
    if not body:raise Stop('Pas de changelog pour la %s dans docs/CURSEFORGE.md. CurseForge en demande un.'%version)
    return body

# --- what CurseForge says ---

class NoRedirect(urllib.request.HTTPRedirectHandler):
    # The API answers directly. Following a redirection would carry the key to another address.
    def redirect_request(self,*_):return None

def call(path,key,site=SITE,body=None,kind=None,wait=60):
    request=urllib.request.Request(site+path,data=body,headers={'X-Api-Token':key,'User-Agent':'DeltaSim-release','Accept':'application/json'})
    if kind:request.add_header('Content-Type',kind)
    try:
        with urllib.request.build_opener(NoRedirect).open(request,timeout=wait) as answer:code,raw=answer.status,answer.read()
    except urllib.error.HTTPError as e:code,raw=e.code,e.read()
    except (urllib.error.URLError,OSError) as e:raise Stop('CurseForge ne répond pas (%s). Relance plus tard.'%getattr(e,'reason',e)) from None
    try:data=json.loads(raw)
    except ValueError:data=None
    if code==200 and data is not None:return data
    # The site repeats a key that it cannot read: "API token is malformed. Token provided: ...". Hidden before anything else.
    said=str(data.get('errorMessage') or '').replace(key,'…')[:300] if isinstance(data,dict) else ''
    why={401:'CurseForge refuse la clé CF_API_KEY : vérifie-la ou fais-en une nouvelle.',403:'Cette clé n’a pas le droit d’écrire dans ce projet.',
         404:'CurseForge ne connaît pas ce projet : vérifie son numéro.'}.get(401 if code==400 and 'token' in said.lower() else code,'CurseForge a refusé la demande.')
    raise Stop('%s (réponse %d%s)'%(why,code,' : '+said if said else ''))

def tags(numbers,versions,types=()):
    """The CurseForge numbers of the versions of the game, and those it does not know yet. Forever only: the same
    name under another flavour is another game."""
    for n in numbers:
        if n//100!=160:raise Stop('L’interface %d n’est pas une version de WoW Forever.'%n)
    if not numbers:raise Stop('Pas de ligne ## Interface dans le manifeste.')
    flavours={t['id'] for t in types if 'forever' in (str(t.get('name'))+' '+str(t.get('slug'))).lower()} if types else {FOREVER}
    if not flavours:raise Stop('CurseForge ne nomme plus aucune version « Forever ». Types connus : '+', '.join(sorted(str(t.get('name')) for t in types))[:400])
    known={v['name']:v['id'] for v in versions if v.get('gameVersionTypeID') in flavours}
    names=[game(n) for n in numbers]
    found=[(name,known[name]) for name in names if name in known]
    if not found:raise Stop('CurseForge ne propose pas %s pour WoW Forever. Versions connues : %s.'%(' ni '.join(names),', '.join(sorted(known)) or 'aucune'))
    return found,[name for name in names if name not in known]
def ask(key,numbers,site=SITE):
    versions=call('/api/game/wow/versions',key,site)
    try:types=call('/api/game/version-types',key,site)
    except Stop:types=()  # Not in the documentation: only a second look at the name of the flavour.
    return tags(numbers,versions,types)

# --- sending ---

def multipart(metadata,path):
    edge='deltasim'+secrets.token_hex(16)
    head=('--%s\r\nContent-Disposition: form-data; name="metadata"\r\n\r\n%s\r\n--%s\r\nContent-Disposition: form-data; name="file"; '
          'filename="%s"\r\nContent-Type: application/zip\r\n\r\n'%(edge,json.dumps(metadata,ensure_ascii=False),edge,Path(path).name)).encode()
    return head+Path(path).read_bytes()+('\r\n--%s--\r\n'%edge).encode(),'multipart/form-data; boundary='+edge

def say(*lines):
    """On screen, and on the page of the run when GitHub runs this."""
    text='\n'.join(lines);print(text,flush=True)
    if os.getenv('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a',encoding='utf-8') as f:f.write(text+'\n\n')
def notice(text,kind='notice'):
    if os.getenv('GITHUB_ACTIONS'):print('::%s title=CurseForge::%s'%(kind,text),flush=True)
    say(text)
def give(**values):
    """Results for the next steps of the workflow."""
    lines=''.join('%s=%s\n'%q for q in values.items());print(lines,end='',flush=True)
    if os.getenv('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'],'a',encoding='utf-8') as f:f.write(lines)

def upload(path,dry=False,env=os.environ,site=SITE):
    version,manifest=read(path);changes=notes(version);numbers=online(manifest);tests=interfaces(manifest)[1:]
    key=(env.get('CF_API_KEY') or '').strip()
    kind=(env.get('CF_RELEASE_TYPE') or '').strip().lower() or ('beta' if version.startswith('0.') else 'release')
    if kind not in ('alpha','beta','release'):raise Stop('CF_RELEASE_TYPE vaut %r. Choix : beta, release, alpha.'%kind)
    asked,written=(env.get('CF_PROJECT_ID') or '').strip(),(field(manifest,'X-Curse-Project-ID') or '').strip()
    if asked and written and asked!=written:raise Stop('Deux numéros de projet : %s dans CF_PROJECT_ID, %s dans l’archive. Rien n’est envoyé.'%(asked,written))
    project=asked or written
    if project and not project.isdigit():raise Stop('Le numéro de projet doit être un nombre, pas %r.'%project)
    metadata=dict(changelog=changes,changelogType='markdown',displayName='DeltaSim '+version,releaseType=kind)
    if (env.get('CF_MANUAL_RELEASE') or '').strip().lower()=='true':metadata['isMarkedForManualRelease']=True
    data=Path(path).read_bytes()
    say('**DeltaSim %s** · %s · %d octets · SHA-256 `%s`'%(version,kind,len(data),hashlib.sha256(data).hexdigest()),
        'Projet CurseForge : %s · version du jeu : %s'%(project or 'numéro absent',', '.join(map(game,numbers)) or 'absente'),
        *(['L’addon se charge aussi sur un royaume de test (%s) : CurseForge ne l’annonce pas.'%', '.join(map(game,tests))] if tests else []))
    missing=[text for text,there in (('le secret CF_API_KEY',key),('le numéro du projet (variable CF_PROJECT_ID)',project)) if not there]
    unknown=[]
    if key:
        found,unknown=ask(key,numbers,site)
        metadata['gameVersions']=[number for _,number in found]
        say('CurseForge les connaît sous : '+', '.join('%s = %d'%q for q in found))
        if unknown:notice('CurseForge ne propose pas encore %s. Le fichier sera marqué %s seulement.'%(', '.join(unknown),', '.join(name for name,_ in found)),'warning')
    if dry:
        print(json.dumps(metadata,ensure_ascii=False,indent=1))
        if missing:notice('Répétition : il manque %s. En vrai, rien ne serait envoyé.'%' et '.join(missing))
        else:notice('Répétition réussie : rien n’a été envoyé.')
        return None
    if missing:
        notice('Rien n’a été envoyé sur CurseForge : il manque %s. Voir docs/PUBLIER.md, puis relancer ce travail à la main.'%' et '.join(missing))
        return None
    body,content=multipart(metadata,path)
    answer=call('/api/projects/%s/upload-file'%project,key,site,body,content,600)
    number=answer.get('id') if isinstance(answer,dict) else None
    if not isinstance(number,int):raise Stop('Réponse inattendue de CurseForge après l’envoi. Regarde les fichiers du projet avant de relancer : '+PAGE)
    notice('DeltaSim %s est chez CurseForge, fichier %d. Il attend la modération : %s'%(version,number,PAGE))
    give(file=number)
    return number

# --- what is left to do ---

def gh(path,*args,text=None):
    """The API of GitHub, through the command that comes with its runners. It reads GH_TOKEN and GH_REPO."""
    return subprocess.run(['gh','api','repos/{owner}/{repo}/'+path,*args],cwd=root,input=text,capture_output=True,encoding='utf-8')
def release(tag):
    """The GitHub release of a tag, or nothing."""
    done=gh('releases/tags/'+tag)
    if done.returncode==0:return json.loads(done.stdout)
    if 'HTTP 404' in done.stderr:return None
    raise Stop('GitHub ne répond pas : '+done.stderr.strip()[:300])
def note(tag,number):
    """The memory of an upload: one line at the end of the GitHub release. state() reads it back."""
    found=release(tag)
    if not found:raise Stop('Pas de version %s sur GitHub.'%tag)
    body='%s\n\n%s%d\n'%((found.get('body') or '').rstrip(),SENT,int(number))
    done=gh('releases/%d'%found['id'],'--method','PATCH','--input','-',text=json.dumps(dict(body=body)))
    if done.returncode:raise Stop('GitHub a refusé la note : '+done.stderr.strip()[:300])
def state(version,found):
    """What a run has to do: github, make the release; curseforge, send its archive. One release for each version."""
    name='DeltaSim-%s.zip'%version
    if found and name not in [a['name'] for a in found.get('assets') or ()]:
        raise Stop('La version %s existe sur GitHub sans son fichier %s. Supprime-la, elle sera refaite.'%(version,name))
    sent=re.search(re.escape(SENT)+r'(\d+)',(found or {}).get('body') or '')
    return dict(version=version,tag='v'+version,zip=name,github=str(not found).lower(),curseforge=str(not sent).lower())

def main(args):
    try:
        if args[:1]==['state']:
            version=field((root/'DeltaSim/DeltaSim.toc').read_text(encoding='utf-8-sig'),'Version')
            notes(version);plan=state(version,release('v'+version));give(**plan)
            if 'true' not in (plan['github'],plan['curseforge']):say('La version %s est déjà publiée. Rien à faire.'%version)
        elif args[:1]==['notes']:
            print(notes(args[1] if args[1:] else field((root/'DeltaSim/DeltaSim.toc').read_text(encoding='utf-8-sig'),'Version')))
        elif args[:1]==['note'] and len(args)==3:note(args[1],args[2])
        elif args[:1]==['upload'] and args[1:] and set(args[2:])<={'--dry-run'}:upload(args[1],'--dry-run' in args)
        else:raise SystemExit(__doc__)
    except Stop as e:
        notice(str(e),'error');return 1
    return 0
if __name__=='__main__':
    # Windows consoles are not always in UTF-8.
    for stream in (sys.stdout,sys.stderr):stream.reconfigure(encoding='utf-8')
    sys.exit(main(sys.argv[1:]))
