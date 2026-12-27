"""The Priest who fights with Smite: his statistics digit for digit, the rules of his spells, his list. See docs/PRETRE.md. The numbers of
PriestCombat.lua and the pages at level 60 are in tests/priest.py.

python tests/smite.py                 everything
python tests/smite.py rules           only this part
python tests/smite.py edits talents   the changes of his page (tools/kept/smite.siml) behind tests/smite_talents_refs.json (or habits), for
                                      RS_EDITS of tools/caster_bench.go

Each rule is checked on one fight played event by event (E.trace), as in tests/priest.py."""
import sys
import casters,modules,priest
from check import luck
TOKEN="PRIEST.smite"
PAGE="525235031030001001-30515100002-3"
TALENTS=dict(powerInLight=dict(powerInLight=0),twinDisciplines=dict(twinDisciplines=0),holyPrecision=dict(holyPrecision=0),mentalStrength=dict(mentalStrength=0),
    mentalAgility=dict(mentalAgility=0),innerFocus=dict(innerFocus=0),meditation=dict(meditation=0),powerInfusion=dict(powerInfusion=0),holySpecialization=dict(holySpecialization=0),
    divineFury=dict(divineFury=0),searingLight=dict(searingLight=0),shadowFocus0=dict(shadowFocus=0),shadowFocus5=dict(shadowFocus=5),spiritualGuidance=dict(spiritualGuidance=5),
    mindBlast=dict(improvedMindBlast=5),shadowWordPain=dict(improvedShadowWordPain=2),darkInspiration=dict(darkInspiration=5),shadowWeaving=dict(shadowWeaving=3),
    devouringContagion=dict(devouringContagion=2),earlyDemise=dict(earlyDemise=2),darkness=dict(darkness=5))
# The talents of the two healing pages, for a healer who wants to know what he deals.
HEALERS=dict(disc="005005031330011531-335020030301",holy="00500502103-33505003030121531")
FOCUS="strict_sequence(cast inner_focus, cast devouring_plague)\n      if not dot(devouring_plague).is_active\n      and remaining_time >= 9s"
PLAGUE="cast devouring_plague\n      if not dot(devouring_plague).is_active\n      and remaining_time >= 9s\n      and spare(890)"
# WoWSims casts Inner Focus by itself where the page does not name it: without the plague it pays for a Mind Blast, and without the talent for nothing.
HABITS=dict(noDeath=("cast shadow_word_death if spare(340)","# none"),noPlague=(FOCUS,"strict_sequence(cast inner_focus, cast mind_blast)",PLAGUE,"# none"),penance=("# cast penance","cast penance"))
# Without Inner Focus the sequence of the page would cast the plague whatever is left, and the plague has half its price with Devouring Contagion.
BESIDE=dict(innerFocus=(FOCUS,"# none"),devouringContagion=("spare(890)","spare(445)"))
def edits(kind):
    """What RS_EDITS of tools/caster_bench.go must say to write one of the two files again."""
    if kind=="habits":return ";;".join("|".join((name,*change)) for name,change in HABITS.items())
    C=modules.load("PRIEST").globals().DeltaSimCharacter;out=[]
    for name,change in TALENTS.items():
        T=C.ParseTalentString(PAGE)
        for k,v in change.items():T[k]=v or None
        out.append("|".join((name,PAGE,C.TalentString(T),*BESIDE.get(name,()))))
    out+=["|".join((name,PAGE,code,*BESIDE.get(name,()))) for name,code in HEALERS.items()]
    return ";;".join(out)
if __name__=="__main__":
    if sys.argv[1:2]==["edits"]:print(edits(sys.argv[2]));sys.exit()
