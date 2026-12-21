# Technology and production licenses

Open `/hna technology` or choose Technology in `/hna profile`. Search by translated name, designation or stable ID. Use the arrows or select a nearby row. Refresh to read the latest HNC date, inventory and agreements.

## Production authority

A nation's selected historical profile unlocks matching active items automatically within their recorded availability window. A valid license supplies foreign manufacturing rights within the same window. Years start on January 1 and months on day 1. A recorded retirement date includes that day. A missing HNC calendar or nation denies production. The catalog fallback date cannot unlock a recipe.

The server query is `Technology.production(server, nationId, itemId).allowed()`. The textile line calls it on the logical server thread when Create evaluates the deployer recipe. A license never grants a physical copy, changes HNC citizenship or restricts ordinary possession. The imported marker shows items outside the selected profile. Captured and inherited items have no separate provenance data.

## Negotiation

1. The HNC nation leader selects domestic equipment and chooses Offer license. Cycle recipients with the recipient button. Set the whole-unit price, historical days (0 for permanent, maximum 36,500) and whether the issuer may revoke. An unprofiled nation can buy rights.
2. The recipient's leader opens Licenses, reviews the item, parties, issuer currency, price and terms, then accepts or declines. The issuer may withdraw a pending offer. Both parties must exist and neither may embargo the other or be at war with the other at proposal and acceptance. A currency change invalidates the quote.
3. Acceptance transfers the quoted amount between HNC treasuries. A zero price skips payment. A 30-day term is effective on the acceptance date through day 29. A revocable grant can be withdrawn by its issuer without a refund. A license cannot itself be sublicensed.

The browser sends up to 256 partners and limits new agreements to 128 open entries per party. Profiles may change under the existing HNC profile rules. Configure the existing profile cooldown to suit the server.

## Server files

- `<world>/serverconfig/historical_nations_arsenal-server.toml` under `[availability]` contains `enforce` (default true), `licensesEnabled` (true), `maxLicensePrice` (1,000,000) and the existing display fallback. Older worlds can retain the prior reserved value `enforce=false`. Review it during migration. Disabling new licenses preserves existing contracts.
- `<world>/data/hna_licenses.dat` stores contracts by UUID. The existing profile data remains in `historical_nations_arsenal_profiles.dat`.
- HNC owns `<world>/data/historical_nations.dat`. Paid acceptance writes a pending record before transfer, verifies both HNC account histories against the transaction UUID, amount and currency, then saves the grant. Recovery never retries a debit. A pending entry without matching proof stays suspended for administrator review. Retain both world data files in the same backup. HNC history is bounded and this check depends on the 14.2.1 save format.

## Reproduction

Run `gradlew build` with JDK 17. The check task validates all dates, translations, terms, state transitions and saved contract round trips. For a client preview, run `gradlew runClient -PhnaRenderTest -PhnaTechPreview` with the existing disposable render world. Add `-PhnaCorePreview -PhnaRecruits` to use HNC, OPaC dev and the separate `build/core-preview` game directory with its own copy of the test save.

The integration fixture is excluded from normal builds. Build it with `gradlew build "-Pmod_version=0.5.0-smoke"`. Only use this artifact on a disposable loopback Forge server with HNC, OPaC and Recruits. Use a fresh flat world named `smoke05`, HNC startingBalance 150 and JVM option `-Dhna.licenseSmoke=true`. It creates two synthetic settlements and leaders, deposits 100 TRY, tests a 35 TRY contract and expects LICENSE PAYMENT PASS. Restart once for LICENSE RESTART PASS and revocation. The synthetic settlements do not supply real OPaC claims. Do not distribute this fixture.
