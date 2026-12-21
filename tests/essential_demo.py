"""Self-contained, offline tour of the Lua views. No script, web fonts or network."""
from base64 import b64encode
from html import escape
from pathlib import Path
import re
import ui

STYLE = """
*{box-sizing:border-box}
body{margin:0 auto;width:min(1032px,96vw);background:#040a14;color:#bad0e9;font:15px/1.5 "Segoe UI",sans-serif}
header,footer{margin:1em 0;display:flex;align-items:center;gap:1em;flex-wrap:wrap}
b,a{color:#61efdc}header b{letter-spacing:.1em}footer a{margin-left:auto}
main{position:relative;container-type:inline-size}
section{position:relative;display:none}
section:target,section:last-child{display:block;animation:open .15s ease-out}
section:target~section:last-child{display:none}
@keyframes open{from{opacity:.7;transform:translateY(3px)}}
img{display:block;width:100%}
section a,section span{position:absolute;text-decoration:none}
section a:hover,section a:focus-visible,span:hover{outline:2px solid #61efdc;background:#60ffdc0d}
section span{cursor:help}
aside{display:none;pointer-events:none;position:absolute;z-index:3;gap:.45em;font-size:1.45cqw}
aside div{border:1px solid #6987a5;background:#050914fc;color:white;white-space:pre-line;
 box-shadow:0 12px 30px #0009;border-radius:.35em;padding:.7em 1em;width:23cqw}
a:is(:hover,:focus-visible)+aside,span:is(:hover,:focus-visible)+aside{display:flex}
aside small{color:#7ee5dc;display:block;margin-bottom:.3em}
@media(prefers-reduced-motion:reduce){section{animation:none!important}}
"""


def build():
    g, v = ui.g, ui.g.mockView
    v.navigate(2)
    entries = v["items"]
    choices = {o.id:i for i,o in entries.items()}
    default = {i:next(j for j,r in obj.rows.items() if r.selected) for i,obj in entries.items()}
    parts = ['<!doctype html><html lang="fr"><meta charset="utf-8">',
             '<meta name="viewport" content="width=device-width,initial-scale=1">',
             '<title>DeltaSim · Aperçu Essentiel</title><style>'+STYLE+'</style>',
             '<header><b>DELTASIM</b>Aperçu hors jeu · Explore les trois onglets, les objets du butin et les deux mains.</header><main>']
    pages, links = set(), set()

    def capture(key):
        pages.add(key)
        ui.draw(1, "essentiel-"+key, strict=True)
        data = Path("apercus/essentiel-"+key+".png").read_bytes()
        src = b64encode(data).decode()
        parts.append(f'<section id="{key}"><img alt="DeltaSim · {key}" src="data:image/png;base64,{src}">')
        for c in ui.layout(1):
            if c.k != "hit":
                continue
            x, y = c.x, c.y
            dest = None
            if y == 4:
                dest = ("personnage","objet1-1","progression")[(x-230)//181]
            elif x == 724 and v.page in (1,3):
                dest = "objet1-1"
            elif y == 94 and x==175:
                dest = "objet1-1"
            elif y == 94 and x in (22,328):
                dest = "sacs" if x==22 else "banque"
            elif c.item in choices and (x==22 or v.page==1):
                i = choices[c.item]
                dest = f"objet{i}-{default[i]}"
            elif v.page==2 and x==502 and y in (293,459):
                dest = f"objet{choices[v.selected.id]}-{1 if y==293 else 2}"
            if not dest and not c.item:
                continue
            pos = f'left:{x/10.32}%;top:{y/6.94}%;width:{c.w/10.32}%;height:{c.h/6.94}%'
            label = escape((c.tip or key).splitlines()[0])
            if dest:
                links.add(dest)
                parts.append(f'<a href="#{dest}" aria-label="{label}" style="{pos}"></a>')
            else:
                parts.append(f'<span style="{pos}"></span>')
            if c.item:
                extra=escape(re.sub(r"\|cff[0-9a-fA-F]{6}|\|r","",c.nativeTip or ""))
                side = f'left:{(x+c.w+6)/10.32}%' if x<500 else f'right:{(1038-x)/10.32}%'
                vertical = f'top:{y/6.94}%' if y<337 else f'bottom:{(694-y-c.h)/6.94}%'
                parts.append(f'<aside style="{side};{vertical}">')
                if c.slot and g.DeltaSim.live.gear[c.slot]:
                    worn = g.DeltaSimCatalog["items"][g.DeltaSim.live.gear[c.slot]]
                    parts.append(f'<div><small>ÉQUIPÉ</small>{escape(worn.name)}</div>')
                parts.append(f'<div><small>APERÇU DU SURVOL</small>{label}\n{extra}</div></aside>')
        parts.append('</section>')

    v.navigate(3)
    capture("progression")
    v.navigate(2)
    for i, obj in entries.items():
        obj.open()
        initial=obj.focus
        for j, row in obj.rows.items():
            row.choose()
            capture(f"objet{i}-{j}")
        initial.choose()
    for i, key in ((1,"sacs"), (3,"banque")):
        v.setSource(i)
        capture(key)
    v.setSource(2)
    v.navigate(1)
    capture("personnage")
    assert links <= pages, links-pages
    parts.append('</main><footer>Maquette · Images et infobulles simulées. Les actions sur la fiche et le mode expert sont désactivés.'
                 '<a href="#personnage">Retour au personnage</a></footer></html>')
    Path("apercus/DeltaSim-Essentiel.html").write_text("\n".join(parts), encoding="utf-8")
    print("Offline tour OK,",len(pages),"views")
