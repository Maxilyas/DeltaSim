"""Exercise the Lua view with the real mock client and render its display list."""
import sys
import ui
for file in ("loot_mock", "auto_mock", "essential"):
    ui.source(f"tests/{file}.lua")
s, g, v = ui.s, ui.g, ui.g.mockView


def screen(name):
    regions = []
    for c in ui.layout(1):
        if c.k != "hit":
            continue
        for other in regions:
            assert (c.x >= other.x+other.w or other.x >= c.x+c.w or
                    c.y >= other.y+other.h or other.y >= c.y+c.h), (name, c.tip, other.tip)
        regions.append(c)
    ui.draw(1, "essentiel-"+name, strict=True)


screen("personnage")
ui.source("tests/display.lua")
g.press("Mes objets")
assert v.page == 2
screen("equipement")
g.press("Progresser")
assert v.page == 3
screen("progression")

if "--demo" in sys.argv:
    import essential_demo
    essential_demo.build()
ui.source("tests/essential_checks.lua")
