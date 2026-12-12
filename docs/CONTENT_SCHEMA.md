# Content definition schema

Files: `src/main/resources/hna/content/<country>/*.json`, one object or `{"items": [ ... ]}`.

```json
{
  "id": "de_example_helmet",
  "country": "germany",
  "category": "helmet",
  "behavior": "clothing",
  "historical_name": "Stahlhelm M1935",
  "availability": {
    "introduced": "1935-06",
    "retired": null,
    "periods": ["prewar", "wartime"],
    "note": "Adoption date per museum catalog entry"
  },
  "model": {
    "model": "models/armor/de_example_helmet.geo.json",
    "texture": "textures/armor/de_example_helmet.png",
    "animation": "",
    "blockbench": "art/blockbench/clothing/de_example_helmet.bbmodel"
  },
  "gameplay": { "slot": "head", "protection": 2, "durability": 250 },
  "integrations": ["recruits"],
  "references": [
    { "title": "Catalog entry title", "institution": "Museum name", "url": "https://…", "note": "inventory number" }
  ],
  "status": "active"
}
```

| Field | Rule |
|---|---|
| `id` | `[a-z0-9][a-z0-9_]{1,63}`, unique, permanent; item-backed IDs must be in `hna/id_ledger.json` |
| `country` | existing country profile (historical origin, not present-day owner) |
| `category` | `uniform helmet hat civilian_clothing industrial_clothing weapon equipment military_loadout ground_vehicle armored_vehicle aircraft naval_vehicle` |
| `behavior` | `clothing firearm equipment loadout mts_vehicle ia_aircraft naval`, must serve the category |
| `availability.introduced` | `YYYY`, `YYYY-MM` or `YYYY-MM-DD`; year-only means 1 January (never earlier than documented) |
| `availability.retired` | optional; year/month precision means end of that year/month |
| `availability.periods` | at least one; a period may not end before the introduction or start after retirement |
| `model.*` | required for item-backed categories, including the editable `.bbmodel` |
| `references` | at least one with a `title` |
| `gameplay` | abstract values only, never real-world specifications |
| `status` | `active` (default) or `retired` (stays registered, hidden from creative tabs) |

Lang keys required per item: `item.historical_nations_arsenal.<id>` and `.desc`, in en_us and tr_tr.
`gradlew validateContent` enforces all of the above and fails the build on any error.

## Loadouts (`behavior: loadout`, since 0.4.0)
`gameplay` keys: `role` (required), optional `head`, `chest`, `legs`, `feet`, `mainhand`, `offhand` (content IDs), and
`supplies` (`[{"id": "...", "count": 1-256}]`). Any other key is an error. Cross-checks against the catalog: each
item exists, is not retired, is of the same country, and fits its slot (clothing `slot` for worn pieces; a firearm
or equipment item for hands). The loadout's `introduced` date is not earlier than any item's, and each of its
periods is listed by every item. Language keys: `hna.loadout.<id>`, `hna.loadout.<id>.desc`, `hna.loadout.role.<role>`.
