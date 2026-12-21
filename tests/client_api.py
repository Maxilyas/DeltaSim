"""Every client function and event DeltaSim uses, checked against the interface source of the client.

    git clone --depth 1 --branch forever https://github.com/Gethe/wow-ui-source .ref/wow-ui-source
    python tests/client_api.py [path]

A name counts as known when the generated API documentation declares it or when the client's own
interface uses it. Optional names are those the addon calls through a guard, for other clients."""
import re,sys
from pathlib import Path
import ui

SOURCE=Path(sys.argv[1] if len(sys.argv)>1 and not sys.argv[1].startswith('--') else '.ref/wow-ui-source')
# Read behind a type check, with another path when absent.
OPTIONAL={'BankFrame','GetItemInfo','GetItemInfoInstant','GetContainerNumSlots','GetContainerItemLink','GetRealZoneText','GetInstanceInfo',
          'GetSpellTexture','GetTalentInfo','GetNumTalents','GetNumTalentTabs','GetTalentTabInfo','GetWeaponEnchantInfo','UnitCreatureFamily'}
def used():
    functions,events={},{}
    for f in ui.read('DeltaSim/DeltaSim.toc').splitlines():
        if not f.endswith('.lua') or f in ('Catalog.lua','Hunter.lua','Paladin.lua','Sources.lua','Leveling.lua','Levels.lua'):continue
        text=re.sub(r'--[^\n]*','',ui.read('DeltaSim/'+f))
        events.update((e,f) for e in re.findall(r'"([A-Z][A-Z]+(?:_[A-Z0-9]+)+)"',text) if not e.endswith(('SLOT','TOPLEFT')))
        code=re.sub(r'"(?:\\.|[^"\\\n])*"','""',text)
        functions.update((n,f) for n in re.findall(r'\bC_[A-Z]\w+\.[A-Z]\w+',code))
        for alias,space in re.findall(r'\blocal (\w+)\s*=\s*(C_[A-Z]\w+)',code):
            functions.update((space+'.'+n,f) for n in re.findall(r'\b'+alias+r'\.([A-Z]\w+)',code))
        defined=set(re.findall(r'\bfunction (?:\w+[.:])?(\w+)',code))|set(re.findall(r'\blocal (?:function )?(\w+)',code))
        for n in re.findall(r'(?<![\w.:])((?:Get|Unit|Is|Can|In|Set|Handle|Create)[A-Z]\w+)\b',code):
            if n not in defined:functions[n]=f
    return functions,events
def known():
    documented,events,body=set(),set(),[]
    base=SOURCE/'Interface/AddOns'
    for path in (base/'Blizzard_APIDocumentationGenerated').glob('*.lua'):
        text=path.read_text(encoding='utf-8',errors='replace')
        space=re.search(r'Namespace = "(\w+)"',text)
        for n in re.findall(r'Name = "(\w+)",\s*Type = "Function"',text):
            documented.add((space[1]+'.' if space else '')+n);documented.add(n)
        events.update(re.findall(r'LiteralName = "(\w+)"',text))
    for path in base.rglob('*'):
        if path.suffix in ('.lua','.xml'):body.append(path.read_text(encoding='utf-8',errors='replace'))
    return documented,events,set(re.findall(r'\b(?:C_\w+\.)?\w+','\n'.join(body)))
if __name__=='__main__':
    if not SOURCE.is_dir():raise SystemExit('Clone the client interface source first, see the top of this file.')
    functions,events=used();documented,declared,words=known()
    missing=[(n,f) for n,f in sorted(functions.items()) if n not in documented and n not in words]
    absent=[(n,f) for n,f in sorted(events.items()) if n not in declared and n not in words]
    print(len(functions),'client functions and',len(events),'event names used;',(SOURCE/'version.txt').read_text().strip())
    for n,f in missing:print('  function' if n not in OPTIONAL else '  optional',n,f)
    for n,f in absent:print('  event   ',n,f)
    unexpected=[n for n,_ in missing if n not in OPTIONAL]
    if unexpected:raise SystemExit('Unknown to this client: '+', '.join(unexpected))
