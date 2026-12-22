-- Class modules register against the player's class token, never the translated name.
-- Only the active module loads its data. A character change reloads the addon.
local registry={modules={},names={},keys={}}
DeltaSimClasses=registry
local _,token=UnitClass("player")
function registry.register(key,definition)
 assert(not registry.modules[key],"Duplicate class module "..key)
 definition.key=key
 registry.modules[key]=definition
 registry.names[#registry.names+1]=definition.name;registry.keys[#registry.keys+1]=key
 if token==key then registry.active=definition;return definition end
end
registry.register("ROGUE",{name="Voleur",unit="DPS",mode="simulation"})
