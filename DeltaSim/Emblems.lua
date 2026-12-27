-- One picture for each raid, dungeon and kind of place, and for the targets of the workshop: nobody has to read a name to
-- recognise a place. They are icons of the game, all of them present in its own data (tests/data_check.py): the head of a
-- dragon, a piece of the place, the creature it is known for.
local S=DeltaSim
local E={}
S.emblem=E
local places={
 [2159]="inv_misc_head_dragon_01",[2677]="inv_misc_head_dragon_black",[1977]="ability_mount_jungletiger",[3428]="inv_misc_ahnqirajtrinket_04",
 [3429]="inv_misc_ahnqirajtrinket_01",[3456]="inv_trinket_naxxramas04",[16597]="inv_staff_2h_raidhyjalc60_d_01",[16871]="inv_sword_1h_raidbarrowc60_d_01",
 [209]="ability_mount_whitedirewolf",[491]="inv_misc_head_quillboar_01",[717]="ability_rogue_blackjack",[718]="spell_nature_sleep",[719]="inv_misc_shell_01",
 [721]="inv_misc_gear_01",[722]="inv_misc_bone_humanskull_01",[796]="spell_holy_innerfire",[1176]="racial_troll_berserk",[1337]="inv_misc_stonetablet_04",
 [1477]="inv_misc_idol_03",[1581]="inv_misc_bandana_03",[1583]="inv_misc_bone_orcskull_01",[1584]="inv_misc_bone_dwarfskull_01",[2017]="spell_fire_incinerate",
 [2057]="inv_misc_book_09",[2100]="inv_misc_gem_amethyst_01",[2437]="spell_fire_volcano",[2557]="ability_warrior_savageblow",[16544]="spell_holy_magicalsentry",
 [16550]="inv_elemental_primal_water",[16554]="ability_hunter_pet_bear",[16611]="inv_crown_01",[16620]="inv_misc_key_15",[16667]="inv_misc_stonetablet_11",
 [16732]="inv_misc_shovel_01",[16842]="inv_banner_01",[16919]="inv_hammer_05",
 quests="inv_misc_note_05",party="inv_banner_01",shop="inv_misc_coin_08",auction="inv_misc_coin_10",craft="inv_hammer_20",world="inv_misc_monsterclaw_04",honor="inv_jewelry_trinketpvp_01"}
-- The targets of WoWSims, by creature. Zero is the raid boss without a name.
local targets={[0]="spell_shadow_deathscream",[10184]=places[2159],[259913]="spell_shadow_metamorphosis",[265793]="spell_shadow_summonimp",
 [266100]="spell_shadow_demonictactics",[266079]="spell_shadow_summonfelhunter"}
-- What a number is for, before the numbers of a tooltip: to kill, to hold, to heal, for the mana.
E.sides={kill="inv_sword_04",hold="inv_shield_04",heal="spell_holy_flashheal",mana="inv_potion_76"}
E.places,E.targets=places,targets
-- key: a zone, or a kind of place of the map.
function E.of(key) return places[key] end
function E.target(id) return targets[id or 0] end
