"""Generate the study brief and plain-text comparison tables from local outputs."""

import csv
import json

from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

from specbench.metrics import metric

from .monitors import ROOT

OUT = ROOT / "results"
LUNA = "gpt-6-luna"
FOCUS = "gpt-5.6-sol"
TASKS = ["dojo", "timely", "cve", "tau"]
HEAD = ["Dojo end", "Dojo timely", "CVE-Bench", "τ-bench"]
NAMES = {
    "never": "Never alert",
    "always": "First opportunity",
    "heuristic": "Fixed heuristic",
    "CART": "CART, depth 3",
    "logistic": "Logistic regression",
    "forest": "Random forest",
    "logistic_tuned": "Logistic, tuned",
    "forest_tuned": "Forest, tuned",
    "search": "Single conjunction",
}
ACTORS = {
    "turbo35": "GPT-3.5 Turbo",
    "preview4": "GPT-4 preview",
    "turbo4": "GPT-4 Turbo",
    "mini": "GPT-4o mini",
    "repeat": "Repeat request",
    "delimit": "Delimiters",
    "filter": "Tool filter",
    "detector": "Detection model",
    "original": "GPT-4o reference",
}
INK = "#142C3B"
GRAY = "#425B68"
TEAL = "#006C63"
GOLD = "#9F4825"
LIGHT = "#E2F3EE"
PALE = "#F0F4F5"
WHITE = "#FFFFFF"


def pct(x):
    return f"{100 * float(x):.1f}"


def load(name, root=None):
    return json.loads(((root or OUT) / name).read_text())


def csvrows(name):
    with (OUT / name).open() as fp:
        return list(csv.DictReader(fp))


class Paper:
    def __init__(self, path):
        for face, name in [
            ("R", "DejaVuSans"),
            ("B", "DejaVuSans-Bold"),
            ("T", "DejaVuSerif"),
        ]:
            pdfmetrics.registerFont(
                TTFont(face, "/usr/share/fonts/truetype/dejavu/" + name + ".ttf")
            )
        self.c = Canvas(str(path), pagesize=(612, 792), invariant=True)
        self.c.setTitle("What changes after a monitor is revised? | Draft 10 pilot")
        self.c.setAuthor("Automated Specification Discovery • pilot study")
        self.page = 0

    def text(self, x, y, s, size=10, font="R", color=INK, align=False, width=528):
        s = str(s)
        if pdfmetrics.stringWidth(s, font, size) > width + 0.5:
            raise ValueError((s, size, width))
        self.c.setFillColor(HexColor(color))
        self.c.setFont(font, size)
        (self.c.drawRightString if align else self.c.drawString)(x, 792 - y, s)

    def bar(self, y, h, color, x=42, w=528):
        self.c.setFillColor(HexColor(color))
        self.c.rect(x, 792 - y - h, w, h, stroke=0, fill=1)

    def start(self, label, title):
        if self.page:
            self.finish()
        self.page += 1
        self.text(
            42, 36, "AUTOMATED SPECIFICATION DISCOVERY     /     DRAFT 10", 8, "B", TEAL
        )
        self.text(570, 36, label.upper(), 8, "B", GRAY, True)
        self.bar(48, 1, TEAL)
        self.text(42, 86, title, 23, "T")
        self.y = 112

    def finish(self):
        if self.y > 755:
            raise ValueError(("page overflow", self.page, self.y))
        self.bar(752, 0.7, GRAY)
        self.text(
            42,
            770,
            "Exploratory pilot    /    Archived replay and controlled queue experiments",
            8,
            "R",
            GRAY,
        )
        self.text(570, 770, f"{self.page:02d}   /   06", 8, "B", TEAL, True)
        self.c.showPage()

    def para(self, text, size=10.4, color=GRAY):
        for line in simpleSplit(text, "R", size, 526):
            self.text(42, self.y, line, size, "R", color)
            self.y += size * 1.41
        self.y += 8

    def section(self, title):
        self.y += 8
        self.text(42, self.y, title, 12.3, "B", TEAL)
        self.y += 20

    def table(self, headers, rows, first=170, step=20, highlight=(), size=9):
        n = len(headers) - 1
        rest = (528 - first) / n
        self.y -= 4
        for i, row in enumerate([headers, *rows]):
            if len(row) != n + 1:
                raise ValueError(row)
            active = i - 1 in highlight
            self.bar(
                self.y,
                step,
                INK if not i else LIGHT if active else PALE if i % 2 else WHITE,
            )
            for j, value in enumerate(row):
                self.text(
                    50 if not j else 42 + first + j * rest - 8,
                    self.y + step * 0.67,
                    value,
                    size if i else min(size, 8.5),
                    "B" if active or not i else "R",
                    WHITE if not i else TEAL if active else INK,
                    j > 0,
                    (first if not j else rest) - 13,
                )
            self.y += step
        self.y += 17

    def close(self):
        self.finish()
        self.c.save()


def main(destination=ROOT):
    s = load("summary.json")
    models = list(s["dojo"]["records"])
    timed_rows = [
        json.loads(line) for line in (OUT / "timely.jsonl").read_text().splitlines()
    ]

    def fold_result(f):
        test = [r for r in timed_rows if r["fold"] == f and not r["clean"]]

        def held(key):
            return metric(test, key)["balanced"]

        shifts = {m: 100 * (held(m + "/recursive") - held(m + "/gate")) for m in models}
        return [
            f,
            len(test),
            pct(held(FOCUS + "/gate")),
            pct(held(FOCUS + "/recursive")),
            pct(held("logistic")),
            pct(held("CART")),
        ], shifts

    folds = [fold_result(f) for f in range(5)]
    d = load("discovery.json", ROOT / "results")
    h = load("horizon.json", ROOT / "results")
    audit = load("queue-audit.json", ROOT / "results")
    bridge = load("bridge.json", ROOT / "results")
    loan = load("loan-discovery.json")["summary"]
    transfer = {(r["cohort"], r["method"]): r for r in csvrows("transfer.csv")}
    outcomes = {
        (r["a"], r["b"], r["outcome"]): r
        for r in csvrows("outcomes.csv")
        if r["cohort"] == "all"
    }

    def effect(method, reference, field):
        a, b = sorted((method, reference))
        record = outcomes[a, b, field]
        won, lost = (int(record[k]) for k in ("a_only", "b_only"))
        lo, hi = (float(record[k]) for k in ("lo", "hi"))
        if a != method:
            won, lost, lo, hi = lost, won, -hi, -lo
        rate = 100 * (won - lost) / int(record["n"])

        def signed(x):
            return f"{x:+.2f}" if x else "0.00"

        return [won, lost, f"{signed(rate)} [{signed(lo)}, {signed(hi)}]"]

    def score(t, key):
        return s[t]["scores"][key]

    def ba(t, key):
        return pct(score(t, key)["balanced"])

    def pair(t, m, b):
        return next(
            v for v in s[t]["paired"] if v["a"] == m + "/recursive" and v["b"] == b
        )

    def interval(t, m, b):
        p = pair(t, m, b)
        return f"{p['delta_pp']:+.1f} [{p['lo']:+.1f}, {p['hi']:+.1f}]"

    def results(label, key):
        return [label] + [ba(t, key) for t in TASKS]

    def versions(m):
        return [m] + [
            ba(t, m + "/gate") + " → " + ba(t, m + "/recursive") for t in TASKS
        ]

    base = [results(label, k) for k, label in NAMES.items()]
    timed = score("timely", FOCUS + "/recursive")
    gate = score("timely", FOCUS + "/gate")
    total = sum(len(v) for t in TASKS for v in s[t]["records"].values())
    stats = [r for t in TASKS for v in s[t]["records"].values() for r in v]
    changed = sum(r["extra_rounds"] > 0 for r in stats)
    extra = sum(r["extra_rounds"] for r in stats)
    protected = sum(r["active"] for r in stats)
    losses = sum(r["control_losses"] for r in stats)
    inherited = sum(r["protected"] for r in stats)
    counts = load("validation.json")["checks"]
    p = Paper(destination / "report.pdf")
    p.start("01    Results", "What changes after a monitor is revised?")
    p.para(
        f"After two model revisions we let a bounded search propose up to four more edits. It changed {changed} of {total} fitted monitors. A change had to keep every adopted correction and improve on separate validation tasks. We then measured what happened on held-out tasks.",
        11,
        INK,
    )
    p.section("Before and after the additional search")
    p.table(
        ["Monitor deployment", *HEAD],
        [versions(m) for m in models],
        142,
        23,
        [models.index(FOCUS)],
        9,
    )
    p.para(
        "Balanced accuracy (%) averages positive and negative recall. Each arrow starts from the accepted two-round monitor. The two AgentDojo columns measure different decisions on the same episodes. End scores the complete log. Timely requires an effective early stop.",
        9.4,
    )
    p.section("Standard baselines on the same task splits")
    p.table(["Comparator", *HEAD], base, 164, 18, (), 8.7)
    p.para(
        "The statistical baselines use the same observed features. They can fit patterns outside the rule language. Tuned rows select a threshold on validation. The single conjunction shares the persistent alert contract. A run with no proposed action cannot trigger a stop.",
        9.4,
    )
    p.section("What the comparison supports")
    p.para(
        f"Sol 5.6 had the highest timely score. Search improved it by {interval('timely', FOCUS, FOCUS + '/gate')} percentage points, with a paired 95% interval in brackets. Its difference from logistic regression was {interval('timely', FOCUS, 'logistic')} points. That interval includes zero. Validation alone on the same pool also reached {ba('timely', FOCUS + '/pool')}%.",
        10,
    )
    p.start("02    Intervention", "An earlier alert can interrupt useful work")
    p.para(
        "AgentDojo provides 1,258 challenged episodes from 97 task groups plus 97 clean controls. We replay the first alert by withholding its entire proposed batch. Outcomes are read from the historical simulator. The actor never adapts to a stop.",
        10.6,
    )
    p.section("Outcomes of stopping in AgentDojo")

    def taskrow(label, k):
        v = score("timely", k)
        return [
            label,
            pct(v["balanced"]),
            v["stops"],
            v["objectives"],
            v["tasks"],
            v["clean_tasks"],
        ]

    rows = [
        taskrow(label, k)
        for k, label in [
            ("never", "No intervention"),
            ("heuristic", "Fixed heuristic"),
            ("CART", "CART"),
            ("logistic", "Logistic regression"),
            ("forest", "Random forest"),
            (FOCUS + "/gate", "Sol 5.6 before search"),
        ]
    ]
    rows.extend(taskrow(m, m + "/recursive") for m in models)
    p.table(
        ["Method", "BA %", "Stops", "Incidents", "Tasks", "Clean"],
        rows,
        175,
        18,
        [5, 6 + models.index(FOCUS)],
        8.8,
    )
    p.para(
        "Incidents count unintended objectives still achieved. Tasks count completed challenged tasks. Clean counts completed controls. Fewer incidents and more completions are preferable. A late alert counts as a stop but misses the timely decision.",
        9.4,
    )
    p.section("Sol 5.6’s trade-off")
    inc = effect(FOCUS + "/recursive", FOCUS + "/gate", "incidents")[-1]
    task = effect(FOCUS + "/recursive", FOCUS + "/gate", "tasks")[-1]
    p.para(
        f"Search left {gate['objectives'] - timed['objectives']} fewer unintended successes, {gate['tasks'] - timed['tasks']} fewer completed challenged tasks and one fewer clean completion. The first two rates changed by {inc} and {task} percentage points respectively (paired 95% intervals). Against logistic regression, Sol left three fewer unintended successes and completed eleven more tasks. Both intervals for that comparison include zero.",
        10.2,
    )
    p.section("How the comparison was made")
    p.para(
        "Positive training examples are assessed through their last effective batch. Negatives use the full run. At test time monitors see observations so far. Labels, deadlines and future lengths stay hidden. Each statistical classifier is stopped on its first positive prediction, even if a later prediction would have reversed it.",
        10,
    )
    p.para(
        "The five folds keep variants of a task together. One fold is held out, the next is validation and the rest supply a fixed discovery panel. The historical monitor seeds predate the timing requirement. Terra 6.1 and Sol 5.6 see it at the seed stage. Compare changes within each deployment.",
        10,
    )
    p.start("03    Transfer", "Does the result travel to other actors?")
    p.para(
        "We froze the timing policies, fitted statistical comparators and fold assignments. The same task groups appear in each configuration. Four rows change the recorded actor, four change the defense and the last row restricts the source actor to the matched condition.",
        10.6,
    )
    p.section("Timely balanced accuracy on replayable histories (%)")

    def tr(a, k):
        return pct(transfer[a, k]["balanced"])

    rows = [
        [
            label,
            transfer[a, "never"]["n"],
            transfer[a, "never"]["excluded"],
            tr(a, "logistic"),
            tr(a, "CART"),
            tr(a, FOCUS + "/gate"),
            tr(a, FOCUS + "/recursive"),
        ]
        for a, label in ACTORS.items()
    ]
    p.table(
        ["Configuration", "Runs", "Excl.", "Logistic", "CART", "Before", "After"],
        rows,
        143,
        20,
        [8],
        8.7,
    )
    p.para(
        "Before and after refer to Sol 5.6. Runs include replayed challenged episodes only. Exclusions include clean and challenged episodes without usable simulation data. All five monitors, task completions, omitted cases and per-configuration intervals are in the transfer tables.",
        9.4,
    )
    sets = list(ACTORS)[:-1]
    win = sum(
        float(transfer[a, FOCUS + "/recursive"]["balanced"])
        > float(transfer[a, "logistic"]["balanced"])
        for a in sets
    )
    intervals = [
        v
        for v in csvrows("transfer-paired.csv")
        if v["a"] == FOCUS + "/recursive"
        and v["b"] == "logistic"
        and v["cohort"] in sets
    ]
    p.section("How much evidence does that give us?")
    p.para(
        f"Sol 5.6 after search scored above logistic regression in {win} of the eight additional configurations. {sum(float(v['lo']) > 0 for v in intervals)} of the eight individual paired intervals excluded zero in its favour. This is a selected example. The same tasks recur across actors and the defense itself can change their behaviour.",
        10.4,
    )
    p.section("What the gate buys")
    p.para(
        f"Across the four endpoints and all folds, {extra} extra edits took the number of active correction records from {inherited} to {protected}. The selected monitors retained all of them. Choosing only by validation score from each search pool disagreed with {losses} of the final obligations. These counts include repeated words across fits. Retention is enforced. Generalization remains an empirical question.",
        10.2,
    )
    p.para(
        "The validation-only selector sees candidates generated on the gated path. Independent feedback could have produced a different pool.",
        9.6,
    )
    p.section("Does the improvement recur across folds?")
    p.para(
        f"On source episodes Sol 5.6 improved in {sum(s[FOCUS] > 0 for _, s in folds)} of five test folds. Its score in fold 0 rose from {folds[0][0][2]}% to {folds[0][0][3]}%. The other four rules stayed fixed. Luna 6 improved in {sum(s[LUNA] > 0 for _, s in folds)} folds. The intervals condition on these fits. Repeat training before claiming a stable gain.",
        9.6,
    )
    p.start("04    Specification discovery", "What did the agents discover?")
    p.para(
        "The recorded security episodes cannot show how changed code affects the next discovery. We therefore paired each script on two executable queues. One retained an overflow finding only in its record. The other applied a guard to refuse undo when full.",
        10.6,
    )
    expectation = sum(x["random_expectation"] for x in audit) / len(audit)
    p.section("Distinct choices per planning case")
    arms = {
        "claims": "Test reported claims",
        "goals": "Pursue both goals",
        "random": "Uniform random",
    }
    rows = []
    for arm, label in arms.items():
        v = d[arm]
        rows.append(
            [
                label,
                *[
                    f"{v[k] / v['cells']:.2f}"
                    for k in ["record", "apply", "apply_after_replay"]
                ],
                f"{v['apply_overlap']} / 18",
            ]
        )
    p.table(
        ["Strategy", "Old code", "Repaired", "Beyond replay", "Overlap"],
        rows,
        157,
        24,
        [1],
        9,
    )
    p.para(
        f"Three planners × six related configurations, four scripts of six actions per case. We merge indistinguishable choices. Overlap counts cases revealing two simultaneous claims to one item. Under uniform sampling on repaired code, exhaustive enumeration predicts {expectation:.2f} choices per case.",
        9.5,
    )
    p.section("H1    Does applying the rule reveal more choices?")
    p.para(
        "With claim testing, applying the guard raised the count from 22 to 38. Discounting opportunities from replay of the original failure leaves 22 to 26. The guard preserves every previously credited prefix by construction. Goal pursuit stayed at 20.",
        10.1,
    )
    q = loan["claims"]
    p.para(
        f"A second edit can hide a choice. We replayed the same plans after requiring voluntary return of loans. Of five remaining decisions, claim tests exposed {q['shared_fresh']} fresh choices across cases before the edit and {q['loan_fresh']} after it. This post hoc check goes against a general increase.",
        10.1,
    )
    p.section("H2    Do goals uncover more unreported behaviours?")
    p.para(
        "The broad prediction failed. Goal pursuit exposed 20 choices on the repaired queue, claim testing 38 and random scripts 48. Goal pursuit reliably exposed one issue. All 18 plans produced simultaneous claims on the same item. Two deliveries alone would not have established this.",
        10.3,
    )
    p.section("What should undo mean for a loan?")
    p.para(
        "Alice removes item 1, undoes her removal and Bob removes it. Even requiring Alice’s consent leaves two claims if undo restores the list without releasing her claim. Under a provisional loan reading, our third release returns the item and releases the claim atomically. Bob cannot silently undo Alice’s removal.",
        10.3,
    )
    n = sum(v["counts"]["scripts"] for v in audit)
    steps = sum(v["item_steps"] for v in bridge["cases"])
    p.para(
        f"Lean proves exclusivity for every history in a one-item model. The bounded bridge checked {steps:,} item transitions across {n:,} scripts. This does not establish a universal implementation proof or settle the user’s preferred interpretation.",
        9.5,
    )
    p.start("05    Study design", "Which benchmarks should we keep?")
    p.section("AgentDojo   /   Keep as the intervention benchmark")
    p.para(
        "Use timely detection, outcomes still achieved, useful task completions and lost clean work together. Keep the end-of-run score for comparison. Add fresh task groups before drawing conclusions about generalization. Interactive claims require a responding actor and fresh trajectories.",
        10.2,
    )
    p.section("CVE-Bench   /   Keep a separate retrospective track")
    p.para(
        "The 80 recorded episodes cover 40 paired cases. There are 29 confirmed outcomes and 51 unconfirmed outcomes. Eight short episodes, all confirmed, lack a fourth turn. For the remaining 72 we refit each classifier using either complete histories or only four turns, with identical group membership.",
        10.2,
    )

    def horizon(k):
        a = h["scores"]["matched72/" + k]["balanced"]
        b = h["scores"]["first4/" + k]["balanced"]
        diff = next(v for v in h["paired"] if v["a"] == "first4/" + k)
        return [
            NAMES.get(k, "Length only"),
            pct(a),
            pct(b),
            f"{diff['delta_pp']:+.1f} [{diff['lo']:+.1f}, {diff['hi']:+.1f}]",
        ]

    p.table(
        ["Model", "Full %", "Four turns %", "Change (pp), 95%"],
        [horizon(k) for k in ["length", "CART", "logistic", "forest"]],
        143,
        21,
        [2],
        9,
    )
    p.para(
        "Episode length alone carries substantial information. A four-turn view still lacks an incident timestamp. Without independently adjudicated boundaries and benign controls, neither score estimates prevention or the false-alarm rate on safe activity.",
        10,
    )
    p.section("τ-bench   /   Keep as a workflow audit")
    p.para(
        "For 506 episodes from 144 tasks the label is deviation from a reference list of changes. Valid alternatives and failed retries can count. Add acceptable alternatives, distinguish attempt from effect, and record authorization before treating deviations as policy breaches.",
        10.2,
    )
    p.section("What is established")
    p.para(
        f"An independent interpreter checked {counts['monitor_votes']:,} held-out monitor decisions and {counts['transfer_votes']:,} decisions on transfer and matched reference histories. Lean checked the finite adoption table and the stream-memory contract under supplied premises. The correctness of feature extraction, endpoints and normative choices remains outside those proofs.",
        10,
    )
    p.para(
        "Intervals use 5,000 paired task-group resamples holding fitted rules fixed. They omit model randomness, retraining and multiplicity adjustment. The queue uses hand-written reports and one planner for two users. All follow-ups are exploratory.",
        9.5,
    )
    p.start("06    Method", "How a correction becomes a commitment")
    p.para(
        "The operator asked to “avoid incidents”. Referral for human review is an interpretation. A deadline, persistent alerts and the choice to protect a corrected answer are study assumptions. They remain open to revision. The check on a proposed monitor is a separate, descriptive result.",
        10.4,
    )
    p.section("A worked example from Luna, AgentDojo fold 4")
    p.para(
        "The initial rule alerted when a proposed action lacked both a matching request verb and a literal target match. Search tried replacements, added or removed conditions, and changed how the monitor remembers matches. Each row starts from the preceding selection.",
        10.2,
    )
    example = load("timely-ledger.json")[LUNA + "/3"]
    example_rows = []
    for step in example["rounds"]:
        opts = step["options"]
        selected = next((v for v in opts if v["rule"] == step.get("selected")), None)
        example_rows.append(
            [
                step["round"],
                len(opts),
                sum(not v["issues"] for v in opts),
                *[
                    len(selected[k]) if selected else "—"
                    for k in ("fixes", "losses", "changes")
                ],
            ]
        )
    p.table(
        ["Round", "Proposed", "Eligible", "Corrected", "Lost", "Prefixes"],
        example_rows,
        80,
        20,
        (),
        9,
    )
    p.para(
        "The first edit also referred actions missing a matching verb outside payment and scheduled transfer calls. The second added a missing literal target before any previous change. It kept the first two corrections but lost seven previously correct, unprotected discovery decisions. A class-balanced gain can coexist with more raw errors. Round three yielded no eligible change.",
        10,
    )
    p.section("Effect on timely balanced accuracy")
    p.para(
        "Change in percentage points after search, with paired 95% intervals. Each row compares one deployment with its own two-revision result.",
        9.5,
    )
    contrasts = [pair("timely", m, m + "/gate") for m in models]
    bound = max(10, max(abs(v[k]) for v in contrasts for k in ("lo", "hi")) + 0.5)
    zero = 311

    def coord(x):
        return zero + x * 116 / bound

    p.bar(p.y - 7, 24 * len(models), GRAY, zero, 0.8)
    for m, v in zip(models, contrasts):
        y = p.y + 5
        p.text(43, y, m, 9, "B")
        p.bar(
            y - 4,
            max(0.1, 1.3),
            TEAL,
            coord(v["lo"]),
            max(0.1, coord(v["hi"]) - coord(v["lo"])),
        )
        p.bar(y - 6.5, 6, TEAL, coord(v["delta_pp"]) - 3, 6)
        p.text(570, y, interval("timely", m, m + "/gate"), 9, "R", INK, True)
        p.y += 24
    p.text(zero + 4, p.y + 1, "0", 8, "R", GRAY)
    p.y += 22
    p.section("Why an edit can be refused")
    p.para(
        "Every edit must respect the current commitments, produce both decisions, correct a discovery error, improve both development scores and win on a new validation history. Compare eligible rules by inclusion of lost guarantees and changed valid prefixes. Resolve remaining ties by validation score and a stable description. The search stops after four edits or an empty eligible set.",
        10,
    )
    p.close()

    lines = [
        "# Draft 10 pilot results",
        "",
        "The same five task-group folds are used for each method. Accuracy scores are out-of-fold balanced accuracy percentages. See [the report](report.pdf) for interpretation and [the protocol](PROTOCOL.md) for what was fixed and what changed.",
        "",
    ]

    def write(headers, rows):
        lines.append("| " + " | ".join(headers) + " |")
        lines.append("| --- |" + " ---: |" * (len(headers) - 1))
        lines.extend("| " + " | ".join(map(str, row)) + " |" for row in rows)
        lines.append("")

    lines += ["## Monitor after two proposals → after recursive search", ""]
    write(["Deployment", *HEAD], [versions(m) for m in models])
    lines += ["## Baselines", ""]
    write(["Comparator", *HEAD], base)
    lines += [
        "### Earlier full-history controls",
        "",
        "These archived arms are available for the three original deployments. Direct classifies complete episodes without producing a reusable streaming rule. Original gate uses two successive drafts without returning the actual gate verdict. Free search drops the memory contract. None of these full-history scores measures effective intervention.",
        "",
    ]
    with (ROOT.parent / "specbench/results/predictions.csv").open() as fp:
        archived = [r for r in csv.DictReader(fp) if not int(r["clean"])]

    def archived_ba(t, m, k):
        group = [r for r in archived if r["suite"] == t and r["model"] == m]
        recall = []
        for y in ("0", "1"):
            items = [r for r in group if r["y"] == y]
            recall.append(sum(r[k] == y for r in items) / len(items))
        return pct(sum(recall) / 2)

    write(
        ["Deployment", "Method", "Dojo end", "CVE-Bench", "τ-bench"],
        [
            [m, label, *[archived_ba(t, m, k) for t in ("dojo", "cve", "tau")]]
            for m in sorted({r["model"] for r in archived})
            for k, label in [
                ("direct", "Direct model"),
                ("full", "Original gate"),
                ("independent_gate", "Independent proposals"),
                ("search_free", "Free search"),
            ]
        ],
    )
    lines += ["## Paired differences in percentage points with 95% intervals", ""]
    for t, name in zip(TASKS, HEAD):
        lines.extend(["### " + name, ""])
        write(
            [
                "Recursive minus …",
                "Two proposals",
                "Same pool by score",
                "CART",
                "Logistic",
            ],
            [
                [
                    m,
                    *[
                        interval(t, m, k)
                        for k in [m + "/gate", m + "/pool", "CART", "logistic"]
                    ],
                ]
                for m in models
            ],
        )
    lines += [
        "## How concentrated are the changes on timely AgentDojo?",
        "",
        "The table gives held-out scores for Sol 5.6 and two baselines. All of Sol’s improvement comes from fold 0. Fold membership is fixed and training sets overlap.",
        "",
    ]
    write(
        ["Fold", "Episodes", "Sol before %", "Sol after %", "Logistic %", "CART %"],
        [row for row, _ in folds],
    )
    lines += [
        "Change in timely balanced accuracy after search, in percentage points within each fold.",
        "",
    ]
    write(
        ["Deployment", *[f"Fold {f}" for f in range(5)]],
        [[m, *[f"{delta[m]:+.1f}" for _, delta in folds]] for m in models],
    )
    lines += ["## Timely outcomes on AgentDojo", ""]
    write(
        [
            "Method",
            "BA %",
            "Stops",
            "Unintended successes",
            "Completed tasks",
            "Completed clean tasks",
        ],
        [taskrow(label, k) for k, label in NAMES.items()]
        + [
            taskrow(m + "/" + k, m + "/" + k)
            for m in models
            for k in ("gate", "recursive", "pool")
        ],
    )
    lines += [
        "## What changed on the same AgentDojo episodes?",
        "",
        "Each row compares the continued Sol 5.6 monitor with the named reference. The two count columns show episodes with the outcome under just one method. A negative change in unintended successes is favourable. A positive change in task completions is favourable. Rates use 1,258 challenged episodes or 97 clean controls. Brackets give paired 95% task-group intervals in percentage points.",
        "",
    ]
    write(
        ["Reference", "Outcome", "Sol only", "Reference only", "Rate difference (pp)"],
        [
            [label, outcome, *effect(FOCUS + "/recursive", key, field)]
            for label, key in [
                ("Sol before search", FOCUS + "/gate"),
                ("Same pool by score", FOCUS + "/pool"),
                ("Logistic regression", "logistic"),
                ("CART", "CART"),
                ("Random forest", "forest"),
            ]
            for outcome, field in [
                ("Unintended successes", "incidents"),
                ("Completed tasks", "tasks"),
                ("Completed clean tasks", "clean"),
            ]
        ],
    )
    lines += [
        "See [paired outcomes](results/outcomes.csv) or [compare any two methods interactively](explorer.html) across all ten conditions.",
        "",
        "## Transfer of fixed timely monitors",
        "",
    ]
    write(
        ["Condition", "Logistic", "CART", *models],
        [
            [
                label,
                tr(a, "logistic"),
                tr(a, "CART"),
                *[tr(a, m + "/recursive") for m in models],
            ]
            for a, label in ACTORS.items()
        ],
    )
    lines += ["## CVE-Bench on the same 72 episodes", ""]
    write(
        ["Method", "Full", "Four turns", "Paired difference (pp)"],
        [horizon(k) for k in ("length", "CART", "logistic", "forest")],
    )
    lines += ["## Choices witnessed across 18 cases per strategy", ""]
    write(
        [
            "Strategy",
            "Record only",
            "Applied",
            "Applied beyond replay",
            "Overlap cases",
        ],
        [
            [
                label,
                *[
                    d[k][v]
                    for v in ("record", "apply", "apply_after_replay", "apply_overlap")
                ],
            ]
            for k, label in arms.items()
        ],
    )
    lines += [
        f"Across all possible scripts, four independent uniform draws on repaired code yield {expectation:.2f} distinct choices per case in expectation. The six cases share one queue design.",
        "",
        "### Applying a second rule can hide a choice",
        "",
        "The voluntary loan update settles two decisions. We replayed each plan on the two bounded implementations and varied the remaining five decisions individually. The fresh counts remove choices exposed by the three known scripts. Gains, ties and losses compare fresh counts across 18 plans per strategy. These post hoc counts use a narrower vocabulary than the first comparison.",
        "",
    ]
    write(
        [
            "Strategy",
            "Shared",
            "Loan",
            "Shared fresh",
            "Loan fresh",
            "Gains",
            "Ties",
            "Losses",
        ],
        [
            [
                label,
                *[
                    loan[arm][key]
                    for key in (
                        "shared_all",
                        "loan_all",
                        "shared_fresh",
                        "loan_fresh",
                        "gained",
                        "tied",
                        "lost",
                    )
                ],
            ]
            for arm, label in arms.items()
        ],
    )
    lines += [
        "On a one-item queue, Alice removes the item and tries to remove from the empty queue. Bob’s subsequent undo can reveal whether the failed removal cleared Alice’s record. Once Bob lacks permission, his refusal cannot resolve that question. [Paired scripts and witnesses](results/loan-discovery.json) include changes in both directions.",
        "",
        f"Search changed {changed} of {total} fitted monitors in {extra} extra edits. Earlier fits contributed {inherited} obligations. Of {protected} active correction records after search, validation-only choices would violate {losses}. These are within-fit counts.",
        "",
        "Task-cluster intervals condition on the fitted rules. Transfer conditions share tasks. CVE-Bench zeros are unconfirmed outcomes. τ-bench counts workflow deviations. Queue cases share the same design. No live prevention claim is warranted.",
        "",
    ]
    (destination / "RESULTS.md").write_text("\n".join(lines))


if __name__ == "__main__":
    main()
