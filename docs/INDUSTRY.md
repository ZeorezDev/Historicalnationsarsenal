# Industrial production • 0.6.0-dev

## Build a textile line

1. Install matching Arsenal versions, HNC 14.2.1, OPaC 0.33.0, Recruits 1.15.2 and Create 6.0.8 on Forge 1.20.1. Use a town in an HNC nation with the German profile or a valid license for the desired item.
2. Register an industrial plot or quarter with HNC. Choose a Textile or General factory. Private, municipal and state ownership use the same HNC permission checks.
3. Have an authorized operator place a Create deployer pointing down, two blocks above a depot or belt. Both endpoints must belong to the same factory. Connect kinetic power. Ensure the deployer appears in the HNC machinery list. A saved placement owner and the HNC machine index are required.
4. For a starting example in 1936, put one brown wool on the depot and supply one Create iron sheet to the deployer. The completed farm smock appears on the depot. Feed the line manually or with Create transport. NPC workers are optional.
5. Open the small + button beside Refresh on HNC's factory screen or run `/hna production` inside the linked factory. The user needs HNC production report permission or administrator level 3. Search for a material or product. Hover to check the live inputs and refresh after changing the line.

## Materials and sectors

The textile sector has 67 garments and three bags. For the bags, use leather on the depot and a brass, copper or iron sheet in the deployer. The machinery sector has five additional recipes. General factories can make all 75 products.

| Machinery output | Depot | Deployer |
|---|---|---|
| Binoculars | Glass | Precision mechanism |
| Field telephone | Redstone block | Precision mechanism |
| Canteen | Glass bottle | Copper sheet |
| Mining pick | Iron block | Shaft |
| Field spade | Stick | Iron sheet |

The 14 basin mixing recipes each use four strings, one dye of the chosen color and 250 mB of water. They produce one vanilla wool. Existing wool works as well. Each clothing recipe consumes one wool and one Create sheet. Use Create's existing press and sturdy sheet production chains for the fittings. Colors select patterns for gameplay.

The report covers powered, authorized deployers in loaded chunks of the current dimension. It samples depot contents and held items. Passing belt cargo, containers and unloaded lines are excluded. The header total is HNC's cumulative factory output across all lines. Production rights alone do not imply a machine is powered.

## Authority and accounting

Arsenal submits server-only recipes to Create's DeployerRecipeSearchEvent. Existing Create applications and sequenced assembly take precedence. Tagged inputs are excluded. Each matching search rechecks HNC title, industrial zoning, machine assignment, operating permissions, ownership, target access and the town nation's live technology rights. The final server check runs during Create's held-item processing. Create performs consumption and placement. HNC's existing deployer and basin completion hooks record actual outputs. No counter is advanced by previewing recipes.

The server setting `[industry] enabled` in `<world>/serverconfig/historical_nations_arsenal-server.toml` controls historical final assembly. HNC factory, Create integration, machine and production tracking must be enabled. General-purpose wool mixing remains an ordinary Create material recipe. Existing worlds may retain `[availability] enforce = false` from older releases. Check that setting before relying on year restrictions.

## Development testing

The normal build excludes `src/industryTest`. To build a disposable fixture use `gradlew build "-Pmod_version=0.6.0-smoke"`. The dedicated fixture needs a test world named `industry06` and `-Dhna.test06=true`. It creates a synthetic town with an actual OPaC claim, an industrial parcel and a municipal HNC factory. It injects test shaft speed, manually advances the native deployer and depot ticks and tests the basin recipe API. It is not a full kinetic network benchmark. Never install the smoke artifact in a live world.

The optional loopback test uses a disposable copy of this fixture on 127.0.0.1 port 25786 with the smoke server JVM flag `-Dhna.loopback=true`. The fixture grants the test account MillAuditor a report role and leaves MillVisitor outside the staff list. For the mapped test clients use the smoke version with runClient and flags `-PhnaCorePreview -PhnaRecruits -PhnaFactoryPreview -PhnaLoopback=MillAuditor` or `-PhnaLoopback=MillVisitor`. Each client uses its own run directory under build.
