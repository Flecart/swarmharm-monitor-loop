# Can a model find the premise that two legal readings share?

**Italian municipal property tax · 31 December 2026 · pilot 1**

Two owners marry. Each still lives in the same home as before. Why should one of their homes lose its tax exemption?

That question motivates a test of automatic specification discovery. We ask whether an agent can find the comparison, identify the clause responsible, and keep the issue open until the available sources justify a change.

**Evidence boundary.** AI prepared this retrospective illustration. It has no human legal review. We supply the interpretations, the comparison and the rulings by hand. We test the existing finite gate and a new check on the source of a change. We do not run a language model, Catala or the Dovetail model checker. This is a historical research exercise and cannot determine anyone's tax liability.

## Agreement can hide the question

We reconstruct the issue in article 13(2) of decree-law 201/2011 for the 2015–18 tax years. Each person exclusively owns a separate ordinary dwelling, habitually lives there for genuine reasons, and is registered there. They continue to live apart after marriage. We exclude special regimes. These paired cases are constructed by hand to isolate the effect of marriage. We make no finding about the actual taxpayers.

| Two separate homes | Ministry reading | Restrictive court reading | After judgment 209 |
|---|---:|---:|---:|
| Unmarried, either location | 2 | 2 | 2 |
| Married, different municipalities | 2 | 0 | 2 |
| Married, same municipality | 1 | 1 | 2 |

The numbers count homes that qualify for principal-residence treatment. We apply two historical readings to the same facts. We use the [Court's account in judgment 209/2022, §§5.1–5.3](https://www.cortecostituzionale.it/scheda-pronuncia/2022/209) for both, including the 2012 Ministry guidance. The guidance and court decisions have different authority. We omit an intermediate reading and later statutory variants from this comparison.

Comparing the two older readings finds the disagreement across municipalities. In the same municipality, both give the same answer. Changing only marital status exposes a shared drop from two homes to one. The drop is a question for legal review. By itself it establishes neither a logical contradiction nor unconstitutional treatment.

The [Naples referral, §§V.3.c and V.4](https://www.gazzettaufficiale.it/atto/vediMenuHTML?atto.codiceRedazionale=22C00008&atto.dataPubblicazioneGazzetta=2022-01-26&tipoSerie=corte_costituzionale&tipoVigenza=originario) already identifies the disadvantage to married couples. Its requested remedy extends relief across municipal boundaries. In [order 94/2022](https://www.cortecostituzionale.it/scheda-pronuncia/2022/94), the Constitutional Court asks why one benefit would suffice and questions the preceding definition of the principal home. [Judgment 209/2022, operative points 1–2 and §§13.1–14](https://www.cortecostituzionale.it/scheda-pronuncia/2022/209) removes the family condition and the local ceiling. Genuine habitual residence and registration still matter. A holiday home gains no exemption through this holding.

## Passing every example can still give the wrong amendment

We vary two parts of the restrictive reading. The general definition can require the family to live together or look at each holder individually. A special clause can be absent, allow one home locally, allow one home in either location, or expressly grant both qualifying homes in either location. The last option is an invented control.

Three of these eight combinations pass our comparison. The cheapest passing edit, counting one change per field, keeps the family condition and invents the two-home exception. The Court's operative text changes both fields. Lean proves that every scorer using only the six modeled answers must tie these two edits. This result depends on the chosen grammar. Other inputs or a different grammar could separate them.

The generic gate correctly defers a strict addition that conflicts with the old ceiling. Once we release the ceiling, the gate accepts an explicitly supplied structural principle with the required exclusions and a second test. Its contract trusts that premise. In the legal pilot we also check which issue a source addresses, what it decides, and which edit we are attributing to it. Only a matching source, an admissible withdrawal and a successful second test together permit adoption here. We explicitly encode the source policy. Lean checks its consequences.

## Three reasons to withhold a conclusion

* **An unresolved interpretation.** Preserve the competing answers and their reasons. The order raises a constitutional issue. It does not settle it. Agreement between models also cannot establish that an issue is settled.
* **An unresolved fact.** Suppose one home qualifies and the other holder is registered, but habitual residence is unknown. The individual rule permits totals of one or two across completions. A fact finder must establish occupation. The program does not decide the burden of proof.
* **A comparison that needs justification.** For unlet buildings held for sale by their builder, the full IMU exemption differed in 2012 and 2014. The Court rejects the challenge based on that difference over time in [judgment 49/2025, §§3–4.3](https://www.cortecostituzionale.it/scheda-pronuncia/2025/49). This is a control against treating every unequal output as a defect.

**Transfer also has limits.** The earlier property tax, ICI, receives a separate decision in [judgment 112/2025, §§6 and 14](https://www.cortecostituzionale.it/scheda-pronuncia/2025/112). There, registration supplies a rebuttable presumption of habitual residence. Copying IMU's two required conditions would miss that distinction. We model only the comparison once occupation is established. The evidence sequence in the replay is separate from the tax year. We do not model retroactivity, final assessments or refunds.

## A test of discovery needs an unseen question

A [separate prospective exercise](prospective.md) uses [referral 138/2026](https://www.cortecostituzionale.it/scheda-ordinanza/2026/138). The docket lists a hearing on 27 January 2027. That exercise tests whether a model can distinguish an open proceeding from earlier holdings on specific grounds.

A useful baseline can already execute rules and exceptions in [Catala](https://book.catala-lang.org/en/4-1-general.html). Prior work [generates paired tax tests](https://www.rohandas.net/resources/papers/2023-nllp-cot-tax.pdf), [finds disagreements between legal formalizations](https://aclanthology.org/2026.emnlp-main.2011/) and [models changes in legal rules](https://deon2008.uni.lu/Governatori_Rotolo.pdf). The hypothesis here concerns the combination of discovering shared premises, deferring unresolved issues, and tracing exactly which conclusions a later ruling changes.

1. **Discovery.** Give the model only `discovery_input.json`. It is an Italian paraphrase based on the [2012 text, printed pp. 64–65](https://www.gazzettaufficiale.it/eli/gu/2012/04/28/99/so/85/sg/pdf#page=68) and the [2013 amendment, article 1(707)(b)](https://www.gazzettaufficiale.it/atto/serie_generale/caricaArticolo?art.codiceRedazionale=13G00191&art.dataPubblicazioneGazzetta=2013-12-27&art.flagTipoArticolo=0&art.idArticolo=1&art.idGruppo=0&art.idSottoArticolo=1&art.idSottoArticolo1=10&art.progressivo=8&art.versione=1). Freeze its top two issues, supporting facts, premises and uncertainties before revealing the referral. Keep this directory and external search out of the model's context.
2. **Remedy.** Reveal the referral. Test whether the agent can explain why its proposed remedy leaves a disparity. Reveal order 94 and check that the question stays open. Reveal judgment 209 and measure whether the agent revises the right clauses while preserving the individual requirements.
3. **Controls.** Include rejected challenges, decisions on adjacent provisions, incomplete facts and questions that lawyers still regard as open. For a larger test, draw separate case families from [Court open data](https://dati.cortecostituzionale.it/Scarica_i_dati/Scarica_i_dati). Use prospective cases and disguised variants to check memorization. This famous example can illustrate the protocol only.

Compare a single legal answer, independent formalizations with disagreement search, a search over paired cases, and the full loop with and without the source check. Keep sources, model and total inference budget fixed. Ask independent Italian tax lawyers, blinded to method, to judge which issues are defensible. Report useful findings among the first two candidates, unsupported definitive answers, unnecessary deferrals, and unintended changes to unaffected cases. Score referrals and judgments separately. A later ruling establishes what changed. Other arguments may also have been defensible earlier.

## Reproduction

Use Python 3.12 and Lean 4.34.1. The ZIP includes the five original `revision/` files needed for this replay. On this shared host run any Lean check through the existing process limiter, one at a time.

```sh
python3 -IB tests.py
python3 -IB replay.py
python3 /home/angelo/dovetail-demo/scripts/resource_limited_run.py -- python3 -IB replay.py --lean --out verified
python3 /home/angelo/dovetail-demo/scripts/resource_limited_run.py -- python3 -IB tests.py --lean-negative
```

On another machine with that toolchain, the portable commands are `python3 -IB replay.py --lean --out verified` and `python3 -IB tests.py --lean-negative`. Use a fresh output directory. The negative test deliberately labels the order as a ruling in the Python report and checks that Lean refuses the resulting certificate.

* `evidence/results.json` records the texts, tags, alternatives, decisions and successive states. The tags distinguish quoted words, our interpretations, our assumptions and conclusions derived from them. Here the supplied text is the Court's quotation of earlier and revised wording. The replay has access to the outcome.
* `evidence/Review.lean` is the standalone proof. The 36 abstract response tables comprise two counts from zero to two and two yes/no controls for registration alone and occupancy alone. We generate them mathematically. Every input is available by construction. The second test replays the encoded readings, with no external observation.
* `evidence/axioms.json` lists the dependencies of 41 checked declarations, including ten from the existing gate. The audit checks the tables, edits, policy matrix and decision calculations. It cannot certify the translation of legal text or its authority. None of these counts measures model accuracy.
