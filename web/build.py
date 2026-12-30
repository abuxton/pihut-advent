#!/usr/bin/env python3
"""Build the lesson pages from each day's teach.sh.

    python3 web/build.py            write index.html and let-it-glow/dayNN/index.html
    python3 web/build.py --check    write nothing; fail if a page is out of date

The words, the steps and the commands all come from teach.sh, README.md and the
scripts, so change those and build again. Only what differs in the simulator is
here, in SIMULATOR. Needs Python 3.9 or later and bash, nothing else.
"""
import html
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "theme"))
import blog_theme  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
LESSONS = ROOT / "let-it-glow"
REPO = "https://github.com/abuxton/pihut-advent"
LESSONS_FILE = ROOT / "web/lessons.json"      # each lesson's date and status, for its card
CIRCUITS = json.loads((ROOT / "web/circuits.json").read_text())
MPR = ".venv/bin/python -m mpremote"

# Steps of teach.sh that no page needs, and those that only a real Pico needs.
LEFT_OUT = re.compile(r"^Commit ")
REAL_ONLY = re.compile(
    r"^(Is the Pico there\?|Check the LED data pins|Take main\.py off|Are the LCD libraries|Download |Copy |Install it as|Change the message while)"
)

# What to do instead in the simulator, by day and step.
#   text: other words    run: this script    say: Day 12.5's message box, with this message
SIMULATOR = {
    "day01": {
        "Try the REPL yourself": {
            "text": "The Pico here has a live Python prompt too: the box marked >>> under it. Stop any script that's running, then type these one at a time, with Enter after each:\n"
            "  from machine import Pin\n  led = Pin(25, Pin.OUT)\n  led.toggle()\nThe green LED on the board changes each time you toggle it."
        },
    },
    "day12.5": {
        "Which emoticons are there?": {"text": "EMOTICONS"},
        "Say something": {
            "say": "Merry Christmas /tree /star",
            "text": "Type a message and choose Say it. As say.sh does, it saves your words on the Pico as message.txt, then runs scroller.py. Short messages sit still in the middle of the row; longer ones scroll. The strand twinkles along.",
        },
        "Two rows": {"say": "Merry Christmas /tree and a Blinky New Year /star|/snow /present /bell /heart /cane /smile"},
    },
    "day13": {
        "Install the scroller as main.py": {
            "title": "Start the scroller",
            "run": "scroller.py",
            "text": "On a real Pico the scroller goes on as main.py, so that it starts by itself. Here, just run it. 'No message yet' should appear.",
        },
        "Say something": {"text": "With the scroller running, use the Flipper's say box under the Pico: write a message and choose Send. It goes down the wire as 'SAY your message', and 'Sent!' shows on the Flipper when the Pico answers."},
        "Change the lights": {"text": "Now the Flipper's lights box: pick one and choose Send. The strand changes straight away, and the message on the LCD stays as it was. Try Rainbow, then a brightness."},
    },
}


def steps_of(day):
    """Run a copy of teach.sh with a stand-in framework that writes its steps down."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        (tmp / "lib").mkdir()
        (tmp / "lib/do-nothing.sh").write_text(
            "say() { printf '%s\\0' \"$@\"; }\n"
            "guide() { say guide \"$1\" '' ''; }\n"
            "explain() { say explain \"$1\" \"$2\" ''; }\n"
            "manual() { say manual \"$1\" \"$2\" ''; }\n"
            "cmd() { say cmd \"$1\" \"$2\" \"$3\"; }\n"
            "dn_main() { dn_steps; }\n"
        )
        script = tmp / "let-it-glow" / day / "teach.sh"
        script.parent.mkdir(parents=True)
        script.write_text((LESSONS / day / "teach.sh").read_text())
        out = subprocess.run(["bash", str(script)], check=True, capture_output=True, text=True).stdout
    fields = out.split("\0")[:-1]
    return [fields[i : i + 4] for i in range(0, len(fields), 4)]


def inline(text):
    """README Markdown, as far as these READMEs use it, to HTML."""
    text = html.escape(text, quote=False)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)

    def link(m):
        url = re.sub(r"^\.\./(day[\d.]+)/README\.md$", r"../\1/", m[2])
        return f'<a href="{html.escape(url)}">{m[1]}</a>'

    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link, text)


def about(day):
    """Title, summary, box, guide and warning, from the top of the day's README."""
    lines = (LESSONS / day / "README.md").read_text().split("\n## ")[0].splitlines()
    number, title = re.match(r"# Day ([\d.]+) – (.+)", lines[0]).groups()
    info = {"day": day, "number": number, "title": title, "box": "", "guide": "", "warning": "", "summary": "", "more": []}
    for line in lines[1:]:
        if m := re.match(r"\*\*(Box|Guide):\*\* (.+)", line):
            info[m[1].lower()] = m[2]
        elif line.startswith("> "):
            info["warning"] = line[2:]
        elif line.strip() and not info["summary"]:
            info["summary"] = line
        elif line.strip():
            info["more"].append(line)
    return info


def prose(text):
    """A step's text: paragraphs, and lines that start with two spaces as code."""
    out = []
    for is_code, lines in _runs(text.split("\n")):
        if is_code:
            out.append("<pre>" + html.escape("\n".join(l[2:] for l in lines)) + "</pre>")
        else:
            body = "<br>\n".join(html.escape(l, quote=False) for l in lines)
            body = re.sub(r"(https://[^\s<]+?)(?=[.,)]?(\s|<|$))", r'<a href="\1">\1</a>', body)
            out.append(f"<p>{body}</p>")
    return "\n".join(out)


def _runs(lines):
    runs = []
    for line in lines:
        code = line.startswith("  ")
        if runs and runs[-1][0] == code:
            runs[-1][1].append(line)
        else:
            runs.append((code, [line]))
    return runs


def titled(title):
    """Split "(FAST, Ctrl+C to stop)" off a title: it becomes a hint under it."""
    hints = []
    m = re.search(r"\s*\(([^)]*(?:to stop|FLASHING|FAST)[^)]*)\)$", title)
    if m:
        title = title[: m.start()]
        for part in m[1].split(", "):
            if part.endswith("to stop"):
                keys = "BOOTSEL or Ctrl+C" if "BOOTSEL" in part else "Ctrl+C"
                hints.append(f'<span data-in="sim">Runs until you press Stop{" or BOOTSEL" if "BOOTSEL" in part else ""}</span><span data-in="real">Runs until you press {keys}</span>')
            elif re.match(r"(?i)(fast|flashing)", part):
                hints.append('<span class="flash">Flashing lights</span>')
            else:
                hints.append(f"<span>{html.escape(part[0].upper() + part[1:])}</span>")
    return title, f'<p class="hints">{"".join(hints)}</p>' if hints else ""


def editor(code, name, button="Run", link=""):
    rows = min(max(code.count("\n") + 1, 2), 26)
    shown = f'<a href="{link}">{name}</a>' if link else name
    return (
        f'<div class="code" data-in="sim" data-name="{html.escape(name)}">'
        f'<div class="code-bar"><span>{shown}</span><button type="button" class="undo" hidden>Undo changes</button>'
        f'<button type="button" class="run">{button}</button></div>'
        f'<textarea rows="{rows}" spellcheck="false" autocapitalize="off" autocomplete="off" aria-label="{html.escape(name)}">\n{html.escape(code)}</textarea></div>'
    )


def command(text, code="", name=""):
    listing = f"<details><summary>Read {name} first</summary><pre>{html.escape(code)}</pre></details>" if code else ""
    return f'<div data-in="real">{listing}<div class="shell"><pre>{html.escape(text)}</pre><button type="button" class="copy">Copy</button></div></div>'


def section(title, body, where="both", hints=""):
    return f'<section class="step" data-in="{where}">\n<h2>{html.escape(title, quote=False)}</h2>\n{hints}\n{body}\n</section>'


def emoticons():
    source = (LESSONS / "day12.5/scroller.py").read_text()
    names = re.findall(r'^    "([a-z]+)":', source, re.M)
    return "These are the ones in scroller.py: " + ", ".join("/" + n for n in names) + ".\n/gift is the same as /present, /snowflake the same as /snow, and // is a plain slash."


def page_steps(day):
    has_sim = day in CIRCUITS
    special = SIMULATOR.get(day, {})
    steps = [s for s in steps_of(day) if s[0] != "guide" and not LEFT_OUT.match(s[1])]
    plain = lambda s: titled(s[1])[0]
    out, built = [], False
    i = 0
    while i < len(steps):
        kind, full, text, shell = steps[i]
        title, hints = titled(full)
        other = special.get(title)
        text = text.replace("press [r]", "run this")
        if kind == "manual" and has_sim and not other:
            group = [steps[i]]
            while i + len(group) < len(steps) and steps[i + len(group)][0] == "manual" and plain(steps[i + len(group)]) not in special:
                group.append(steps[i + len(group)])
            if len(group) > 1 and not built:
                built = True
                items = "".join(f"<li><strong>{html.escape(g[1])}</strong>{prose(g[2])}</li>" for g in group)
                out.append(section("The circuit is ready", "<p>The Pico on this page is already wired up, on the same pins as the real thing. Trace each wire from its pin to its part before you go on.</p>"
                    f"<details><summary>How to build it on a real breadboard</summary><ol class=\"steps\">{items}</ol></details>", "sim"))
            out += [section(g[1], prose(g[2]), "real") for g in group]
            i += len(group)
            continue
        i += 1
        script = re.search(r"mpremote run (let-it-glow/\S+\.py)\s*$", shell)
        snippet = re.fullmatch(re.escape(MPR) + r' exec "(.*)"', shell, re.S)
        if kind != "cmd":
            real = section(title, prose(text), "real" if other or (kind == "manual" and has_sim) else "both", hints)
            out.append(real)
        elif script and not other:
            path = ROOT / script[1]
            code = path.read_text()
            run = re.sub(r"^cat .*?; (echo '.*?'; )?", "", shell)
            run = run.replace(f"&& cat {script[1]}; echo '--- running on the Pico ---';", "&&")
            out.append(section(title, prose(text) + editor(code, path.name, link=path.name) + command(run, code, path.name), "both", hints))
        elif snippet and not other and not REAL_ONLY.match(title):
            code = re.sub(r"; ?(?![^(\[]*[)\]])", "\n", snippet[1])
            out.append(section(title, prose(text) + editor(code, "a few lines of Python") + command(shell), "both", hints))
        else:
            out.append(section(title, prose(text) + command(shell), "real", hints))
        if other:
            words = emoticons() if other.get("text") == "EMOTICONS" else other.get("text", text)
            body = prose(words)
            if "run" in other:
                body += editor((LESSONS / day / other["run"]).read_text(), other["run"], link=other["run"])
            if "say" in other:
                body += (f'<form class="say" data-in="sim"><input type="text" aria-label="Your message" value="{html.escape(other["say"])}"><button class="run">Say it</button></form>'
                    f'<details><summary>Read scroller.py</summary><pre class="scroller">{html.escape((LESSONS / day / "scroller.py").read_text())}</pre></details>')
            out.append(section(other.get("title", title), body, "sim", hints))
    return out


def circuit(day):
    """The player's settings: the circuit, and where the lesson's libraries come from."""
    config = json.loads(json.dumps(CIRCUITS[day]))
    names = config.pop("libraries", [])
    if names:
        teach = (LESSONS / "day12/teach.sh").read_text()
        value = dict(re.findall(r'^(\w+)="([^"]*)"', teach, re.M))
        dht = value["DHT_URL"].replace("$DHT_SHA", value["DHT_SHA"])
        lcd = value["LCD_URL"].replace("$LCD_SHA", value["LCD_SHA"])
        config["fetch"] = {n: dht if n == "dht20.py" else f"{lcd}/{n}" for n in names}
        # The library tidies the memory after every character it writes. A real Pico has time for
        # that; in the simulator it makes the screen three times slower, and nothing needs it.
        slow = "pico_i2c_lcd.py"
        if slow in config["fetch"]:
            config["fetch"][slow] = {"url": config["fetch"][slow], "replace": [["gc.collect()", "pass"]]}
    for part in config["parts"]:
        if part["type"] == "flipper":
            source = (LESSONS / day / "lights.js").read_text()
            strings = lambda name: re.findall(r'"([^"]*)"', re.search(rf"let {name} = \[(.*?)\];", source, re.S)[1])
            part["lights"] = [p for p in zip(strings("labels"), strings("words")) if p[1]] + [(f"Brightness {n}", f"level {n}") for n in range(1, 6)]
    return config


HEAD = """<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
{icon}
<link rel="stylesheet" href="{up}web/theme/style.css">
<link rel="stylesheet" href="{up}web/lesson.css">{more}
</head>
<!-- Built by web/build.py. Do not edit by hand. -->
"""
SITE = "Let it Glow"        # its name in the blog's menu

CREDIT = ('<p class="credit">The Pico on this page is simulated by <a href="https://github.com/davidmonterocrespo24/velxio">Velxio</a>\'s open-source simulator, running MicroPython 1.20. '
    'The player is free software under the AGPL 3.0: <a href="{repo}/tree/main/web/player">get its source and licences</a>. It has no warranty.</p>')


def plain_text(text):
    return html.escape(re.sub(r"<[^>]+>", "", inline(text)))


def head(title, description, up="", more=""):
    return HEAD.format(title=title, description=description, up=up, more=more, icon=blog_theme.ICON)


def day_page(info, before, after):
    day = info["day"]
    has_sim = day in CIRCUITS
    steps = page_steps(day)
    guide = f'<strong>Guide:</strong> {inline(info["guide"])}' if info["guide"] else ""
    facts = f'<p class="facts"><strong>Box:</strong> {inline(info["box"])}<br>{guide}</p>'
    warn = f'<div class="warn">{inline(info["warning"])}</div>' if info["warning"] else ""
    modes = ('<div class="modes" role="group" aria-label="What are you using?" hidden><button type="button" data-mode="sim">Simulator</button><button type="button" data-mode="real">My own Pico</button></div>'
        if has_sim else '<div class="note">This one needs a real Flipper Zero and a computer, so there is nothing to simulate. Read it here, then do it on your desk.</div>')
    player = f'<aside class="bench" data-in="sim" aria-label="The simulated Pico"><div id="pico"></div></aside>' if has_sim else ""
    nav = '<nav class="course">' + (f'<a href="../{before["day"]}/">Day {before["number"]}: {html.escape(before["title"])}</a>' if before else "<span></span>") \
        + '<a href="../../">All days</a>' + (f'<a href="../{after["day"]}/">Day {after["number"]}: {html.escape(after["title"])}</a>' if after else "<span></span>") + "</nav>"
    config = f'<script type="application/json" id="circuit">{json.dumps(circuit(day)).replace("</", "<" + chr(92) + "/")}</script>\n' if has_sim else ""
    return head(title=f'Day {info["number"]} · {html.escape(info["title"])}', description=plain_text(info["summary"]), up="../../", more='\n<link rel="stylesheet" href="../../web/player/built/player.css">' if has_sim else "") + f"""<body class="lesson{'' if has_sim else ' reading'}" data-mode="{'sim' if has_sim else 'real'}">
{blog_theme.frame(SITE, "../../", "../../web/theme", [(f'Day {info["number"]}: {info["title"]}', None)])}
<main>
<header class="lesson">
  <div class="kicker">Day {info["number"]}</div>
  <h1>{html.escape(info["title"])}</h1>
  <p class="lede">{inline(info["summary"])}</p>
  {facts}
</header>
{warn}
{modes}
<div class="note" data-in="real">The commands run from a copy of <a href="{REPO}">the repository</a>, on a Mac or Linux. The same lesson runs in a terminal there too: <code>./let-it-glow/{day}/teach.sh</code></div>
<noscript><div class="warn">The simulator and the Next button need JavaScript. Every step is below, for the simulator and for a real Pico.</div></noscript>
<div class="desk">
<div class="steps-pane">
<div class="walk" hidden><button type="button" class="back">Back</button><span class="where" role="status"></span><button type="button" class="all">Show all</button><button type="button" class="next">Next</button></div>
{chr(10).join(steps)}
<div class="walk walk-end" hidden><button type="button" class="back">Back</button><button type="button" class="next">Next</button></div>
</div>
{player}
</div>
<p class="credit"><a href="{REPO}/tree/main/let-it-glow/{day}">This day's scripts, notes and terminal lesson</a> are on GitHub.</p>
{CREDIT.format(repo=REPO) if has_sim else ""}
{nav}
</main>
{config}<script type="module" src="../../web/lesson.js"></script>
</body>
</html>
"""


def index_page(days, record):
    def card(info):
        badge = '<span class="badge">In your browser</span>' if info["day"] in CIRCUITS else '<span class="badge draft">Real kit only</span>'
        parts = "" if info["box"].startswith("none") else f"<span>{plain_text(info['box'])}</span>"
        return f"""<article class="card">
  <h3><a href="let-it-glow/{info["day"]}/">Day {info["number"]}: {html.escape(info["title"].replace(" (bonus)", ""))}</a></h3>
  <p class="summary">{re.sub(r"</?a[^>]*>", "", inline(info["summary"]))}</p>
  <div class="meta">{blog_theme.month(record[info["day"]]["date"])}{badge}{parts}</div>
  {blog_theme.banner(record[info["day"]]["status"])}
</article>"""

    main = [d for d in days if "." not in d["number"] and int(d["number"]) <= 12]
    bonus = [d for d in days if d not in main]
    return head(title="Let it Glow | Opinions of a Shadow Engineer!", description="Twelve days of lights and inputs on a Raspberry Pi Pico, step by step, with a simulated Pico in every lesson.") + f"""<body class="board">
{blog_theme.frame(SITE, "./", "web/theme")}
<main>
<header class="lesson">
  <div class="kicker">Raspberry Pi Pico · MicroPython · {len(days)} lessons</div>
  <h1>Let it Glow</h1>
  <p class="lede">Twelve days of lights and inputs on a Raspberry Pi Pico, from one LED to a scrolling screen. Each lesson has a working Pico on the page, so you can do it with no kit at all.</p>
</header>
<p>These follow The Pi Hut's <a href="https://thepihut.com/pages/maker-advent-2023-guides">Let it Glow Maker Advent Calendar</a>. Read a step, change the code if you like, and press Run. If you have the parts, every lesson also has the wiring and commands for your own Pico. New to this? Start at <a href="let-it-glow/day01/">Day 1</a>.</p>
<section class="board-group">
<h2>The twelve days</h2>
<div class="cards">
{chr(10).join(map(card, main))}
</div>
</section>
<section class="board-group">
<h2>Bonus days</h2>
<div class="cards">
{chr(10).join(map(card, bonus))}
</div>
</section>
<p class="credit">The scripts, the terminal lessons and the wiring notes are in <a href="{REPO}">the repository</a>.</p>
{CREDIT.format(repo=REPO)}
</main>
</body>
</html>
"""


def pages():
    days = [about(d.parent.name) for d in LESSONS.glob("day*/teach.sh")]
    days.sort(key=lambda d: float(d["number"]))
    record = blog_theme.lessons(ROOT, LESSONS_FILE, {d["day"]: LESSONS / d["day"] / "teach.sh" for d in days})
    yield LESSONS_FILE, blog_theme.lessons_text(record)
    yield ROOT / "index.html", index_page(days, record)
    for i, info in enumerate(days):
        yield LESSONS / info["day"] / "index.html", day_page(info, days[i - 1] if i else None, days[i + 1] if i + 1 < len(days) else None)


def main():
    check = sys.argv[1:] == ["--check"]
    if sys.argv[1:] and not check:
        sys.exit(__doc__)
    stale = []
    for path, text in pages():
        if path.exists() and path.read_text() == text:
            continue
        stale.append(str(path.relative_to(ROOT)))
        if not check:
            path.write_text(text)
    if check and stale:
        sys.exit("Out of date, run python3 web/build.py:\n  " + "\n  ".join(stale))
    print("Up to date" if not stale else "Wrote " + ", ".join(stale))


if __name__ == "__main__":
    main()
