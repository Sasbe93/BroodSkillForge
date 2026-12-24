# UMS / fun-map patterns (StarCraft: Brood War)

Optional design patterns for Brood War Use Map Settings (UMS) and fun maps, grouped by type. Use them as a menu of ideas.
They are **options, not templates or requirements**: a good UMS map may mix types, leave out any pattern here, or work in a way
no classic map does. The user's request and the Design Note decide the design. Popular maps are named only as examples of a
type; no third-party map content (layouts, numbers, names of units, triggers) is reproduced here.

The general map-design check applies to fun maps too (`docs/bw-map-design.md`).

## Evidence level

Everything below comes from public guides, tutorials, a community genre list and map discussions (see Sources), **not from
play sessions**. None of these patterns has been tested in Brood War by this forge. Treat "what makes it work" statements as
hypotheses to check in a playtest.

There is no readable public live-popularity ranking for Brood War UMS maps; the type list follows a community curation of
classic UMS maps grouped by genre (the "Classic UMS Map Pack").

## Technical options and limits

- **Triggers only.** Standard maps use the trigger system (conditions and actions per trigger, players, locations, switches,
  countdowns, death counters); there is no scripting language like JASS.
- **Death counters as variables.** Death counts are stored per player and unit type and can hold values such as wave numbers,
  RPG stats or timers. A unit type that never dies in the map keeps the value under trigger control.
- **Trigger cycle and hyper triggers.** Triggers normally run about every two seconds. Hyper triggers chain `Wait(0)`
  actions to re-run the cycle several times per second, which responsive Bound traps, micro maps and fast detection may need.
  Caveats: one pending Wait per player, so the hyper-trigger player should not need other Waits; gaps can occur; death-counter
  timers are a common replacement for Waits.
- **No custom units.** Units, weapons and stats are fixed. Variety comes from placement, ownership, triggers that give or
  remove units, upgrades via triggers and terrain.
- **Unit count.** Large spawned waves can hit engine unit limits and slow the game; budgeting spawns helps.
- **EUD.** Extended Unit Death tricks enabled genres such as bullet hell or random tower defense, but are compatibility- and
  security-sensitive. Default: standard triggers only; EUD only when the user explicitly asks and accepts the compatibility risk.
- **Lobby slots.** Every human slot needs a start location, otherwise the lobby can close the slot.

## Options that apply across types

- A small, readable core loop (hold, dodge, push, hunt, buy) with a visible goal.
- A clear rhythm: waves, trap cycles, rounds or matches, announced to the players.
- Co-op roles or team coordination where the type allows it, and difficulty scaled to the player count.
- Keeping eliminated players involved (spectating with a role, conversion to the other side, short matches).
- Responsive detection where timing matters (see hyper triggers).

## Patterns per type

| Type (examples) | Core loop | Options seen in classic maps | Pitfalls to watch | Feasibility |
|---|---|---|---|---|
| Defense, cooperative survival (Sunken Defense, Turret Defense, Tarpit Defense, Starship Troopers, Protect the Queen) | Hold a position or wall while waves attack; survive waves or a time | Escalating waves, co-op roles, micro (repair, positioning) | Waves leaking around walls; idle phases; difficulty not scaled to players | Good; spawn timers, wave counters in death counters, defeat check on the protected unit |
| Bound / obstacle / micro courses (Mirror Bound, Level Up Bound, Run Ling Run, Volcano Run) | Steer one or a few units through timed traps to the goal; lives or checkpoints | Tight timing, pattern learning, short retries, level progress via switches | Traps firing inconsistently with the slow cycle; unclear checkpoints; unavoidable hits | Good; location entry + switches + trap cycles |
| Aeon of Strife / hero lanes (Aeon of Strife, Zoid's 3v3 RPG, Temple Siege) | Each player controls a hero; AI creep waves push lanes; heroes level through kills; destroy the enemy base | Hero identity, lane pushing, team fights | No custom heroes, variety from stock units and upgrades; respawn and levelling bookkeeping | Medium; kill counters, upgrades, respawn timers |
| RPG, co-op and open (Crash RPG, Elements RPG, Diablo 2 RPG) | A hero explores, fights, gains levels or stats, completes quests | Exploration, quests | Stat tracking; no save between sessions in standard triggers | Medium; stats via death counters, areas via locations, quest messages |
| Desert Strike / auto-battle lane (Desert Strike) | Players buy units that spawn in waves and fight automatically; push to the enemy base | Composition counters instead of micro; team play; readable front line | Air-only compositions ignoring ground; units needing manual abilities underperform | Good; periodic spawns, attack orders to waypoints |
| Arena / shooter-like (Zone Control, Snipers, Paintball, Team Fortress) | Respawning units fight in an arena; score by kills or zones; buy with points | Short respawn loops, upgrades | Spawn camping; respawn delays too long | Good; death detection, respawn timers, score text |
| Sport (Dodgeball, Air Hockey, Futbol, SCV Football, Wall Ball) | Move a ball unit into a goal zone; score goals | Team play, simple rules | Ball movement hard to simulate fairly | Medium; move orders or repositioning, scoring via locations |
| Asymmetric (Gladiators, Cat and Mouse, Cops and Robbers, Kings and Hirelings) | One or few strong players vs. many weaker ones; hunt or survive | Role asymmetry | Balance depends on player count; idle eliminated players | Good |
| War / territory (Risk, Diplomacy, Helm's Deep) | Control territories or castles, produce armies, conquer | Income per territory, diplomacy | Slow pacing | Medium; ownership checks in locations, periodic income |
| Madness / FFA evolution (Evolves, Golem Wars, MtG Magus) | Units evolve or upgrade over time in FFA battles | Escalating unit strength | Runaway leaders | Medium |
| Mini-game party (Mini-Game Party) | Sequence of short micro challenges with scoring | Variety, short rounds | Long transitions | Good |
| Social deduction (Mafia, Phantom Mode) | Hidden roles, alliances, deduction through observation and chat | Hidden information | Secret messages and random roles are complex in triggers | Hard in standard triggers |
| Co-op missions / scenarios (Marine Special Forces, Offensive Strike, Jail Break, Micro Challenge, Archon Tag) | Small co-op scenarios with objectives and micro challenges | Shared objectives | Idle players after early elimination | Good |

## Sources

Read 24 December 2026. Guides and listings; none of this was verified by play.

- Classic UMS Map Pack (genre list): https://www.reddit.com/r/broodwar/comments/1yaqznc/classic_ums_map_pack_initial_release/
- Liquipedia UMS list (could not be read, fetch refused): https://liquipedia.net/starcraft/Maps/UMS
- Death counters: https://staredit-network.fandom.com/wiki/Death_Counters
- Hyper triggers: https://www.campaigncreations.org/starcraft/resources/staredit_tutorials/hyper_triggers
- Bound making tutorial: https://www.battleforums.com/threads/the-bound-making-tutorial.46516/
- EUD return in Remastered 1.21.0: https://news.blizzard.com/en-us/article/21313396/patch-1-21-0-the-return-of-eud-maps
- Desert Strike series (could not be read, fetch refused): https://tl.net/forum/brood-war/94574-ums-desert-strike-map-series
- Sunken Defense question: https://www.reddit.com/r/broodwar/comments/672p11/sunken_defense_question/
