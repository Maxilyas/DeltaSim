"""Tenue, Combat and Bilan (0.16 to 0.18) in a mock client, once per class. Add --zip <archive> to test a release."""
import re,sys
import modules,ui

# The sheet never equips, buys, rolls, sends or reads the combat log.
FORBIDDEN=("EquipItemByName","EquipCursorItem","PickupContainerItem","UseContainerItem","PickupInventoryItem","UseInventoryItem",
    "AutoEquipCursorItem","C_EquipmentSet","RollOnLoot","ConfirmLootRoll","BuyMerchantItem","PlaceAuctionBid","PlaceBid","SellCursorItem",
    "DeleteCursorItem","GetQuestReward","CompleteQuest","AcceptQuest","DeclineQuest","ConfirmAcceptQuest","CloseQuest","SendAddonMessage","SendChatMessage","COMBAT_LOG_EVENT","CombatLogGetCurrentEventInfo")

def static_scan():
    files=["DeltaSim/"+f for f in ui.read("DeltaSim/DeltaSim.toc").splitlines() if f.endswith(".lua")]
    assert len(files)>30
    for f in files:
        source=ui.read(f)
        for name in FORBIDDEN:
            assert not re.search(r"\b"+re.escape(name),source),(f,name)
    review=ui.read("DeltaSim/Review.lua")
    # Only the documented, read-only meter calls.
    used=set(re.findall(r"api\.(\w+)",review))
    assert used<={"IsDamageMeterAvailable","GetAvailableCombatSessions","GetCombatSessionFromID","GetCombatSessionSourceFromID"},used
    print("No equip, purchase, roll, chat, addon message or combat log call in",len(files),"files")

def run(token,test,after=None):
    vm=modules.load(token)
    g=vm.globals()
    ui.l,ui.g,ui.s=vm,g,g.DeltaSim
    path=f"tests/{test}.lua"
    vm.execute(ui.read(path),name=path)
    if after:after(vm)

def outfit_view(vm):
    vm.execute("mockBags[0]={mockItem(13098),mockItem(18821)};mockEvent('BAG_UPDATE_DELAYED');mockDrain();DeltaSim.planner.open(6);mockDrain(400000)")
    assert vm.eval("DeltaSim.outfit.complete and DeltaSim.planner.mode==6")
    ui.layout(8)
    vm.execute("DeltaSim.outfit.deep=true");ui.layout(8)
    vm.execute("DeltaSim.outfit.deep=false")

def encounter_view(vm):
    vm.execute("DeltaSim.tab=5;DeltaSim.arena=true;local t=DeltaSimDB.target;t.count=8;t.addStart=10;t.addEnd=60;t.pauseAt=70;t.pauseLen=20;DeltaSim.encounter.normalize(DeltaSimDB);DeltaSim.changed()")
    ui.layout(5)
    vm.execute("DeltaSim.encounter.select(3)");ui.layout(5)
    vm.execute("DeltaSim.arena=nil");ui.layout(5)

def review_view(vm):
    ui.layout(9)
    vm.execute("local R=DeltaSim.review;R.dps='1234,5';R.seconds='95';R.manual();R.error='Dernier combat illisible : données protégées ou absentes. Tu peux saisir ton DPS.'")
    ui.layout(9)
    vm.execute("DeltaSim.review.form=true");ui.layout(9)

if __name__=="__main__":
    static_scan()
    for token in ("ROGUE","HUNTER","PALADIN"):
        run(token,"outfit",outfit_view)
        run(token,"encounter",encounter_view)
        run(token,"review",review_view)
    print("Outfit, encounter and review scenarios OK for three classes")
