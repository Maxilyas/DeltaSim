-- Class modules register against the player's class token, never the translated name.
-- Only the active module loads its data. A character change reloads the addon.
-- engine names what fights for the class: "rogue" (Engine.lua) or "mana" (ManaEngine.lua). A class without one compares
-- by statistics and by the published weights of its roles (Roles.lua). A class can have both: fights then names the
-- roles that its engine plays, {arms=true}, and nil means all of them. docs/CLASSES.md says what each step needs.
local registry={modules={},names={},keys={}}
DeltaSimClasses=registry
local _,token=UnitClass("player")
function registry.register(key,definition)
 assert(not registry.modules[key],"Duplicate class module "..key)
 definition.key=key
 registry.modules[key]=definition
 registry.names[#registry.names+1]=definition.name or key;registry.keys[#registry.keys+1]=key
 if token==key then registry.active=definition;return definition end
end
registry.register("ROGUE",{name="Voleur",unit="DPS",mode="simulation",engine="rogue"})
