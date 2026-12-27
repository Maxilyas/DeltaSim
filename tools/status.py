"""Rewrites the measured table of ETAT.md from the saved comparison files. Run after every --save."""
import json,re
from pathlib import Path
from statistics import mean
root=Path(__file__).resolve().parents[1]
# The cases of WoWSims in the words of the reports. tools/package.py writes VALIDATION.md with the same ones.
BUILDS=dict(mm='Précision',bm='Maîtrise des bêtes',sv='Survie distance',sv_melee='Survie mêlée',sv_weave='Survie hybride',unsealed_wrath='Vindicte',holy_shock='Horion sacré',fury='Fureur, deux armes',fury_2h='Fureur, arme à deux mains',arms='Armes')
OUTFITS=dict(pre='Pré-raid',bis='Phase 1',weapon='Arme remplacée',no_trinket='Bijou retiré',no_chest='Torse retiré',offhand='Arme gauche remplacée',ring='Anneau remplacé',feet='Bottes remplacées',enchant='Enchantement d’arme retiré')
# The classes that fight with spells, in the order of the reports.
CASTERS={'MAGE':'Mage','PRIEST':'Prêtre Ombre','PRIEST.smite':'Prêtre Châtiment','SHAMAN':'Chaman Élémentaire','DRUID':'Druide Équilibre','WARLOCK':'Démoniste'}
# The second engine of a class (DeltaSim/Stage.lua) has files of its own: their name, then its label, its part of the documents. Its changes one
# by one have a file (gear_), or stand among its cases.
SECOND=dict(enhancement=("Chaman Amélioration","CHAMAN.md#le-chaman-amélioration"),cat=("Druide Chat","DRUIDE.md#le-chat"))
def load(name):return json.loads((root/"tests"/name).read_text(encoding="utf-8"))
def second(name):return {k:load("%s_%sresults.json"%(name,k)) for k in ("","gear_","multi_","varied_") if (root/"tests"/("%s_%sresults.json"%(name,k))).exists()}
def fr(v,unit=" %"):return ("%.2f"%v).replace(".",",")+unit
def table():
    rogue=load("comparison.json");mana=load("combat_results.json");multi=load("multi_results.json");varied=load("varied_results.json");pets=load("pet_results.json")
    rows=[]
    def line(label,single,swaps,many,spread,goal):
        cells=[label,str(len(single)),fr(mean(single)),fr(max(single)),goal,
               fr(mean(swaps)," DPS") if swaps else "—",fr(mean(many)) if many else "—",fr(max(many)) if many else "—",fr(mean(spread)) if spread else "—"]
        rows.append("| "+" | ".join(cells)+" |")
    line("Voleur",[abs(100*(x["dps"]/x["wow"]-1)) for x in rogue],None,[abs(x["error"]) for x in multi if x["token"]=="ROGUE" and x["targets"]>1],None,"0,30 %")
    for key,label in (("HUNTER","Chasseur"),("PALADIN","Paladin"),("WARRIOR","Guerrier")):
        line(label,[abs(x["error"]) for x in mana if x["token"]==key],[abs(x["delta"]-x["reference"]) for x in mana if x["token"]==key and "delta" in x],
             [abs(x["error"]) for x in multi if x["token"]==key and x["targets"]>1],[abs(x["error"]) for x in varied if x["token"]==key],"0,50 %")
    spells={k:load("caster_%sresults.json"%k) for k in ("","gear_","multi_","varied_")}
    # The classes that fight with spells share their files (tests/casters.py).
    for key,label in CASTERS.items():
        mine={k:[x for x in v if x["token"]==key] for k,v in spells.items()}
        line(label,[abs(x["error"]) for x in mine[""]],[abs(x["delta"]-x["reference"]) for x in mine["gear_"] if x["delta"] or x["reference"]],
             [abs(x["error"]) for x in mine["multi_"] if x["targets"]>1],[abs(x["error"]) for x in mine["varied_"]],"0,50 %")
    for name,(label,_) in SECOND.items():
        mine=second(name)
        line(label,[abs(x["error"]) for x in mine[""]],[abs(x["delta"]-x["reference"]) for x in mine.get("gear_",mine[""]) if "delta" in x],
             [abs(x["error"]) for x in mine["multi_"] if x["targets"]>1],[abs(x["error"]) for x in mine["varied_"]],"0,30 %")
    def case(x):return BUILDS[x["name"]]+" · "+OUTFITS[x["gear"]].lower()
    worst=sorted(mana,key=lambda x:-abs(x["error"]))[:5]
    swaps=sorted([x for x in mana if "delta" in x],key=lambda x:-abs(x["delta"]-x["reference"]))[:4]
    return "\n".join([
     "| Classe | Cas à une cible | Écart absolu moyen | Maximum | Objectif | Erreur sur les changements de pièce | Plusieurs cibles | Maximum | Durée 180 ± 5 s |",
     "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",*rows,"",
     "Familiers du Chasseur, écart moyen sur le total de dix-neuf familles : "+fr(mean(abs(x["error"]) for x in pets))+".","",
     "Pires cas à une cible, pour le Chasseur, le Paladin et le Guerrier : "+" ; ".join("%s · %d s, %s, %s"%(case(x),x["duration"],"en raid" if x["buffed"] else "seul",("%+.2f %%"%x["error"]).replace(".",",")) for x in worst)+".","",
     "Pires changements de pièce, DeltaSim contre WoWSims, en DPS : "+" ; ".join("%s, %s contre %s"%(case(x),("%+.1f"%x["delta"]).replace(".",","),("%+.1f"%x["reference"]).replace(".",",")) for x in swaps)+".",
     "","Révision de référence : `"+mana[0]["revision"]+"`. 1 000 combats par cas et par moteur, sauf les familles de familiers ("+str(pets[0]["n"])+"), les références du Guerrier (5 000), celles des classes qui lancent des sorts (4 000 à 10 000), le Chaman Amélioration (3 000, et 5 000 à 10 000 pour ses références) et le Druide Chat (3 000, et 4 000). Hors jeu, sous Lua 5.1."])
if __name__=="__main__":
    path=root/"ETAT.md";block=table()
    text=path.read_bytes().decode("utf-8").replace("\r\n","\n")
    new,count=re.subn(r"(<!-- mesures:debut -->\n).*?(<!-- mesures:fin -->)",lambda m:m.group(1)+block+"\n"+m.group(2),text,flags=re.S)
    assert count==1,"markers missing in ETAT.md"
    path.write_bytes(new.replace("\n","\r\n").encode("utf-8"))
    print(block)
