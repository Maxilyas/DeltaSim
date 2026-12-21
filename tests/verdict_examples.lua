-- Reproducible inputs for DeltaSim.verdict.item, one per state a view has to draw.
-- `plan` has the shape produced by Loot.plan and Loot.score (nil before any calculation).
-- `expect` lists the fields to find on the item verdict, `rows` those of each slot and
-- `absent` the fields that must not exist. Numbers are raw, as the engine returns them.
local sim={method="simulation",unit="DPS"}
local score={method="score",unit="EP"}
local weapon={id=17068,key="17068/0",slots={16,17},name="Deathbringer"}
local shoulders={id=8250,key="8250/0",slots={3},name="Imperial Red Mantle"}
local ring={id=18821,key="18821/0",slots={11,12},name="Quick Strike Ring"}
local hat={id=9492,key="9492/0",slots={1},name="Electromagnetic Gigaflux Reactivator"}
local examples={}
local function example(name,item,env,plan,expect)
 if plan and plan.rows and plan.best then plan.best=plan.rows[plan.best] end
 examples[#examples+1]={name=name,item=item,env=env,plan=plan,expect=expect}
end

-- The example of docs/RELAIS.md: one slot, 2 000 fights, a clear gain.
example("gain",{id=19019,key="19019/0",slots={16},name="Thunderfury"},sim,
 {n=2000,dps=1000,notes={},best=1,rows={{slot=16,old=17068,index=2,ench=1900,enchantName="Enchant Weapon - Crusader",delta=35.56,margin=2.74,dps=1035.56}}},
 {status="gain",slot=16,delta=35.56,margin=2.74,samples=2000,partial=false,direction="gain",settled=true,percent=3.556,
  rows={{slot=16,method="simulation",unit="DPS",status="gain",delta=35.56,margin=2.74,samples=2000,partial=false,enchant="Crusader",reasons={},warnings={}}}})
example("loss",shoulders,sim,
 {n=200,dps=1012.5,notes={},best=1,rows={{slot=3,old=16708,index=2,delta=-12.4,margin=3.1,dps=1000.1,details={"|cffff6666-14 Agi|r   |cff00ff00+8 PA|r"}}}},
 {status="loss",slot=3,delta=-12.4,margin=3.1,samples=200,partial=false,direction="loss",
  rows={{status="loss",reasons={"|cffff6666-14 Agi|r   |cff00ff00+8 PA|r"},warnings={}}}})
example("equal",shoulders,sim,
 {n=60,dps=1012.5,notes={},best=1,rows={{slot=3,old=8250,index=2,delta=0,margin=0,dps=1012.5}}},
 {status="equal",delta=0,margin=0,samples=60,direction="equal",percent=0,rows={{status="equal"}}})
-- A margin that touches zero is uncertain, including the exact boundary.
example("uncertain at the boundary",shoulders,sim,
 {n=200,dps=1012.5,notes={},best=1,rows={{slot=3,old=16708,index=2,delta=2,margin=2,dps=1014.5}}},
 {status="uncertain",delta=2,margin=2,direction="uncertain",partial=false,rows={{status="uncertain"}}})
example("uncertain around zero",shoulders,sim,
 {n=200,dps=1012.5,notes={},best=1,rows={{slot=3,old=16708,index=2,delta=0,margin=.5,dps=1012.5}}},
 {status="uncertain",delta=0,margin=.5,direction="uncertain",rows={{status="uncertain"}}})
-- Deathbringer on 60 fights: a gain in the main hand, nothing certain in the off hand.
example("two hands",weapon,sim,
 {n=60,dps=1018.4,notes={},best=1,rows={
  {slot=16,old=12940,index=2,ench=1900,enchantName="Enchant Weapon - Crusader",delta=40.2,margin=14.2,dps=1058.6},
  {slot=17,old=12939,index=3,ench=2564,enchantName="Enchant Weapon - Agility",delta=-1.5,margin=14.1,dps=1016.9}}},
 {status="gain",slot=16,best=1,delta=40.2,margin=14.2,samples=60,
  rows={{slot=16,status="gain",best=true,enchant="Crusader"},{slot=17,status="uncertain",direction="uncertain",delta=-1.5,margin=14.1,enchant="Agility"}}})
-- A warning that belongs to one hand stays on that hand.
example("one hand partial",weapon,sim,
 {n=200,dps=1018.4,notes={"Effet de main droite incomplet"},slotNotes=true,best=1,rows={
  {slot=16,old=12940,index=2,delta=9,margin=3,dps=1027.4,note="Effet de main droite incomplet"},
  {slot=17,old=12939,index=3,delta=6,margin=3,dps=1024.4}}},
 {status="partial",slot=16,partial=true,delta=9,direction="gain",warnings={"Effet de main droite incomplet"},
  rows={{slot=16,status="partial",partial=true,direction="gain",warnings={"Effet de main droite incomplet"}},
   {slot=17,status="gain",partial=false,warnings={}}}})
example("partial effect",hat,sim,
 {n=200,dps=1018.4,notes={"Electromagnetic Gigaflux Reactivator · effet spécial non simulé."},best=1,rows={
  {slot=1,old=16707,index=2,delta=-20.5,margin=4,dps=997.9,note="Electromagnetic Gigaflux Reactivator · effet spécial non simulé."}}},
 {status="partial",partial=true,direction="loss",delta=-20.5,
  rows={{status="partial",partial=true,warnings={"Electromagnetic Gigaflux Reactivator · effet spécial non simulé."}}}})
-- Twelve fights while the series goes on.
example("preview",shoulders,sim,
 {n=12,preview=true,dps=1009,notes={},best=1,rows={{slot=3,old=16708,index=2,delta=4.2,margin=9.8,dps=1013.2}}},
 {status="preview",delta=4.2,margin=9.8,samples=12,direction="uncertain",partial=false,absent={"settled"},rows={{status="preview"}}})
-- Twenty-four clear fights end the series. The label stays an estimate, the series is settled.
example("fast estimate",shoulders,sim,
 {n=24,fast=true,dps=1009,notes={},best=1,rows={{slot=3,old=16708,index=2,delta=-130,margin=11,dps=879}}},
 {status="preview",delta=-130,samples=24,direction="loss",settled=true,rows={{status="preview"}}})
example("stopped",shoulders,sim,
 {n=24,interrupted=true,dps=1009,notes={},best=1,rows={{slot=3,old=16708,index=2,delta=4.2,margin=9.8,dps=1013.2}}},
 {status="stopped",delta=4.2,samples=24,absent={"settled"},rows={{status="stopped"}}})
example("stopped before a result",shoulders,sim,
 {rows={},notes={},interrupted=true,error="Comparaison interrompue.",code="stopped"},
 {status="stopped",cause="stopped",partial=false,absent={"delta","margin","samples","percent"},
  rows={{slot=3,status="stopped",reasons={"Comparaison interrompue."}}}})
example("pending",weapon,sim,nil,
 {status="pending",slot=16,partial=false,reasons={},warnings={},absent={"delta","margin","samples","percent","cause","best"},
  rows={{slot=16,status="pending",reasons={}},{slot=17,status="pending"}}})
example("pending series",shoulders,sim,
 {rows={{slot=3,old=16708,index=2}},notes={}},
 {status="pending",absent={"delta","margin","samples"},rows={{slot=3,status="pending"}}})
-- The ring is already worn in one slot. The other slot keeps its own verdict.
example("one slot refused",ring,sim,
 {n=200,dps=1018.4,notes={},best=2,rows={
  {slot=11,old=18821,error="Objet unique déjà équipé.",code="equip"},
  {slot=12,old=17713,index=2,delta=7.5,margin=2.5,dps=1025.9}}},
 {status="gain",slot=12,best=2,delta=7.5,
  rows={{slot=11,status="unusable",cause="equip",reasons={"Objet unique déjà équipé."},absent={"delta","margin","samples"}},{slot=12,status="gain"}}})
example("unusable",ring,sim,
 {rows={{slot=11,old=18821,error="Objet unique déjà équipé.",code="equip"},{slot=12,old=17713,error="Limite de catégorie atteinte.",code="equip"}},notes={}},
 {status="unusable",cause="equip",absent={"delta","margin","samples","best"},
  rows={{status="unusable",reasons={"Objet unique déjà équipé."}},{status="unusable",reasons={"Limite de catégorie atteinte."}}}})
example("unusable with this build",{id=12584,key="12584/0",slots={16},name="Grand Marshal's Longsword"},sim,
 {rows={{slot=16,old=12940,error="Mutilate exige deux dagues.",code="build"}},notes={}},
 {status="unusable",cause="build",reasons={"Mutilate exige deux dagues."},rows={{status="unusable"}}})
example("worn enchant does not fit",weapon,sim,
 {rows={{slot=16,old=12940,error="Enchantement incompatible",code="enchant"},{slot=17,old=12939,error="Enchantement incompatible",code="enchant"}},notes={}},
 {status="unavailable",cause="enchant",rows={{status="unavailable"},{status="unavailable"}}})
example("missing worn enchant",shoulders,sim,
 {rows={{slot=3,old=16708,error="Enchantement en attente",code="enchant_pending"}},notes={}},
 {status="missing",cause="enchant_pending",absent={"delta"},rows={{status="missing"}}})
example("missing talents",shoulders,sim,
 {rows={},notes={},error="Renseigne tes talents dans la fiche.",code="talents"},
 {status="missing",cause="talents",rows={{slot=3,status="missing"}}})
example("missing suffix",{id=15603,key="15603/0",slots={10},name="Ancient Gauntlets"},sim,
 {rows={},notes={},error="Suffixe du butin illisible.",code="suffix"},
 {status="missing",cause="suffix",rows={{slot=10,status="missing"}}})
example("sheet error",shoulders,sim,
 {rows={},notes={},error="Choisis une arme en main droite.",code="sheet"},
 {status="missing",cause="sheet",reasons={"Choisis une arme en main droite."},rows={{status="missing"}}})
-- Level 27: the method refuses the character before any plan exists.
example("unavailable below 60",weapon,{method="simulation",unit="DPS",unavailable={code="level",text="Niveau 60 requis."}},nil,
 {status="unavailable",cause="level",partial=false,absent={"delta","margin","samples","percent"},
  rows={{slot=16,status="unavailable",cause="level"},{slot=17,status="unavailable",cause="level"}}})
example("unavailable plan",shoulders,sim,
 {rows={},notes={},error="Niveau 60 requis.",code="level"},
 {status="unavailable",cause="level",rows={{slot=3,status="unavailable"}}})
-- A stat score is not a sample of fights: no margin, no sample size.
example("score gain",shoulders,score,
 {n=0,fast=true,score=512.3,notes={},best=1,rows={{slot=3,old=16708,index=2,delta=12.48,margin=0,score=524.78,details={"+12.0 PA   ·   +12.0 EP"}}}},
 {status="gain",method="score",unit="EP",delta=12.48,direction="gain",partial=false,settled=true,absent={"margin","samples"},
  rows={{status="gain",unit="EP",method="score",reasons={"+12.0 PA   ·   +12.0 EP"},absent={"margin","samples"}}}})
example("score loss",shoulders,score,
 {n=0,fast=true,score=512.3,notes={},best=1,rows={{slot=3,old=16708,index=2,delta=-4.1,margin=0,score=508.2}}},
 {status="loss",delta=-4.1,absent={"margin","samples"},rows={{status="loss"}}})
example("score equal",shoulders,score,
 {n=0,fast=true,score=512.3,notes={},best=1,rows={{slot=3,old=8250,index=2,delta=0,margin=0,score=512.3}}},
 {status="equal",delta=0,percent=0,absent={"margin","samples"},rows={{status="equal"}}})
example("score partial",shoulders,score,
 {n=0,fast=true,score=512.3,notes={"Bonus de set non chiffré"},best=1,rows={{slot=3,old=16708,index=2,delta=6,margin=0,score=518.3,note="Bonus de set non chiffré"}}},
 {status="partial",partial=true,direction="gain",delta=6,warnings={"Bonus de set non chiffré"},absent={"margin","samples"},rows={{status="partial"}}})
-- A percentage needs a strictly positive base.
example("score without a base",shoulders,score,
 {n=0,fast=true,score=0,notes={},best=1,rows={{slot=3,index=2,delta=5,margin=0,score=5}}},
 {status="gain",delta=5,absent={"percent","margin","samples"},rows={{status="gain",absent={"percent"}}}})
return examples
