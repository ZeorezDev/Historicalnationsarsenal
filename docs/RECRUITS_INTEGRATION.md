# Recruits integration and military loadouts (0.4.0)

Versions: Villager Recruits **1.15.2** (the version Historical Nations Core 14.2.1 targets) and HNC 14.2.1.
Recruits is compile-only and never bundled. Without Recruits every part of this page is inactive and the mod runs
unchanged.

## What Recruits provides, and what HNA adds
Inspected in the Recruits 1.15.2 jar (decompiled for reading only):

| Recruits system | Used as is |
|---|---|
| Soldier entities (`AbstractRecruitEntity` and subclasses) | yes. HNA never spawns, converts or replaces them |
| Targeting (`canAttack`, aggro states, target goals) | yes. HNC's diplomacy is applied inside it by HNC |
| Ownership, groups, formations, follow, hold, move-to, mount commands | yes, untouched |
| Inventory (slots 0–5 mirror armour and hands, 6+ backpack) | yes. Loadouts write through the same mirror Recruits uses |
| Ranged weapons | **no extension point**. Its musket support is hard-coded to one mod's item IDs |

So HNA attaches three goals of its own to each soldier (`compat/recruits/`). These are added next to Recruits' own
goals when a soldier enters the world, so nothing of Recruits is removed:

| Goal | Priority | Flags | Runs when |
|---|---|---|---|
| `RecruitFirearmGoal` | 0 | none | an HNA firearm is in hand or in the backpack, the native ranged toggle is on, not passive, not eating, not mounting |
| `RecruitFirearmStandGoal` | 1 | MOVE | the target is shootable from here and no movement command is active; releases inside 5 blocks |
| `RecruitFieldCareGoal` | 5 | none | every 2 s: medical pouch, canteen, cleaning kit, comrade first aid |

Shots go through `FirearmLogic.tryFire` with an aim point, the same server-side path players use. Damage is the
`historical_nations_arsenal:firearm` type with the soldier as attacker, so HNC parcels, OPaC claims and PvP settings
apply. Before each shot the soldier re-checks `canAttack(target)`, and its hitscan skips anyone it may not attack.
Grenades are carried by soldiers but not thrown.

Known interaction: Recruits bowmen and crossbowmen switch to their bow or crossbow when one is in the backpack. Give
HNA firearms to plain recruits, shieldmen, horsemen or captains, or keep bows out of the backpack.

## Loadouts
A loadout is a content definition (`category: military_loadout`, `behavior: loadout`) whose `gameplay` names one
catalog item per slot (`head chest legs feet mainhand offhand`), a `role`, and backpack `supplies`
(`[{id, count}]`). The validator rejects:
- unknown items, items of another country, and retired items;
- a piece in the wrong slot;
- a loadout dated before any of its items;
- a period that one of its items does not have.

The 15 German loadouts cover 1936–1945 only, because Germany had no armed forces between 1945 and 1950.
`tools/gen_loadouts.py` generates them and their EN/TR text. Each references the museum records of its main garment
and weapon.

### Who may apply a loadout
1. The target must be a living Recruits soldier.
2. With HNC, the soldier's nation is HNC's own answer (`HncRecruitsNationBridge.affiliation`: service record, home
   town or owner's citizenship). The applier must be a citizen of that nation and either own the soldier or be
   allowed by HNC's `MilitaryAuthority` to command that nation's military. The loadout must belong to the nation's
   selected equipment profile.
3. Without HNC, only the owner.
4. Operators at permission level 3 or above may always apply.
5. With `loadoutEnforceDates`, loadouts not yet introduced by HNC's calendar are refused.

### Payment
Every piece is taken from the applier's own inventory. Pieces already worn are skipped, and supplies are only topped
up. Replaced equipment goes into the soldier's backpack and is dropped at its feet if the backpack is full. Creative
players are exempt when `loadoutCreativeFree` is on. Selecting an equipment profile never grants anything.

### Never touched
Entity UUIDs, HNC citizen records, ownership, groups, and Recruits factions (HNC keeps them disabled). Applying a
loadout grants no rank or command.

## Testing
`python tools/render_test_setup.py --recruittest`, then `gradlew runClient -PhnaRenderTest -PhnaRecruits`. This
summons soldiers owned by the test player, applies loadouts through the real command (paid, refused, creative,
group, unowned), sends husks downrange and prints each soldier's weapon state, health and backpack to chat (and so
to the log).
