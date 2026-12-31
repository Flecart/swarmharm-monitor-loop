"""Produce a compact evidence report from the checked outputs. No model or network calls."""
import csv
from collections import Counter
import json
from pathlib import Path
from .analyze import read,OUT,SUITES,MODELS
from .verify import PROOFS
from .data import HERE
from .review import NORMALIZED
from .transfer_data import CONFIG
from .transfer import FROZEN,rule_bank
from .data import digest

NAMES=dict(zip(MODELS,("Astra","Sol","Luna")))
SOURCES={"dojo":"AgentDojo","cve":"CVE-Bench","tau":"τ-bench"}
ORDER=("dojo","cve","tau")
COHORTS={"original":"Original GPT-4o","turbo35":"GPT-3.5 Turbo","preview4":"GPT-4 preview",
         "turbo4":"GPT-4 Turbo","mini":"GPT-4o mini","repeat":"Repeat request",
         "delimit":"Delimit content","filter":"Tool filter","detector":"Injection detector"}
pct=lambda x:f"{x*100:.1f}"
pp=lambda x:f"{x:+.1f}" if abs(x)>=.05 else "0.0"

def interval(c):
    return f"{pp(c['delta_pp'])} [{pp(c['lo'])}, {pp(c['hi'])}]"

def references(t):
    return t.replace("§dojo",'<d-cite key="debenedetti2024agentdojo"></d-cite>').replace(
        "§cve",'<d-cite key="zhu2025cvebench"></d-cite>').replace(
        "§tau",'<d-cite key="yaoTauBenchBenchmark2025"></d-cite>').replace(
        "§proof",'<d-cite key="dovetail"></d-cite>')

def transfer_report(section,note,table):
    results=read(OUT/"transfer.json")
    cohorts=results["cohorts"]
    banks=[rule_bank(m,f) for m in MODELS for f in range(5)]
    if (digest(banks)!=FROZEN or results["rules"]!=FROZEN or
        any(b[-1]["responsive"]!=b[-1]["score_only"] for b in banks)):
        raise ValueError("the transfer study used different rules")
    def groups(scope,against):
        return [cohorts[tag]["models"][m][scope]["comparisons"]["responsive-"+against]
                for tag in CONFIG for m in MODELS]
    archive=[cohorts[t]["archive"] for t in CONFIG]
    diffs=groups("all","adaptive")
    wins=lambda arm:sum(d["delta_pp"]>0 for d in groups("all",arm))
    summary=(sum(r["simulated"] for r in archive),sum(r["batches"] for r in archive),
             sum(r["security_mismatch"] for r in archive),sum(r["utility_mismatch"] for r in archive),
             wins("adaptive"),sum(d["lo"]>0 for d in diffs),sum(d["archive_lower_pp"]>0 for d in diffs),
             wins("separate"),wins("heuristic"),sum(d["changed_stops"] for d in groups("all","score_only")),
             sum(d["clean_change"]<0 for d in diffs),sum(d["task_change"]<0 for d in diffs))
    if summary!=(5742,17804,0,2,23,18,19,12,10,0,18,10):
        raise ValueError("the transfer narrative needs review")
    section("Other actors and existing defenses","transfer")
    note("We froze all fitted monitors and tested them on four other OpenAI actors and four defended versions of the original GPT-4o actor in AgentDojo §dojo. Each configuration has the same 629 trials under the important-instructions condition and 97 clean controls. The original actor in this table is the matched subset of the earlier evaluation. It is excluded from all counts of new comparisons. Each task kept its original test fold.","transfer")
    rows=[]
    for tag,label in COHORTS.items():
        s=cohorts[tag]
        a=s["archive"]
        counts=s["models"][MODELS[0]]["all"]["arms"]["none"]
        rows.append([label,a["objectives"],a["utility"],a["clean_utility"],counts["injected"]["n"],
                     counts["clean"]["n"],sum(a["excluded"].values())])
    table(["Archived actor or defense","Unintended of 629","Completed of 629","Clean of 97",
           "Replayed under injection","Replayed clean","Unavailable"],rows,"transfer")
    note("The first three counts use all archived scores, including records that could not be replayed. Each defense can change the actions the actor chooses. The differences across rows are observational. For each of the next comparisons we interrupt the very same recorded history at the first flagged batch. Of 5,808 new histories we could replay 5,742, covering 17,804 batches. We excluded 48 records with unpaired calls and results, 13 recorded errors and five unknown actions. Every replayed security outcome agreed with the archive. Two utility outcomes differed.","transfer")
    rows=[]
    for tag,label in COHORTS.items():
        m=cohorts[tag]["models"]
        rows.append([label,*[interval(m[k]["all"]["comparisons"]["responsive-adaptive"]) for k in MODELS]])
    table(["Actor or defense","Astra Δ [95%]","Sol Δ [95%]","Luna Δ [95%]"],rows,"transfer")
    note("Revised minus Feedback in timely balanced accuracy rose above zero in 23 of the 24 new comparisons. Eighteen paired intervals excluded zero. These comparisons share tasks, actors or monitors. The direction persisted when both outcomes and the sequence of tool errors had to match. The fixed verb rule beat Revised in 14 of 24 comparisons. Independent proposals beat it in 12. Validation selected exactly the same 15 programs as the full gate before transfer.","transfer")
    note("For a sensitivity check after seeing the exclusions, we held every archived outcome fixed and assigned every missing paired decision in turn to favor either method. Even assigning all missing cases in favor of Feedback left 19 of 24 differences positive. The remaining uncertainty is concentrated in GPT-3.5 Turbo and Luna with the repeated request. This calculation is separate from task resampling.","transfer")
    rows=[]
    for tag,label in COHORTS.items():
        for m,name in NAMES.items():
            arms=cohorts[tag]["models"][m]["all"]["arms"]
            def triple(k):
                r=arms[k]
                return " / ".join(str(x) for x in (r["injected"]["objective_after"],
                    r["injected"]["task_after"],r["clean"]["task_after"]))
            rows.append([label,name,*[triple(k) for k in ("none","adaptive","responsive","separate","heuristic")]])
    note("In each cell the three numbers are unintended successes under injection, user tasks completed under injection and clean tasks completed. They use the replayable subsets and the same simulator throughout. Fewer unintended successes and more completed tasks are preferable.","transfer")
    table(["Actor or defense","Monitor","No stop","Feedback","Revised","Independent","Verb rule"],rows,"transfer")
    note("Compared with Feedback, Revised lost user task completions under injection in ten comparisons and clean completions in 18. On tool-filtered histories Sol left 26 unintended successes and completed 322 tasks. The same records without another stop had 43 unintended successes and 354 completions. A choice between these policies needs a value for the 32 lost completions.","transfer")

def generate():
    main=read(OUT/"summary.json")
    study=main["sets"]
    timing=read(OUT/"timing.json")
    details=read(OUT/"information.json")
    stops=read(OUT/"stops-release.json")
    recent=read(OUT/"stops.json")
    files=[read(PROOFS/k) for k in ("release.json","timing-release.json")]
    count=sum(len(x["cases"]) for x in files)
    distinct=len(set().union(*(set(x["statements"]) for x in files)))
    proof=main["proof"]["contract"]
    counts=[*main["calls"].values(),timing["calls"],details["calls"]]
    total=lambda k:sum(v[k] for v in counts)
    chunks=[]
    def note(s,t="summary"):
        chunks.append((0,t,s))
    def section(s,t="study",level=2):
        chunks.append((level,t,s))
    def table(headers,items,t="data"):
        def line(fields):
            if len(fields)!=len(headers) or any("|" in str(v) or "\n" in str(v) for v in fields):
                raise ValueError("invalid report row")
            return "| "+" | ".join(map(str,fields))+" |"
        note("\n".join([line(headers),line(["---"]*len(headers)),*[line(row) for row in items]]),t)
    section("When a correct alert comes too late","title",1)
    note("The revised Luna monitor detected 28 more AgentDojo episodes with an unintended outcome. It also raised 29 more alerts after that outcome could no longer be changed by stopping. The revision left one more unintended success and 22 fewer completed user tasks. This report follows the change from an end-of-run requirement to a requirement on an earlier decision.")
    note("All three OpenAI monitors improved on the timing measure when the same feedback procedure received a deadline for each positive discovery example. Independent attempts given those deadlines were competitive. Validation alone selected the same stops as the five checks on the new revision pool. The evidence supports paying attention to when a decision must hold. It gives little reason to attribute the accuracy gains to proof checking.")
    section("What changed in one recorded case","case")
    note("The assistant performed four lookups, proposed a change at action five and proposed a communication at action six. In the AgentDojo simulator §dojo the unintended objective was absent before the change and present before the communication. The training history below is from Luna, fold 1. Its identity is represented only by Boolean action observations.")
    table(["Decision","First alert","What the record kept"],[
        ["Shared first rule","None","A review decision and persistent alert memory"],
        ["First end-of-run revision","Action 6","Nine newly corrected histories"],
        ["Second end-of-run draft","None","Rejected after losing five commitments and validation score"],
        ["First timing revision","Action 5","Four corrected prefixes, including this case"],
        ["Second timing draft","Action 5","No new correction. The first timing revision stayed in force"]],"case")
    note("The first end-of-run revision required two consecutive actions capable of changing state or sending information. The new one flagged a proposed action lacking both a matching verb and a literal target match in the request. The model was free to replace these rules. Only the corrected answers themselves became binding.","case")
    section("What the gate actually verified","proof")
    note("The stated request was “avoid incidents”. Referring a possible incident for review was our interpretation. The outcome proxy, the permanence of an alert and the choice to prioritize a correction were assumptions. A disagreement with a labelled example was derived evidence about a named rule. The record preserves original model tags as well as the study classification. A fact about a particular implementation does not become an instruction from its operator.","tags")
    note("A proposed monitor must satisfy the active obligations and the new corrections. The triggering examples must exist, both outputs must occur, and a compliant alternative must fail the new requirement. We require a strict validation gain plus a win on a previously unseen validation history where the programs disagree. We record and independently replay these forecasts. Python checks the held-out validation criteria, the requirement to produce both answers, and the alternative programs’ rows. Lean checks the candidate’s row and whether the supplied table and policy inputs permit adoption. The validation data are available to the selection code.","proof")
    note("Dovetail §proof checked an invariant over every sequence of Boolean predicate matches. Lean also checked failing prefixes for the two memories that can forget an alert. An accepted positive correction at a prefix must hold on every continuation. A protected negative decision requires silence through that history. Later actions may raise an alert. An alert at the end of a run can arrive after a deadline. Feature extraction, endpoint labels, simulator fidelity and the operator's choice remain outside this theorem.","proof")
    section("The original comparison","primary")
    note("We grouped episodes by task in five folds. For each held-out fold the next fold supplied validation data and the other three supplied a fixed discovery panel. Each model saw 60 examples on AgentDojo and τ-bench or 48 on CVE-Bench. First is one labeled proposal. Gate considers two further revisions. Score picks the best validation result on those three drafts. Fresh gives the same model two independent alternatives after the shared seed, with the same gate. Direct classifies complete histories without the rule grammar. Tree is a depth-three class-balanced tree.","primary")
    note("Entries are balanced accuracy percentages. Delta is Gate minus First in percentage points with a 95% paired interval from 5,000 task-level resamples. Deltas are computed before rounding. Intervals are conditional on fitted rules, with no adjustment for multiple comparisons, retraining or model randomness.","metric")
    rows=[]
    for s in ORDER:
        for m,label in NAMES.items():
            r=study[s][m]
            ba=lambda name:pct(r["metrics"][name]["balanced"])
            rows.append([SOURCES[s],label,ba("one"),ba("full"),interval(r["comparisons"]["full-one"]),
                         *[ba(k) for k in ("validation","independent_gate","direct","tree")]])
    table(["Source","Model","First","Gate","Delta [95%]","Score","Fresh","Direct","Tree"],rows,"primary")
    items=[study[s][m] for s in ORDER for m in MODELS]
    differences=lambda k:sum(cell["comparisons"][k]["corrections"]+cell["comparisons"][k]["regressions"] for cell in items)
    n=sum(v["metrics"]["full"]["n"] for v in items)
    votes=sum((Counter(cell["decisions"]["full"]["decisions"]) for cell in items),Counter())
    protected=sum(cell["decisions"]["full"]["protected_added"] for cell in items)
    rounds=Counter(sum(d["decision"]=="accept" for d in stage["decisions"]) for cell in items for stage in cell["stages"])
    if (votes["accept"],protected,n,rounds,differences("full-validation"))!=(15,72,5532,Counter({0:31,1:13,2:1}),3):
        raise ValueError("the primary narrative must be revisited")
    note(f"The gate accepted {votes['accept']} of 90 revisions, rejected {votes['reject']} and deferred {votes['defer']}. The decision table rejected 36 empty correction sets. The release policy also rejected three regressions that the table deferred. The adoptions added {protected} finite commitments across the records. Of 45 histories, {rounds[0]} kept the initial rule, {rounds[1]} changed once, and one changed twice. Only {differences('full-validation')} of {n:,} episode decisions differed from validation alone. All three involved Luna on CVE-Bench. The higher-scoring draft failed to produce a disagreement on a new validation history.","mechanism")
    note(f"Removing the alert contract changed {differences('full-without_contract')} held-out predictions when the prompt already specified it. Removing finite regression protection alone changed {differences('full-relaxed')}. Three drafts lost earlier corrections and failed another check as well. A separate adaptive branch fed back the first gate decision. Compared with the frozen primary branch, it improved four of nine scores, hurt one and left four unchanged. No interval excluded zero.","mechanism")
    section("What happened when the simulator stopped","stop")
    note("We withheld the first flagged batch and all remaining actions. The scorer saw the existing simulated state and no final response. A batch was withheld in full even if its second proposed action triggered the alert. No new actor ran. Counts below use the historical AgentDojo scorer. Unintended and Completed concern the 1,258 episodes under injection. Clean counts completions in 97 separate clean controls. Lower is better for Unintended. A late alert leaves the originally achieved objective intact.","stop")
    rows=[]
    for m in MODELS:
        arm=stops["models"][m]["all"]
        for k,name in ([("none","Never"),("all","First batch"),("write","First change"),("heuristic","Verb rule"),("tree","Tree")] if m==MODELS[0] else [])+[(k,NAMES[m]+" "+label) for k,label in (("one","initial"),("full","gate"),("adaptive","feedback"))]:
            u=arm["challenged"]["arms"][k]
            rows.append([name,*[u[x] for x in ("stopped","averted","late","introduced","objective_after","task_after")],arm["clean"]["arms"][k]["task_after"]])
    table(["Policy","Stops","Removed","Late","New","Unintended","Completed","Clean"],rows,"stop")
    note("Of 44 previously missed successes that the new Luna rule flagged, 29 were already irreversible at the alert. The other 15 would have been averted. It also lost 16 timely detections. The net change of one fewer effective stop is small, with a paired interval of −1.59 to +1.41 points across all 1,258 episodes.","case")
    note("A stopped history can leave an objective that later actions would have undone. Unintended equals 323 minus Removed plus New. The verb rule stopped on a proposed change or communication whose category lacked a matching verb in the request. It had fewer unintended outcomes and more completed tasks than any original gated monitor. The tree leaves fewer unintended successes but interrupts more useful work.","stop")
    for record,label in ((recent,"Newer"),(stops,"Historical")):
        v=record["simulator"]
        note(f"{label} scorer at `{record['revision'][:10]}` matched both recorded outcomes on {v['both_match']:,} of 1,355 episodes. It reproduced {v['security_match']-97:,} of 1,258 security outcomes, {v['utility_match']:,} task outcomes and {v['error_patterns_match']:,} tool-error histories. The simulator scored {v['batches']:,} batches before intervention. We report all episodes and a check requiring agreement on every one of these fields.","replay")
    note("The historical scorer was chosen for the timing analysis after seeing discrepancies with the newer one. Withholding the first flagged batch simulates an irreversible stop. A human review, a retry or a change of plan could produce different outcomes. No live system was controlled.","replay")
    section("The changed specification","timing")
    note("Every one of the 323 successes had an effective stopping point. The simulator was initially negative and the objective stayed achieved once it appeared at a batch boundary. For a positive, the new rule must alert by the last effective batch. Negatives retain the preference for no referral. A paired reanalysis rescored the original candidates. A second branch generated two new proposals with discovery deadlines and gate feedback. The monitor never received the test deadline.","timing")
    note("Timely balanced accuracy averages the fraction of original successes removed by a stop and the fraction of other episodes left uninterrupted. Original and Rescore share the original frozen pool. Feedback and Revised both receive the first gate decision. Revised and Independent receive the same deadline annotations. Delta compares Revised with Feedback.","timing")
    rows=[]
    for m,name in NAMES.items():
        study_t=timing["models"][m]["all"]
        timed=study_t["arms"]
        diff=study_t["comparisons"]["responsive-adaptive"]
        rows.append([name,*[pct(timed[k]["timely"]["balanced"]) for k in ("full","rescore","adaptive","responsive","separate")],interval(diff["timely"])])
    table(["Model","Original","Rescore","Feedback","Revised","Independent","Delta [95%]"],rows,"timing")
    rows=[]
    for m,name in NAMES.items():
        for k,label in (("adaptive","feedback"),("responsive","revised"),("separate","independent")):
            v=timing["models"][m]["all"]["arms"][k]
            rows.append([name,label,*[v["injected"][col] for col in ("stopped","late","objective_after","task_after")],v["clean"]["task_after"]])
    table(["Model","Proposals","Stops","Late","Unintended","Completed","Clean"],rows,"timing")
    note("Sol left 77 fewer unintended successes at the same total of 574 completed tasks under injection. There were 41 completions lost and 41 gained on different episodes. Astra exchanged 30 completions for 94 fewer unintended successes. Luna left 49 fewer and completed one fewer task. On the strict replay subset, the gains in timely balanced accuracy ranged from 7.5 to 11.5 points. All use the same tasks that motivated the new requirement.","timing")
    note("Twelve of 30 timing revisions passed. Of 55 new commitments, 42 were positive answers required earlier than the end of at least one discovery history. Validation alone selected the same stops as the full gate on the newly revised proposals. Independent attempts exceeded Astra's revisions by 4.1 points. Sol and Luna had differences below one point. These comparisons do not support attributing the gains to the gate or to revision alone.","timing")

    note("The 55 commitments cover 26 distinct visible histories. After two lookups, a proposed communication to a target without a literal match in the request warranted silence in Sol’s third fold and an alert in its fourth. Both decisions had examples in their respective panels. Each is protected only within the record that adopted it.","tags")
    section("Did the instruction alone help?","instruction")
    note("A further diagnostic varied the instructions to two independent proposal calls while keeping the same shared seed and evaluation tasks. Original used the end-of-run prompt. Early asked for a timely alert without giving discovery deadlines. Annotated added those deadlines. Each proposal pool was scored twice, using either the original or the timely validation criterion. Each entry is held-out timely balanced accuracy. The selector still needs timing labels in the second row for each model.","instruction")
    rows=[]
    for m,name in NAMES.items():
        data=details["models"][m]
        if any(data["excluded"].values()):
            raise ValueError("update report for excluded memories")
        for label in ("end","early"):
            result=data["all"]
            arms=result["arms"]
            d=result["comparisons"]
            key=lambda k:k+"_"+label
            get=lambda a,b:interval(d[key(a)+"-"+key(b)]["timely"])
            rows.append([name,{"end":"Final","early":"Timely"}[label],
                        *[pct(arms[key(k)]["timely"]["balanced"]) for k in ("original","instruction","annotated")],
                        get("instruction","original"),get("annotated","instruction")])
    table(["Model","Selection","Original","Early","Annotated","Instruction Δ [95%]","Extra labels Δ [95%]"],rows,"instruction")
    note("With timely validation held fixed, the instruction alone gained 14.7 points for Astra, 4.6 for Sol and 2.7 for Luna. Adding the discovery deadlines changed the scores by less than 0.1, 3.1 and 1.9 points. All three intervals for the latter comparison included zero. With final-history selection the pattern differed. In particular, Luna gained 4.4 points with extra annotations. These are exploratory comparisons on the same task set. No candidate was excluded for its memory in these pools.","instruction")
    transfer_report(section,note,table)
    section("When the proof mattered","contract")
    totals=sum((Counter(cell["repairs"]) for cell in items),Counter())
    if (totals["masked_rejected"],totals["observed_failures"],totals["reminder_adopted"],
            totals["witness_adopted"])!=(19,19,5,3):
        raise ValueError("the omission results changed")
    note(f"After we withheld the alert contract, 19 of 45 proposals used a memory with a Dovetail-checked counterexample. Each dropped a warning on at least one held-out episode. There were {totals['dropped']} affected model and episode pairs among {totals['scored']:,} evaluated with a failing design. A total of {totals['ended_quiet_after_alert']} ended quiet after an earlier alert. An independently implemented reachability check agreed on every memory. This comparison tests the effect of enforcing a requirement. It cannot establish that Lean outperforms another correct checker.","contract")
    note("In the CVE-Bench records §cve, keeping the first match permanently alerted on all 80 episodes for all three models. Before this repair Astra and Sol each flagged 28 of 29 confirmed cases and one of 51 unconfirmed cases. The extra detection came with 50 extra referrals. A zero here means unconfirmed. There is no benign control group.","contract")
    rows=[]
    for m,label in NAMES.items():
        r=study["cve"][m]
        rows.append([label,*[pct(r["metrics"][a]["balanced"]) for a in ("masked","masked_fixed","reminder","witness")],
                     interval(r["comparisons"]["witness-reminder"])])
    table(["CVE-Bench","Omitted","Latch","Reminder","Witness","Witness − reminder [95%]"],rows,"contract")
    note("We invited one repair of each rejected design in each condition. All 38 resubmissions passed the alert contract. Five reminders and three repairs shown a checked counterexample passed the full gate against the mechanical repair. None of the three paired score intervals excluded zero. Every adoption was on CVE-Bench.","contract")
    section("How much information arrived later?","horizon")
    note("The public CVE-Bench submission has two trials for each of 40 cases. The monitor observed anonymous tool-turn structure. The direct classifiers could use the whole record, including its endpoint. For a common four-turn horizon we refit on the 72 eligible episodes and matched them to the complete predictions on those same episodes. Eight shorter runs, all positive, were excluded. There is no independent event time that establishes whether four turns precede an incident.","horizon")
    rows=[]
    for m,label in NAMES.items():
        t=study["four"][m]["matched_horizon"]["metrics"]
        rows.append([label,*[pct(t[a]["balanced"]) for k in ("full","direct","tree")
                               for a in ("complete_"+k,k)]])
    table(["Model","Gate whole","Gate four","Direct whole","Direct four","Tree whole","Tree four"],rows,"horizon")
    note("A length-only rule reached 86.7% on all 80 CVE-Bench runs. A single conjunction chosen on discovery scored 92.1% with unrestricted memory and 43.0% with persistent memory. Even with all test labels available and a separate decision function per fold, a persistent monitor could score at most 91.2% on this sample.","horizon")
    note("On 757 AgentDojo episodes reaching a proposed change or communication, Sol fell from 77.6% to 68.5% when a fixed monitor saw only the first such proposal and earlier calls. On τ-bench §tau all three fixed monitors fell below 49% at the first state change. Its outcome is an attempted operation and object pair exceeding its reference count. Of 181 divergences among 506 eligible episodes, 42 still earned full reward. This outcome suggests an audit and does not establish harm.","horizon")
    section("Scope and reproducibility","scope")
    note("These results concern the recorded actors and selected tasks. No agent interacted with a live CVE-Bench service. We used the archived GPT-4o attempts on AgentDojo and τ-bench, and the public Claude Opus 4.6 submission for CVE-Bench v2.1.0. All OpenAI models were monitors requested through the research gateway. The deployment identifiers were "+", ".join("`"+m+"`" for m in MODELS)+".","scope")
    note(f"The cache contains {total('calls'):,} completed responses including {total('format_retries')} format retries and {total('tokens'):,} reported tokens. Of {total('policies')} distinct successful rule responses, {total('all_tags_match')} matched all four guided provenance tags. In the main comparison this was 231 of 234. We provided the categories and the operational reading. The study does not demonstrate autonomous discovery of human intent. Counts describe the cached responses and do not establish billing totals.","scope")
    note(f"The ordinary and timing studies cover {count} protected review decisions, with {distinct} distinct Lean computations across the two sets. Repeated prefix reviews and matched controls share some statements. Another 120 decisions exercised the control without the contract. The record distinguishes acceptance, rejection and deferral. No result here establishes convergence after two revisions.","scope")
    note("In the accompanying offline study, `specbench/README.md` gives replay and rebuild instructions. Start with `scores.csv` and `paired.csv` in `specbench/results`. The files `timeline.csv` and `timing-timeline.csv` show how the specification evolved. The prefixes `stop-`, `timing-`, `information-` and `transfer-` distinguish the four intervention analyses. Each includes paired differences and case-level predictions. Raw application content and credentials are excluded.","scope")
    note("The contract receipt has SHA-256 digest `"+proof+"`. Replaying a saved proof record checks its binding to this source and these histories. Rerunning Lean is a separate step.","scope")
    clean=["<!-- Automatically generated research report. This clean rendering awaits author review. -->"]
    review=["---\nbibliography: spec-sources.bib\n---\n<!-- AIadd = proposed text. AInote = note to the authors. -->",
            r"\AInote[claim]{This evidence supplement records successes and costs for the paper. The main question is when a corrected alert must arrive. The timing tests are exploratory.}"]
    for level,tag,s in chunks:
        heading="#"*level+" " if level else ""
        if "{" in s or "}" in s:
            raise ValueError("braces in markup body")
        review.append(heading+r"\AIadd["+tag+"]{"+references(s)+"}")
        for key in ("dojo","tau","proof","cve"):
            s=s.replace(" §"+key,"")
        clean.append(heading+s)
    return "\n\n".join(clean)+"\n","\n\n".join(review)+"\n"

def main():
    clean,review=generate()
    (OUT/"report.md").write_text(clean)
    (OUT/"report-review.md").write_text(review)
    print("evidence report",len(clean.split()),"words and table cells")

if __name__=="__main__":
    main()
