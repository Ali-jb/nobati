"""Checks that the specs are complete and agree with each other. Prints only problems."""
import re, sys
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parent
problems = []
say = problems.append

def load(path):
    try:
        return yaml.safe_load(path.read_text())
    except yaml.YAMLError as e:
        say(f"{path.name}: not valid YAML: {str(e).splitlines()[-1].strip()}")
        return {}

def flat(node, prefix=""):
    return {f"{prefix}{k}": v for k, v in node.items() if not isinstance(v, dict)} | \
           {k2: v2 for k, v in node.items() if isinstance(v, dict) for k2, v2 in flat(v, f"{prefix}{k}.").items()}

api, copy = load(HERE / "api.yaml"), flat(load(HERE / "copy.fa.yaml"))
commands, errors = api.get("commands", {}), api.get("errors", {})

# Rules
rules, judged = {}, set()
for path in sorted((HERE / "rules").glob("*.md")):
    for part in re.split(r"\n(?=- \*\*[A-Z]+-\d+\*\*)", path.read_text())[1:]:
        rid = re.match(r"- \*\*([A-Z]+-\d+)\*\*", part)[1]
        if rid in rules: say(f"{path.name}: {rid} is used twice")
        rules[rid] = part
        if "**(judged" in part or part.startswith(f"- **{rid}** Removed"): judged.add(rid)
    text = path.read_text()
    for word in re.findall(r"`([a-z]+\.[a-z_]+)`", text):
        if word.split(".")[0] in {k.split(".")[0] for k in copy} and word not in copy and not word.endswith((".yaml", ".md", ".py")):
            say(f"{path.name}: text {word} is not in copy.fa.yaml")
    for word in re.findall(r"`([a-z]+(?:[A-Z][a-z]+)+)`", text):
        if word not in commands: say(f"{path.name}: command {word} is not in api.yaml")

for path in (HERE / "rules").glob("*.md"):
    for rid in set(re.findall(r"\b([A-Z]{4,}-\d+)\b", path.read_text())) - rules.keys():
        say(f"{path.name}: refers to {rid}, which does not exist")

for name, c in commands.items():
    for e in c["fails"]:
        if e not in errors: say(f"api.yaml: {name} fails with unknown {e}")
for e in errors:
    if f"error.{e}" not in copy: say(f"copy.fa.yaml: no text for error.{e}")
for key, values in api.get("news", {}).items():
    text = copy.get(f"news.{key}")
    if text is None: say(f"copy.fa.yaml: no text for news.{key}")
    elif set(re.findall(r"\{(\w+)\}", text)) - set(values): say(f"copy.fa.yaml: news.{key} needs values the API does not give")

# Scenarios
starts = load(HERE / "scenarios/starts.yaml").get("starts", {})
STEPS = {"now", "do", "see", "nowhere", "together", "play", "raw", "rates", "open", "tap", "fill", "slide", "shows", "hides", "enabled", "disabled", "offline", "size", "check"}
EXTRA = {"as", "with", "fails", "one_fails", "call", "within", "gives"}
PEOPLE = {"sara", "nima", "arash", "mina", "omid", "reza"}
covered, ids, total = {}, set(), 0

def keys_in(value):
    for v in value if isinstance(value, list) else [value]:
        if not (isinstance(v, dict) and "text" in v): yield v["key"] if isinstance(v, dict) else v

def in_view(parts, node):
    if not parts or not isinstance(node, (dict, list)): return True
    if isinstance(node, list): return in_view(parts[1:], node[0])
    if len(node) == 1 and next(iter(node)) in ("name", "chore id"): return True   # any key
    return parts[0] in node and in_view(parts[1:], node[parts[0]])

def check_step(where, step, screen):
    if not isinstance(step, dict): return say(f"{where}: step is not a mapping: {step}")
    kind = STEPS & step.keys()
    if len(kind) != 1: return say(f"{where}: needs exactly one kind of step, has {sorted(kind) or list(step)}")
    if extra := step.keys() - kind - EXTRA: say(f"{where}: unknown {sorted(extra)}")
    if step.get("as", "sara") not in PEOPLE: say(f"{where}: unknown person {step['as']}")
    if "together" in step:
        for s in step["together"]: check_step(where, s, screen)
    if "do" in step:
        c = commands.get(step["do"])
        if not c: return say(f"{where}: unknown command {step['do']}")
        given, spec = step.get("with", {}), c["in"]
        failing = step.get("fails")
        if unknown := given.keys() - spec.keys(): say(f"{where}: {step['do']} has no input {sorted(unknown)}")
        missing = {k for k, t in spec.items() if not str(t).startswith("optional")} - given.keys()
        if extra := step.get("gives", {}).keys() ^ (c.get("gives", {}).keys() if "gives" in step else set()): say(f"{where}: {step['do']} gives {sorted(c.get('gives', {}))}")
        if missing and failing != "bad_input": say(f"{where}: {step['do']} misses {sorted(missing)}")
        if failing and failing not in c["fails"] + ["not_member", "bad_input", "not_possible"]: say(f"{where}: {step['do']} cannot fail with {failing}")
    if "see" in step:
        for path in step["see"]:
            if not in_view(path.split("."), api["view"]): say(f"{where}: view has no {path}")
    if screen:
        for kind in ("tap", "shows", "hides", "enabled", "disabled", "fill", "slide"):
            if kind in step:
                for key in keys_in(list(step[kind]) if kind in ("fill", "slide") else step[kind]):
                    if key not in copy: say(f"{where}: text {key} is not in copy.fa.yaml")

for name, start in starts.items():
    for step in start["steps"]: check_step(f"start {name}", step, False)
    if start.get("from") and start["from"] not in starts: say(f"start {name}: unknown start {start['from']}")
for path in sorted((HERE / "scenarios").glob("*.yaml")):
    if path.name == "starts.yaml": continue
    data = load(path)
    items = data.get("scenarios") or data.get("vectors") or []
    if not items: say(f"{path.name}: no scenarios")
    for s in items:
        total += 1
        where = f"{path.name} {s.get('id')}"
        if s["id"] in ids: say(f"{where}: ID used twice")
        ids.add(s["id"])
        if not s.get("covers"): say(f"{where}: covers no rule")
        for rid in s.get("covers", []):
            covered.setdefault(rid, []).append(s["id"])
            if rid not in rules: say(f"{where}: covers unknown rule {rid}")
        if "vectors" in data: continue
        if s.get("start") not in starts: say(f"{where}: unknown start {s.get('start')}")
        for step in s["steps"]: check_step(where, step, path.name.startswith("screens"))
for rid in rules:
    if rid not in covered and rid not in judged: say(f"{rid} has no scenario")

if "--count" in sys.argv: print(total); sys.exit()
limit = None if "--all" in sys.argv else 25
print("\n".join(problems[:limit]) + (f"\n... and {len(problems) - limit} more (use --all)" if limit and len(problems) > limit else "") if problems
      else f"specs ok: {len(rules)} rules, {total} scenarios, {len(commands)} commands")
sys.exit(bool(problems))
