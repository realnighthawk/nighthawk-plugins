---
name: fpl-gameweek-planner
description: Plans a Fantasy Premier League (FPL) gameweek end to end - wildcard drafts, free-hit/bench-boost/triple-captain timing, transfers, starting XI, captain, and how to climb a mini-league. Combines community research (articles, Reddit, podcasts) as hypotheses, full-player statistics as the confidence check, and rivals' real squads as the league overlay, then writes a final draft. Use this whenever the user mentions FPL, fantasy premier league, a gameweek (GW8 etc.), wildcard, captain pick, "who should I transfer", their FPL team id or mini-league id, rank climbing, or wants to continue/redo an earlier FPL plan - even if they don't say "skill".
tools: fantasy-pl, fpl-intelligence, reddit, exa, life/tracker_catalog_get, life/views_state, life/views_list, life/views_create, life/views_update, life/intentions_list, life/intentions_get, life/intentions_create, life/tasks_list, life/tasks_get, life/tasks_create, life/calendar_events_list, life/calendar_events_get, life/calendar_events_create, life/measurements_record
---

# FPL gameweek planner

Plan one Fantasy Premier League gameweek: what the team should look like, and how to climb the mini-league. Work in your working
directory; each step leaves a file the next reads. Plans are kept in the skill's own data directory (the harness provides it) so a later
gameweek can resume them. If you are running as a task you end by calling finish_task with your reply as the report.

Principles to keep throughout:

- One score for everyone. Switching metrics mid-way (points per million, a tool's captain score, a model-only ranking) produced contradictory advice before; if you must use another number, say why and don't let it overrule the main score.
- Explain verdicts with the number, in plain language; say when something is a judgement call or inside the model's noise.
- Selection bias: the model-picked squad will always look better than rivals on the same model. Present edges as direction, not forecast.
- Never claim a chip, price, injury or rule fact you have not checked this session.
- Do not fetch FPL data by hand: the numbers come from this skill's functions and the `fantasy-pl` tools.

## 1. Scope: collect the inputs, on your own

Collect the inputs, on your own. Do not run the planner yet (step 2 does), and look things up with the `fantasy-pl` tools if you need one.

The only thing you must ask for is the team id (the number in the URL `fantasy.premierleague.com/entry/<ID>/event/N`), if
the request does not give it. Everything else: get it, work it out, or choose a default and say so. Ask only if a wrong
guess would cost the person something.

### a. Learn what the tools know

Call `fpl_flow.profile(<ID>)` from `run_code` (`import fpl_flow`). It prints, from the FPL tools and the public FPL API: the bank,
free transfers, the chips already played and the ones available for the coming gameweek, injured players, price moves, the
**selling price of every player and the true budget** (bank plus what the squad would fetch if sold: always lower than the
squad's value at current prices), and the private leagues the team is in. Use those numbers. Never ask the person for the
bank, free transfers, chips, prices or budget. If it raises, say what failed and ask for just what is missing.

Also check for saved state: `import fpl_plan; print(fpl_plan.state(<ID>))`. If it shows a previous plan, say what
it decided, reuse its league, and continue from it.

### b. Fill the rest without asking

| Input | How to get it |
|---|---|
| League | The request names one: use it. The profile lists exactly one private classic league: use it. None: leave it empty. Several: ask once, with exactly the leagues as options and no "both" (one league per plan; the choice changes who the rivals are), and keep the answer. |
| Goal | Use what the person said. If nothing: "climb" when they trail the leaders in their league, "defend a lead" when they lead it, else "just maximise points". Say which. |
| Must-keep / must-avoid | None, unless the person named some. |

Never ask more than one question here, and only when a wrong guess would change the advice.

### c. Finish

Write `inputs.json` once you have the team id, the profile, and the answer to the league question if you asked one,
from what you established, in this shape:

- `team`: the numeric team id; `league`: the numeric league id, or "" when there is none;
- `goal`: "climb", "defend a lead" or "just maximise points";
- `budget` and `sell`: exactly the profile's "For inputs.json" values (the budget in millions, e.g. 100.1);
- `chips`: the chips available for the coming gameweek, as the profile lists them;
- `force` and `exclude`: player names the person asked to keep or avoid, "" if none;
- `assumptions`: everything you chose instead of being told (each short), so the report can state it.

Write `inputs.json` (a single JSON object with exactly these keys), then call `fpl_flow.check_scope()`, which
passes only when the file holds what the later steps need; fix what it says and run it again.

## 2. Fetch and score

Call `fpl_flow.fetch()`. It reads `inputs.json`, runs the statistics for the team (and the league), and
keeps its tables in `fpl-output.txt` (and the rivals' recent and predicted transfers in `rivals.md` when there is a league). No
model work here.

## 3. Research (internet = hypotheses)

Follow `{baseDir}/references/research.md`. In short: gather consensus on captains, injuries, buys/sells, wildcard drafts, chip timing from articles (`exa` `web_search_exa`, then `web_fetch_exa`; or another search/fetch tool found with `discover_tools`), r/FantasyPL via the `reddit` server if connected, and podcast/YouTube titles. Output a table of **claims to test** (player/idea, source, direction), and save it to `research.md`. Do not decide anything here. Reddit is blocked for WebFetch/WebSearch; without Reddit credentials the Reddit MCP returns headlines only (no scores, comments or search), so treat it as a news feed.

### Optional MCP tools (use when connected, skip silently when not)

Find them with `discover_tools` when you need one. Their numbers never replace the script's score (see Principles).

- **fantasy-pl** - facts, no scores. Use it to test claims and look things up: `search_fpl_players`, `get_player_information` (history: minutes, form), `analyze_players` (filter the pool on several criteria), `compare_players`, `analyze_player_fixtures`, `analyze_fixtures`, `get_gameweek_status`, `get_blank_gameweeks`, `get_double_gameweeks`, `get_price_changes`, `get_gameweek_live_scores`, `get_dream_team`. Do not use the team/league lookups the script already covers (`get_my_team`, `get_my_current_team`, `get_team`, `get_manager`, `get_manager_info`, `get_league_standings`): `fpl_flow.fetch` reads the same data, and no FPL login is configured for the authenticated ones. Do not call `update_fpl_credentials` or `check_fpl_authentication`.
- **fpl-intelligence** - advice tools, to cross-check the plan, never to overrule it: `chip_strategy` (timing suggestions), `is_hit_worth_it`, `rival_tracker`, `league_analyzer`, `differential_finder`, `price_predictions`, `captain_pick`, `squad_scout`. Its "expected points" fields equal form, so never use them as forecasts. It returns top-N lists only, which is why the full-player screen is done by the script.
- **reddit** - `browse_subreddit` for r/FantasyPL headlines (research step). Without Reddit credentials it is a headlines-only feed (no search, comments or scores), so treat it as news.
- **exa** - `web_search_exa` for the research step (articles, press-conference summaries) and `web_fetch_exa` to read one.

When one of these is missing, blocked, or weaker than the site itself, load `signed-in-browser` with
`load_skills(["signed-in-browser"])` and follow it: the FPL site or the person's team page for facts, the subreddit for
community, an article site that returns 403, a video's transcript page. It is read-only unless the person asked for
that exact action; never post, reply, follow or transfer from it.

The statistics for this request are already fetched and scored (`fpl-output.txt` in your working directory), and the rivals'
recent and predicted transfers are in `rivals.md` when there is a league: read them for context. You do not decide anything here. Stop when `research.md` holds the table of claims.

## 4. Test the claims against the numbers

`fpl-output.txt` is the statistics layer, already fetched and scored: every player scored over a 5-gameweek horizon from the
official FPL data, with the picks of the managers just above and below the user. Read its tables; details of the score are in
`{baseDir}/references/method.md` (read it once if you need to explain a number). Picks are from the **last finished**
gameweek: other managers' picks for the upcoming gameweek are not public before the deadline. Say so whenever you quote
rival squads.

For each claim, find the player in the script output (or run `evaluate`, or look the player up: fantasy-pl `get_player_information` gives gameweek-by-gameweek minutes and form, `analyze_player_fixtures` the next fixtures) and record a verdict with the number: confirmed / rejected / unclear. A web claim that the stats don't support is rejected, however popular. A strong stats pick the web never mentioned is fine - the web is a shortlist, not a gate.

Save the verdicts, each with its number, to `stats.md` (numbers only: no opinions).

## 5. Draft, with the league overlay

### League overlay

Read the league table the script printed: who is ahead, which chips they have used (`chip(last GW)`), their captains, dead/injured starters. Then apply the rules in `{baseDir}/references/method.md` ("League logic"):
- Owning what every manager ahead owns is neutral; not owning it is exposure. Keep template players unless a clearly better pick exists.
- Differentials (nobody ahead owns them) are where ground is gained - prefer them only when their score is within noise of the alternative.
- Expected value does not depend on ownership; ownership only changes variance. Do not give up real expected points for a differential.

### Draft

```python
import fpl_plan
fpl_plan.optimize(team=<ID>, budget=<APP_BUDGET>, sell="Name=price,...", force="A,B", exclude="C")   # force and exclude are optional
fpl_plan.evaluate(team=<ID>, budget=<APP_BUDGET>, sell="...", squad="<15 names>")
```
`optimize` gives an EV-only squad and a league-aware squad as a **starting point**. If the optimum beats the user's draft by under about 2% it is inside the model's noise - keep the draft. Use `evaluate` on the squad you settle on: it prints the weekly table, best XI per formation (near-ties are decided by the league overlay and by correlation), captain candidates with their expected cost, exposure, flags (doubts, minutes, yellow cards) and the optimistic edge over rivals. Use `Name:TEAM` when a surname is ambiguous (`Thomas:COV`).

Captain: default to the highest first-gameweek score. Only recommend a differential captain when the expected cost is about a point or less or the user has said they want variance; state the cost.

Chips: read `{baseDir}/references/chips.md`, and check the real schedule with fantasy-pl `get_blank_gameweeks` and `get_double_gameweeks`. The season's chip sets and their expiry are in `boot.json` (`start_event`/`stop_event`): check them, do not recall them.

If the user planned to hold the squad for N weeks (typical after a wildcard), read the per-gameweek columns, not just the first: check for a bad run of fixtures, rotation risk (minutes share), suspension risk (yellows), and whether bench cover is real.

Cross-check the draft, never override it: fpl-intelligence `chip_strategy` for chip timing, `is_hit_worth_it` before you
recommend a hit, and `rivals.md` (the rivals' recent transfers and likely next moves) for the overlay. Their numbers are a
second opinion; the script's score decides.

Under a heading "Numbers" in `final.md`, copy the figures that `optimize` and `evaluate` print (the draft's horizon score, the
EV-only optimum, the league-aware optimum, the XI and captain edges). Later steps read your files, not your tool output, so a number that is not in `final.md` cannot be cited.

Write the draft to `final.md` from `{baseDir}/assets/final_draft_template.md`.

## 6. Audit before delivering

Run the checklist in `{baseDir}/references/pitfalls.md`. It exists because earlier plans went wrong in specific ways (budget from list prices, a stale chip rule, a hand-picked shortlist missing whole teams, mixing different metrics so answers contradicted each other). Quick version: one metric throughout; budget is the app's selling-price budget; every team/position was screened by the script rather than by memory; claims about rules are checked, not recalled; any number quoted comes from a script run this session.

Write `audit.md`: each item of the checklist with pass or what you fixed in `final.md`. Fix `final.md` itself where an item
fails.

## 7. Deliver and save state

Finish `final.md`. In the reply: squad, XI, bench order, captain/VC, chip plan, what changed versus last time, and the top risks - in that order, short. Then save state:

```python
fpl_plan.state(<ID>, write={"gw": N, "budget": 100.1, "squad": [...], "xi": [...], "captain": "...", "vice": "...", "chips": {"left": [...], "plan": "..."}, "decisions": ["kept De Cuyper: template, 4/4 ahead own"], "open_questions": [...]})
```

Then call `fpl_flow.check_deliver()`: it passes only when a plan is saved for the team. Do not end until it does.

If the result should be seen again, load `view-builder` with `load_skills(["view-builder"])` and follow it; it will attach a
view to this gameweek, creating the person-visible GW task if none exists.
