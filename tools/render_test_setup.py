"""Writes the render-test datapack setup function.

Usage:
  python tools/render_test_setup.py <head|-> <chest|-> <legs|-> <feet|->
      one set on an armor stand, three zombies and two Recruits soldiers (closeup layout)
  python tools/render_test_setup.py --lineup "<head> <chest> <legs> <feet>" "<...>" ...
      one armor stand per set in a row facing the camera (up to 9 sets), with a Recruits soldier
      wearing the first set at the end of the row
  python tools/render_test_setup.py --weapons <held-by-player> <item> <item> ...
      armor stands holding each item, the same items in item frames on a wall behind them, a zombie and a
      Recruits soldier holding the first one, and the player holding <held-by-player> (first-person view)
"""
import sys

NS = "historical_nations_arsenal"
PATH = "run/saves/hna_render_test/datapacks/hna_render_test/data/hna_test/functions/setup.mcfunction"
HEADER = ["gamerule doDaylightCycle false", "gamerule doMobSpawning false", "time set 6000", "weather clear",
          "difficulty easy", "kill @e[type=!player]"]
MOB = "{NoAI:1b,PersistenceRequired:1b,Silent:1b,Rotation:[%sf,0f],ArmorItems:%s,ArmorDropChances:[0f,0f,0f,0f]}"


def item(i):
    return "{}" if i == "-" else '{id:"%s:%s",Count:1b}' % (NS, i)


def armor(slots):  # ArmorItems order: feet, legs, chest, head
    return "[" + ",".join(item(x) for x in reversed(slots)) + "]"


def closeup(slots):
    a = armor(slots)
    return [
        'summon armor_stand 0 -60 4 {NoGravity:1b,ShowArms:1b,NoBasePlate:1b,Rotation:[180f,0f],ArmorItems:%s}' % a,
        "summon zombie 2.2 -60 4 " + MOB % (90, a),
        "summon zombie -2.2 -60 4 " + MOB % (0, a),
        "summon zombie 0 -60 6.5 " + MOB % (225, a),
        "summon recruits:recruit 4.6 -60 5 " + MOB % (160, a),
        "summon recruits:bowman -4.6 -60 5 " + MOB % (200, a),
        "tp @s 0 -59.4 -0.6 0 10",
    ]


def weapons(held, ids):
    n = len(ids)
    out = ["fill %d -61 9 %d -56 9 minecraft:smooth_stone" % (-n - 1, n + 1), "fill %d -61 -2 %d -61 9 minecraft:grass_block" % (-n - 1, n + 1)]
    for k, i in enumerate(ids):
        x = (k - (n - 1) / 2) * 2.0
        hand = '[{id:"%s:%s",Count:1b},{}]' % (NS, i)
        out.append('summon armor_stand %.1f -60 5 {NoGravity:1b,ShowArms:1b,NoBasePlate:1b,Rotation:[180f,0f],'
                   'Pose:{RightArm:[-80f,0f,0f]},HandItems:%s}' % (x, hand))
        out.append('summon item_frame %.1f -58 8 {Facing:2b,Fixed:1b,Invisible:0b,Item:{id:"%s:%s",Count:1b}}' % (x, NS, i))
    first = '[{id:"%s:%s",Count:1b},{}]' % (NS, ids[0])
    out.append("summon husk 3 -60 2.5 {NoAI:1b,PersistenceRequired:1b,Silent:1b,Rotation:[120f,0f],HandItems:%s}" % first)
    out.append("summon recruits:recruit -3 -60 2.5 {NoAI:1b,PersistenceRequired:1b,Silent:1b,Rotation:[240f,0f],HandItems:%s}" % first)
    out.append('item replace entity @s weapon.mainhand with %s:%s' % (NS, held))
    out.append("tp @s 0 -59.4 -1.5 0 8")
    # Camera tour, one view per screenshot interval: stand close-ups, frame close-ups, then first person.
    xs = [(k - (n - 1) / 2) * 2.0 for k in range(n)]
    views = []
    for k in range(0, n, 3):
        cx = sum(xs[k:k + 3]) / len(xs[k:k + 3])
        views.append(["tp @p %.1f -59.0 2.6 0 12" % cx])
    for k in range(0, n, 3):
        cx = sum(xs[k:k + 3]) / len(xs[k:k + 3])
        views.append(["tp @p %.1f -58.3 6.6 0 0" % cx])
    for i in ids:
        views.append(["tp @p 0 -59.4 -1.5 0 8", "item replace entity @p weapon.mainhand with %s:%s" % (NS, i)])
    TOUR.extend(views)
    out.append("schedule function hna_test:tour_1 200t")
    return out


def firetest():
    """Shooters tagged hna_devfire (needs -Dhna.devfire) aim down a range at target mobs; the camera watches from the side."""
    out = ["fill -12 -61 -4 12 -61 16 minecraft:grass_block", "fill -12 -60 -4 12 -50 16 minecraft:air"]
    guns = ["de_kar98k", "de_mp40", "de_mg42", "de_walther_p38", "de_stg44", "de_panzerfaust"]
    for k, g in enumerate(guns):
        x = -7.5 + k * 3
        kind = "recruits:recruit" if k % 2 else "husk"
        out.append('summon %s %.1f -60 0 {NoAI:1b,PersistenceRequired:1b,Silent:1b,Invulnerable:1b,Rotation:[0f,0f],Tags:["hna_devfire"],'
                   'HandItems:[{id:"%s:%s",Count:1b},{}],HandDropChances:[0f,0f]}' % (kind, x, NS, g))
        out.append('summon husk %.1f -60 9 {NoAI:1b,PersistenceRequired:1b,Silent:1b,Rotation:[180f,0f],Health:200f,'
                   'Attributes:[{Name:"generic.max_health",Base:200d}],CustomName:\'"target_%d"\'}' % (x, k))
    out.append("tp @s 13 -57 4.5 90 25")
    TOUR.extend([["tp @p 13 -57 4.5 90 25"], ["tp @p -0.5 -58.6 -3 0 10"], ["tp @p 13 -57 4.5 90 25"]])
    out.append("schedule function hna_test:tour_1 200t")
    return out


TOUR = []


def recruittest():
    """Real Recruits soldiers owned by the player get loadouts through /hna loadout, then fight husks downrange."""
    out = ["fill -14 -61 -6 14 -61 34 minecraft:grass_block", "fill -14 -60 -6 14 -50 34 minecraft:air",
           "gamemode survival @s", "clear @s"]
    tags = ["hna_r1", "hna_r2", "hna_r3", "hna_r4", "hna_r5", "hna_r6"]
    for k, t in enumerate(tags):
        x = -5 + k * 2
        out.append('summon recruits:recruit %d -60 3 {PersistenceRequired:1b,Rotation:[0f,0f],Tags:["%s"],Hunger:90f}' % (x, t))
        if t != "hna_r6":   # r6 stays unowned: applying to it must be refused for a non-admin
            out.append("data modify entity @e[tag=%s,limit=1] OwnerUUID set from entity @s UUID" % t)
            out.append("data modify entity @e[tag=%s,limit=1] isOwned set value 1b" % t)
        out.append("data modify entity @e[tag=%s,limit=1] ShouldFollow set value 0b" % t)
    for t in ("hna_r3", "hna_r4"):
        out.append("data modify entity @e[tag=%s,limit=1] Group set value [I;7,7,7,7]" % t)

    def face(t):
        x = -5 + tags.index(t) * 2
        return "tp @s %d -60 0 0 0" % x
    # 1. survival, paid from the player's own inventory
    for i, n in [("de_m35_steel_helmet", 1), ("de_m36_field_tunic", 1), ("de_m36_field_trousers", 1), ("de_marching_boots", 1),
                 ("de_kar98k", 1), ("de_rifle_ammo", 40), ("de_cartridge_pouches", 1), ("de_bread_bag", 1), ("de_canteen", 1), ("de_field_spade", 1)]:
        out.append("give @s %s:%s %d" % (NS, i, n))
    out += [face("hna_r1"), "hna loadout apply de_rifleman_1936",
            'tellraw @s ["CHECK inventory slots used after paid loadout: ",{"nbt":"Inventory","entity":"@s"}]']
    # 2. survival with nothing left: must list missing items
    out += [face("hna_r2"), "hna loadout apply de_assault_rifleman_1944"]
    # 3. creative: free when configured; one single, one group (r3 + r4 share group 7), a medic
    out += ["gamemode creative @s", face("hna_r2"), "hna loadout apply de_assault_rifleman_1944",
            face("hna_r3"), "hna loadout apply de_machine_gunner_1942 group",
            face("hna_r5"), "hna loadout apply de_medic_1936",
            face("hna_r6"), "hna loadout apply de_rifleman_1943",
            face("hna_r1"), "hna loadout apply de_rifleman_1936"]
    out.append("tp @s 0 -57.5 -4 0 12")
    husks = ['summon husk %d -60 26 {PersistenceRequired:1b,Rotation:[180f,0f],Tags:["hna_target"]}' % x for x in (-6, 0, 6)]
    report = ['tellraw @p ["CHECK %s hand=",{"nbt":"HandItems[0]","entity":"@e[tag=%s,limit=1]"}," health=",{"nbt":"Health","entity":"@e[tag=%s,limit=1]"}]' % (t, t, t)
              for t in tags]
    inv = ['tellraw @p ["CHECK %s inventory=",{"nbt":"Items","entity":"@e[tag=%s,limit=1]"}]' % (t, t) for t in ("hna_r1", "hna_r3")]
    TOUR.extend([
        ["tp @p 0 -57.5 -4 0 12"] + husks,
        ["tp @p 11 -57 12 90 15"],
        report + inv + husks,
        ["tp @p 0 -57.5 -4 0 12"],
        report + ["damage @e[tag=hna_r4,limit=1] 9", 'tellraw @p ["CHECK r4 health after hit: ",{"nbt":"Health","entity":"@e[tag=hna_r4,limit=1]"}]'],
        ['tellraw @p ["CHECK r4 health after medic: ",{"nbt":"Health","entity":"@e[tag=hna_r4,limit=1]"}]'] + inv,
    ])
    out.append("schedule function hna_test:tour_1 120t")
    return out


def lineup(sets):
    out = []
    n = len(sets)
    for i, s in enumerate(sets):
        x = (i - (n - 1) / 2) * 1.6
        out.append('summon armor_stand %.2f -60 4 {NoGravity:1b,ShowArms:1b,NoBasePlate:1b,Rotation:[180f,0f],'
                   'ArmorItems:%s}' % (x, armor(s)))
    out.append("summon recruits:recruit %.2f -60 4 " % ((n + 1) / 2 * 1.6) + MOB % (180, armor(sets[0])))
    dist = 2.2 + 0.75 * n
    out.append("tp @s 0 -59.6 %.2f 0 6" % (4 - dist))
    return out


if __name__ == "__main__":
    if sys.argv[1] == "--firetest":
        body = firetest()
    elif sys.argv[1] == "--recruittest":
        body = recruittest()
    elif sys.argv[1] == "--weapons":
        body = weapons(sys.argv[2], sys.argv[3:])
    elif sys.argv[1] == "--lineup":
        body = lineup([a.split() for a in sys.argv[2:]])
    else:
        body = closeup(sys.argv[1:5])
    tail = [] if sys.argv[1] == "--recruittest" else ["gamemode creative @s"]
    lines = HEADER + body + tail + ["effect give @s night_vision infinite 0 true",
                             "scoreboard players operation @s hna = #run hna"]
    open(PATH, "w").write("\n".join(lines) + "\n")
    import glob, os
    for old in glob.glob(os.path.join(os.path.dirname(PATH), "tour_*.mcfunction")): os.remove(old)
    for k, v in enumerate(TOUR, 1):
        nxt = ["schedule function hna_test:tour_%d 160t" % (k + 1)] if k < len(TOUR) else []
        open(os.path.join(os.path.dirname(PATH), "tour_%d.mcfunction" % k), "w").write("\n".join(v + nxt) + "\n")
    print("\n".join(lines))
