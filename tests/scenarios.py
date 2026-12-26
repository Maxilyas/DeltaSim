"""What the addon never does, its pictures, then the best outfit, the fight and the real fights, once per class.
Add --zip <archive> to test a release, or outfit, encounter, review to run one of them."""
import re,sys
import display,ui

# The sheet never equips, buys, rolls, sends or reads the combat log.
FORBIDDEN=("EquipItemByName","EquipCursorItem","PickupContainerItem","UseContainerItem","PickupInventoryItem","UseInventoryItem",
    "AutoEquipCursorItem","RollOnLoot","ConfirmLootRoll","BuyMerchantItem","PlaceAuctionBid","PlaceBid","SellCursorItem",
    "DeleteCursorItem","GetQuestReward","CompleteQuest","AcceptQuest","DeclineQuest","ConfirmAcceptQuest","CloseQuest","SendAddonMessage","SendChatMessage","COMBAT_LOG_EVENT","CombatLogGetCurrentEventInfo")

# The outfits of the game are read (Wardrobe.lua), never put on, saved, changed or deleted.
OUTFITS={"GetEquipmentSetIDs","GetEquipmentSetInfo","GetItemIDs","GetItemLocations","GetIgnoredSlots"}

def static_scan():
    files=["DeltaSim/"+f for f in ui.read("DeltaSim/DeltaSim.toc").splitlines() if f.endswith(".lua")]
    assert len(files)>30
    for f in files:
        source=ui.read(f)
        for name in FORBIDDEN:
            assert not re.search(r"\b"+re.escape(name),source),(f,name)
        code=re.sub(r"--[^\n]*","",source)
        assert "EquipmentManager_" not in code,(f,"EquipmentManager_")
        # By its whole name each time: no other name for it, no function chosen while the game runs.
        for rest in re.findall(r"\bC_EquipmentSet\b(.{0,40})",code):
            reads=re.match(r"\.(\w+)",rest)
            assert reads and reads.group(1) in OUTFITS or rest.startswith("~=nil"),(f,"C_EquipmentSet"+rest)
    review=ui.read("DeltaSim/Review.lua")
    # Only the documented, read-only meter calls.
    used=set(re.findall(r"api\.(\w+)",review))
    assert used<={"IsDamageMeterAvailable","GetAvailableCombatSessions","GetCombatSessionFromID","GetCombatSessionSourceFromID"},used
    print("No equip, purchase, roll, chat, addon message or combat log call in",len(files),"files")

def textures():
    """Every picture that the code or the manifest names is in the archive, and every picture of the archive is used."""
    import io
    from PIL import Image
    manifest=ui.read("DeltaSim/DeltaSim.toc")
    code=manifest+"".join(ui.read("DeltaSim/"+f) for f in manifest.splitlines() if f.endswith(".lua") and f not in ("Catalog.lua","Sources.lua","Gear.lua"))
    named=set(re.findall(r'Art\\+(\w+)\.tga',code))|set(re.findall(r'asset="(\w+)"',code))|set(re.findall(r'ui\.art\((?:[^,"]*\band )?"(\w+)"(?: or "(\w+)")?',code) and [n for q in re.findall(r'ui\.art\((?:[^,"]*\band )?"(\w+)"(?: or "(\w+)")?',code) for n in q if n])
    files={n.split("/")[-1][:-4] for n in (ui.archive.namelist() if ui.archive else [p.as_posix() for p in ui.Path("DeltaSim/Art").iterdir()]) if n.endswith(".tga")}
    assert named==files,("missing",named-files,"unused",files-named)
    for n in files:
        f="DeltaSim/Art/%s.tga"%n
        size=Image.open(io.BytesIO(ui.archive.read(f)) if ui.archive else f).size
        assert all(v and not v&(v-1) for v in size),(n,size)
    print(len(files),"pictures named by the code, all in the addon")

def run(token,test):
    vm=display.session(token)
    ui.bind(vm)
    path=f"tests/{test}.lua"
    vm.execute(ui.read(path),name=path)

if __name__=="__main__":
    static_scan();textures()
    import parallel
    tests=[a for a in sys.argv[1:] if a in ("outfit","encounter","review")] or ("outfit","encounter","review")
    parallel.run("scenarios",[("run",(token,test)) for token in ("ROGUE","HUNTER","PALADIN","WARRIOR") for test in tests])
    print("Outfit, encounter and review scenarios OK for four classes")
