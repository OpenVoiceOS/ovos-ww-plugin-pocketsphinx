"""Compare README.md and docs/ with the source. Standard library only.

The source and the tests are read as text and as an AST, never imported.

NOT_RUN: the Python examples and the shell commands. They need pocketsphinx,
an audio source or a network.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = (ROOT / "ovos_ww_plugin_pocketsphinx" / "__init__.py").read_text(encoding="utf-8")
TESTS = (ROOT / "test" / "test_plugin.py").read_text(encoding="utf-8")
PROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
PAGES = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]

# keys that the listener and the plugin loader read, not this plugin
LOADER_KEYS = {"module", "listen", "fallback_ww"}

errors = []


def check(condition, message):
    if not condition:
        errors.append(message)


def flat(node):
    """Text of every string constant in *node*, f-string parts included."""
    return "".join(n.value for n in ast.walk(node)
                   if isinstance(n, ast.Constant) and isinstance(n.value, str))


tree = ast.parse(SOURCE)
cls = next(n for n in tree.body
           if isinstance(n, ast.ClassDef) and n.name == "PocketsphinxHotWordPlugin")
methods = {n.name: n for n in cls.body if isinstance(n, ast.FunctionDef)}
init = methods["__init__"]

# configuration keys and the literal defaults
keys = {}
for node in ast.walk(tree):
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
            and node.func.attr == "get"
            and ast.unparse(node.func.value) == "self.config"):
        key = node.args[0].value
        default = node.args[1] if len(node.args) > 1 else None
        keys[key] = default.value if isinstance(default, ast.Constant) else None
signature = dict(zip([a.arg for a in init.args.args][1:],
                     [ast.literal_eval(d) for d in init.args.defaults]))
keys["lang"] = signature["lang"]
for node in ast.walk(init):
    if (isinstance(node, ast.BoolOp) and isinstance(node.op, ast.Or)
            and "'sample_rate'" in ast.unparse(node.values[0])):
        keys["sample_rate"] = node.values[1].value

readme = (ROOT / "README.md").read_text(encoding="utf-8")
rows = dict(re.findall(r"^\| `(\w+)` \| ([^|]+?) \|", readme, re.M))
check(set(rows) == set(keys), f"README keys {sorted(rows)} != code keys {sorted(keys)}")
for key, default in keys.items():
    if default is None or key not in rows:
        continue
    cell = rows[key].strip("`")
    want = "true" if default is True else str(default)
    check(cell == want, f"README default of {key}: {cell!r} != {want!r}")
for key in ("phonemes", "dict", "hmm", "expected_duration"):
    check(keys.get(key) is None, f"{key} has a literal default in the code")

# entry point name and the JSON examples
names = set(PROJECT["entry-points"]["opm.wake_word"])
check("g2p" in PROJECT["optional-dependencies"], "no g2p extra")
for group in PROJECT["entry-points"]:
    check(f"`{group}`" in (ROOT / "AGENTS.md").read_text(encoding="utf-8"),
          f"AGENTS.md: entry point group {group} missing")

builtin = next(ast.literal_eval(n.value) for n in tree.body
               if isinstance(n, ast.Assign) and n.targets[0].id == "BUILTIN_PHONEMES")
entries = 0
for page in PAGES:
    text = page.read_text(encoding="utf-8")
    for block in re.findall(r"^```json\n(.*?)^```", text, re.S | re.M):
        data = json.loads(block)
        for name, entry in data["hotwords"].items():
            entries += 1
            check(entry["module"] in names, f"{page.name}: module {entry['module']}")
            unknown = set(entry) - set(keys) - LOADER_KEYS
            check(not unknown, f"{page.name}: unknown keys {sorted(unknown)}")
            if "_" in name:
                check("." not in entry.get("phonemes", "."),
                      f"{page.name}: {name} needs one phone group")
            if name == "hey_mycroft":
                check(entry["phonemes"].split()
                      == builtin["hey mycroft"].replace(".", " ").split(),
                      f"{page.name}: hey_mycroft phones differ from the built-in value")

pronunciation = (ROOT / "docs" / "pronunciation.md").read_text(encoding="utf-8")
check(f"`{builtin['hey mycroft']}`" in pronunciation, "built-in value differs")

# load errors
raised = [flat(n.exc) for n in ast.walk(tree) if isinstance(n, ast.Raise) and n.exc]
messages = re.findall(r"^\| (`[^|]+?) \| [^|]+ \| [^|]+ \|$",
                      pronunciation.split("## Load errors")[1], re.M)
check(len(messages) == len(raised), f"{len(messages)} error rows, {len(raised)} raises")
for cell in messages:
    parts = re.findall(r"`([^`]+)`", cell)
    check(any(all(p in text for p in parts) for text in raised),
          f"error message not in the code: {cell}")

# the class, as docs/python.md states it
python_page = (ROOT / "docs" / "python.md").read_text(encoding="utf-8")
stated = ", ".join(f"{k}={json.dumps(v)}".replace("null", "None")
                   for k, v in signature.items())
check(f"PocketsphinxHotWordPlugin({stated})" in python_page, f"signature is ({stated})")
for name in re.findall(r"^\| `(\w+)\(", python_page, re.M):
    check(name in methods, f"python.md: no method {name}")

# the README example is the case that the test suite asserts
example = re.search(r"PocketsphinxHotWordPlugin\((\"go forward\".*?)\)\n", readme)
check(example is not None, "README: no go forward example")
if example:
    phrase, config = ast.literal_eval(f"({example.group(1)})")
    case = next(n for n in ast.walk(ast.parse(TESTS)) if isinstance(n, ast.FunctionDef)
                and n.name == "test_detects_spoken_keyphrase")
    args = next(n for n in ast.walk(case) if isinstance(n, ast.Call)
                and getattr(n.func, "id", "") == "PocketsphinxHotWordPlugin").args
    check([phrase, config] == [ast.literal_eval(a) for a in args],
          "README example differs from test_detects_spoken_keyphrase")
    check("assertTrue" in ast.unparse(case) and "```\nTrue\n```" in readme,
          "README output differs from the test assertion")

print(f"compared {len(keys)} keys, {entries} hotword entries, {len(messages)} error "
      f"messages, 1 signature, 1 example in {len(PAGES)} pages")
print("NOT_RUN: Python examples and shell commands")
for error in errors:
    print("FAIL", error)
sys.exit(1 if errors else 0)
