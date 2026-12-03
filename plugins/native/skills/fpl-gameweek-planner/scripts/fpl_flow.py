"""The mechanical steps of the FPL flow, as functions to call from `run_code`.

  profile(team)    what the FPL tools know about the team (bank, free transfers, chips, injuries, price moves, selling prices,
                   leagues), distilled to a few lines; the large tool replies never reach the model
  check_scope()    passes only when inputs.json holds what the later steps need
  fetch()          read inputs.json, run the statistics for the team (and league), keep the tables in fpl-output.txt; with a
                   league, also distil the rival tracker into rivals.md
  check_deliver()  passes only when a plan is saved for the team

Each prints what it found and returns; when a step is not done it raises StepFailed, whose text is the reason.
"""

import contextlib
import io
import json
from pathlib import Path

import fpl_plan
from tenant_worker.skill_sdk import ToolRefused, call_tool, http_get_json


class StepFailed(Exception):
    """The step is not done; the message says why and what to do."""


def unwrap(value):
    """A tool reply as the hub hands it over: the object itself, or {"result": ...} around it, or a JSON string."""
    if isinstance(value, dict) and set(value) == {"result"}:
        value = value["result"]
    if isinstance(value, str):
        value = json.loads(value)
    return value


def call(server: str, tool: str, arguments: dict):
    return unwrap(call_tool(server, tool, arguments))


API = "https://fantasy.premierleague.com/api"


def api_get(path: str):
    data = http_get_json(f"{API}/{path}", {"User-Agent": "Mozilla/5.0"})
    if data is None:
        raise OSError(f"{path}: not available")
    return data


def selling_prices(squad_ids: list[int], elements: list[dict], transfers: list[dict]) -> list[dict]:
    """What each player in the squad would fetch if sold now. FPL pays the purchase price plus half the rise, rounded down to
    0.1m, and the current price when it has fallen. The purchase price is the price paid in the latest transfer for the
    player, else his start-of-season price (a player never transferred in was in the first squad). Prices are in tenths."""
    by_id = {e["id"]: e for e in elements}
    bought = {}
    for t in sorted(transfers, key=lambda t: t["time"]):
        bought[t["element_in"]] = t["element_in_cost"]
    rows = []
    for element_id in squad_ids:
        e = by_id[element_id]
        now = e["now_cost"]
        purchase = bought.get(element_id, now - e["cost_change_start"])
        sell = now if now <= purchase else purchase + (now - purchase) // 2
        rows.append({"name": e["web_name"], "purchase": purchase, "now": now, "sell": sell})
    return rows


def summarize_selling(rows: list[dict], bank_tenths: int) -> str:
    sell = sum(r["sell"] for r in rows)
    now = sum(r["now"] for r in rows)
    budget = sell + bank_tenths
    return (
        "Selling prices (derived from the price paid for each player): " + ", ".join(f"{r['name']} {r['sell'] / 10:.1f}" for r in rows) + ".\n"
        f"Squad sells for {sell / 10:.1f}m + bank {bank_tenths / 10:.1f}m = TRUE BUDGET {budget / 10:.1f}m "
        f"(the same squad is worth {now / 10:.1f}m at current prices: do not use that).\n"
        "For inputs.json: \"budget\": " + f"{budget / 10:.1f}" + ", \"sell\": \"" + ",".join(f"{r['name']}={r['sell'] / 10:.1f}" for r in rows) + "\""
    )


def summarize_leagues(entry: dict, sizes: dict[int, int]) -> str:
    """The private classic leagues the team is in (league_type 'x'), with the rank in each and its size."""
    mine = [l for l in entry.get("leagues", {}).get("classic", []) if l.get("league_type") == "x"]
    if not mine:
        return "Private classic leagues: none (no league overlay is possible)."
    rows = [f"{l['name']} (id {l['id']}, you are {l.get('entry_rank')} of {sizes.get(l['id'], '?')})" for l in mine]
    return "Private classic leagues: " + "; ".join(rows) + "."


def names(rows, key="name", limit=4) -> str:
    return ", ".join(str(r.get(key)) for r in (rows or [])[:limit] if isinstance(r, dict) and r.get(key)) or "none"


def summarize_profile(hub: dict) -> str:
    status = hub.get("manager_status", {})
    health = hub.get("squad_health", {})
    mine = {p.get("name") for p in hub.get("squad", []) if isinstance(p, dict)}
    preds = hub.get("price_predictions", {})
    risers = [p["player"]["name"] for p in preds.get("likely_risers", []) if p.get("player", {}).get("name") in mine]
    fallers = [p["player"]["name"] for p in preds.get("likely_fallers", []) if p.get("player", {}).get("name") in mine]
    used = ", ".join(f"{c.get('name')} (GW{c.get('gameweek')})" for c in status.get("chips_used", [])) or "none"
    lines = [
        f"FPL profile, team {hub.get('team_id')}: gameweek {hub.get('gameweek')} done, preparing {hub.get('prepping_for')}.",
        f"Overall rank {status.get('overall_rank'):,}, {status.get('total_points')} points." if isinstance(status.get("overall_rank"), int)
        else f"{status.get('total_points')} points.",
        f"Bank {hub.get('bank')}m, free transfers {status.get('free_transfers')}, squad value {hub.get('squad_value')}m. "
        f"The tool's total_budget {hub.get('total_budget')}m is at CURRENT prices: the true budget is the selling value plus "
        "the bank, printed below.",
        f"Chips already played: {used}. Available for {hub.get('prepping_for')}: "
        f"{', '.join(status.get('chips_remaining', [])) or 'none'} (a chip played in a past gameweek, wildcard included, "
        "is not available again until its set resets; the set's events are in the bootstrap data).",
        "Injured or doubtful: " + (", ".join(f"{p.get('name')} ({p.get('status')})" for p in health.get("injured_or_doubtful", [])) or "none"),
        "Poor-form starters: " + (", ".join(f"{p.get('name')} ({p.get('form')})" for p in health.get("poor_form_starters", [])) or "none"),
        f"Price moves tonight touching the squad: rising {', '.join(risers) or 'none'}; falling {', '.join(fallers) or 'none'}.",
    ]
    return "\n".join(lines)


def summarize_rivals(rt: dict) -> str:
    me = rt.get("your_position", {})
    lines = [f"League {rt.get('league_name')} ({rt.get('total_managers')} managers), standings as of GW{rt.get('standings_as_of_gw')}: "
             f"you are {me.get('rank')} with {me.get('total_points')} points."]
    for r in rt.get("rivals", []):
        lines.append(f"- #{r.get('rank')} {r.get('team_name')} ({r.get('manager_name')}) {r.get('total_points')} pts, "
                     f"{abs(r.get('point_gap', 0))} {r.get('gap_direction')}; same captain: "
                     f"{'yes' if r.get('captain', {}).get('same_captain') else 'no'}; shares {r.get('shared_players')} players")
        if r.get("weaknesses"):
            lines.append("    weaknesses: " + "; ".join(r["weaknesses"]))
        moves = [f"in {t['in']['name']} / out {t['out']['name']} (GW{t['gameweek']})" for t in r.get("recent_transfers", [])[:4]
                 if isinstance(t, dict) and t.get("in") and t.get("out")]
        if moves:
            lines.append("    recent transfers: " + "; ".join(moves))
        pred = r.get("transfer_prediction", {})
        if pred:
            lines.append(f"    likely next: out {names(pred.get('likely_transfers_out'), limit=3)}; in {names(pred.get('likely_transfers_in'), limit=3)}")
    if rt.get("strategy"):
        lines.append("Tracker's strategy notes: " + " | ".join(rt["strategy"][:4]))
    return "\n".join(lines)


def load_inputs(path: str = "inputs.json") -> dict:
    try:
        inputs = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise StepFailed(f"cannot read {path}: {e}. The scope step must write it.")
    if not str(inputs.get("team", "")).strip().isdigit():
        raise StepFailed(f"{path} needs a numeric FPL team id under \"team\", got {inputs.get('team')!r}")
    return inputs


def scope_problems(inputs: dict) -> list[str]:
    problems = []
    if not str(inputs.get("team", "")).strip().isdigit():
        problems.append('"team" must be the numeric FPL team id')
    league = str(inputs.get("league", "")).strip()
    if league and not league.isdigit():
        problems.append(f'"league" must be ONE numeric league id (or empty), got {league!r}: pick a single league, not a list')
    try:
        float(inputs.get("budget"))
    except (TypeError, ValueError):
        problems.append('"budget" must be a number: copy it from the profile\'s "For inputs.json" line')
    if not isinstance(inputs.get("chips", []), list):
        problems.append('"chips" must be a list')
    if not str(inputs.get("goal", "")).strip():
        problems.append('"goal" is missing: say it, or choose the default and list it under "assumptions"')
    return problems


def check_scope() -> None:
    try:
        inputs = json.loads(Path("inputs.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise StepFailed(f"inputs.json is not in your working directory ({Path.cwd()}) or is not valid JSON: {e}")
    problems = scope_problems(inputs)
    if problems:
        raise StepFailed("; ".join(problems))
    print("inputs.json is complete")


def run_planner(**arguments) -> str:
    """`fpl_plan.run_all(**arguments)`, returning what it printed."""
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            fpl_plan.run_all(**arguments)
    except fpl_plan.PlannerError as e:
        raise StepFailed(f"the planner stopped:\n{(out.getvalue() + str(e))[-1200:]}")
    return out.getvalue()


def profile(team: int) -> None:
    try:
        hub = call("fpl-intelligence", "fpl_manager_hub", {"team_id": team})
    except ToolRefused as e:
        raise StepFailed(f"the FPL profile tool failed: {e}. Ask the person for bank, free transfers and chips instead.")
    print(summarize_profile(hub))
    try:
        elements = api_get("bootstrap-static/")["elements"]
        transfers = api_get(f"entry/{team}/transfers/")
        entry = api_get(f"entry/{team}/")
        squad_ids = [p["element_id"] for p in hub.get("squad", [])]
        print(summarize_selling(selling_prices(squad_ids, elements, transfers), round(float(hub.get("bank", 0)) * 10)))
        sizes = {}
        for league in entry.get("leagues", {}).get("classic", []):
            if league.get("league_type") == "x":
                standings = api_get(f"leagues-classic/{league['id']}/standings/")["standings"]
                sizes[league["id"]] = len(standings["results"])
        print(summarize_leagues(entry, sizes))
    except (OSError, ValueError, KeyError) as e:
        raise StepFailed(f"selling prices or leagues could not be read from the FPL API: {e}. Ask the person only for what is missing.")


def fetch() -> None:
    inputs = load_inputs()
    league = str(inputs.get("league", "")).strip()
    output = run_planner(team=int(str(inputs["team"]).strip()), league=int(league) if league else None)
    Path("fpl-output.txt").write_text(output, encoding="utf-8")
    if league.isdigit():
        try:
            rivals = summarize_rivals(call("fpl-intelligence", "rival_tracker", {"league_id": int(league), "team_id": int(str(inputs["team"]).strip())}))
        except ToolRefused as e:
            raise StepFailed(f"the rival tracker failed: {e}")
        Path("rivals.md").write_text(rivals + "\n", encoding="utf-8")
    print(f"fetched and scored; {len(output)} characters of tables in fpl-output.txt"
          + ("; rivals' transfers in rivals.md" if league.isdigit() else ""))


def check_deliver() -> None:
    inputs = load_inputs()
    if not fpl_plan.state(int(str(inputs["team"]).strip())):
        raise StepFailed("no plan is saved for this team yet: call fpl_plan.state(team, write={...}) as the step says")
    print("a plan is saved")
