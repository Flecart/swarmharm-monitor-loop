# Annotated reading list

[Synthesis and scope](README.md) · [PDF](review.pdf) · [Bibliography](sources.bib)

Evidence labels describe what was consulted, not the quality of the work. **Text** means selected passages; **Record** is bibliographic or indexed context only. Each comment combines a summary and our interpretation. See the review for limits.

## How tests become agreements

**1. Bjarnason et al. (2016).** [A multi-case study of agile requirements engineering and the use of test cases as requirements](https://arxiv.org/abs/2308.11747). Information and Software Technology · [DOI](https://doi.org/10.1016/j.infsof.2016.03.008) · Abstract

Three companies used tests in several ways, including as documented agreements. Open with the mundane decision to add an assertion to a regression suite. A test can document a decision, not just detect a failure.

**2. Zave and Jackson (1997).** [Four dark corners of requirements engineering](https://doi.org/10.1145/237432.237434). ACM TOSEM · Record

Use the requirements-engineering distinction between facts about the environment and what is required of it. Describe the response that occurred separately from the rule we expect future versions to satisfy.

**3. Barr et al. (2015).** [The Oracle Problem in Software Testing: A Survey](https://doi.org/10.1109/TSE.2014.2372785). IEEE TSE · Record

The test oracle decides whether an outcome is acceptable. The queue sharpens this familiar problem: sometimes a rule is not merely expensive to check; no one has selected one of the acceptable answers yet.

**4. Sutcliffe and Sawyer (2013).** [Requirements elicitation: Towards the unknown unknowns](https://doi.org/10.1109/RE.2013.6636709). IEEE RE · Record

Their survey organizes elicitation by what different parties know. A hidden choice on a supplied menu is not the same achievement as discovering a concept that neither side had named.

**5. MacLean et al. (1991).** [Questions, Options, and Criteria: Elements of Design Space Analysis](https://doi.org/10.1207/s15327051hci0603&4_2). Human-Computer Interaction · Record

Design rationale already records questions, competing answers and reasons. A useful addition here is an executable example attached to each question and a check of what changes after a decision.

**6. Salay et al. (2013).** [Managing requirements uncertainty with partial models](https://www.cs.toronto.edu/~jenhork/Papers/REUncertaintyREJ.pdf). Requirements Engineering · [DOI](https://doi.org/10.1007/s00766-013-0170-y) · Text

Unresolved decisions can be represented, refined and traced across linked models. This directly rules out a broad claim about maintaining uncertainty. Ask how a reviewer finds a previously unrecorded decision from a running example.

## How a missing decision comes to light

**7. Basili et al. (1996).** [The empirical investigation of Perspective-Based Reading](https://www.cs.umd.edu/~mvz/handouts/emp_pbr.pdf). Empirical Software Engineering · [DOI](https://doi.org/10.1007/BF00368702) · Abstract

Professional developers inspected requirements from different perspectives, including tester, developer and user. This is a direct precedent for the diversity hypothesis. Distinguish the role a reviewer is assigned from the objective a user pursues.

**8. Uchitel et al. (2004).** [Incremental elaboration of scenario-based specifications and behavior models using implied scenarios](https://doi.org/10.1145/1005561.1005563). ACM TOSEM · Abstract

Component interactions can imply an unlisted scenario; stakeholders validate it before updating the description. Our retry comes from two repairs, not a component architecture. The discovery-before-judgment distinction is shared.

**9. Uchitel et al. (2013).** [Supporting incremental behaviour model elaboration](https://doi.org/10.1007/s00450-012-0233-1). Computer Science - Research and Development · Record

Partial behaviour models support analysis that prompts further elaboration. Describe our queue as a small executable setting for the same concern. Cite the 2013 journal issue; online publication was in 2012.

**10. van Lamsweerde and Letier (2000).** [Handling obstacles in goal-oriented requirements engineering](https://users.ece.utexas.edu/~perry/education/SE-Intro/TSE-Obstacles.pdf). IEEE TSE · [DOI](https://doi.org/10.1109/32.879820) · Abstract

Exceptional circumstances can frustrate a goal. This gives a reason to compare cases even when versions agree. State the goal explicitly before describing a shared behaviour as a failure.

**11. Alrajeh et al. (2012).** [Generating obstacle conditions for requirements completeness](https://www.doc.ic.ac.uk/~da04/publications/2012_generating.pdf). ICSE · [DOI](https://doi.org/10.1109/ICSE.2012.6227147) · Text

Model checking produces both counterexamples and witnesses from which obstacle conditions are learned. Completeness is relative to known domain properties. Use paired examples, and always state the limits of the model.

**12. Tibermacine and Tibermacine (2026).** [Neuro-symbolic Requirements Elicitation: Utilizing Formal Verification Counterexamples as Contextual Prompts](https://zenodo.org/records/19222714). ASE · [DOI](https://doi.org/10.1145/3832783.3834379) · Abstract + artifact

C-GRiD turns model-checker counterexamples into stakeholder questions and measures recovery of deliberately removed constraints across ten specifications. Our distinguishing condition should be a choice with no authorized answer yet, not another deleted constraint.

## How to choose the next example

**13. Angluin (1987).** [Learning regular sets from queries and counterexamples](https://doi.org/10.1016/0890-5401(87)90052-6). Information and Computation · Record

A classical account of learning a fixed target by querying a teacher. A simulator can answer what a program does. Unless explicitly designated, it cannot answer what the next program must do.

**14. Jha et al. (2010).** [Oracle-guided component-based program synthesis](https://people.eecs.berkeley.edu/~sseshia/pubdir/synth-icse10.pdf). ICSE · [DOI](https://doi.org/10.1145/1806799.1806833) · Text

Two programs consistent with previous answers are separated by an input. An oracle supplies the desired output. They also address inadequate component libraries with validation. The novel claim cannot be the distinguishing test itself.

**15. Nowak (2011).** [The Geometry of Generalized Binary Search](https://arxiv.org/abs/0910.4397). IEEE TIT · Abstract

Pick a query that divides the remaining candidates as evenly as possible. On binary replies this is precisely what maximizing separated pairs does. The appeals pilot imposes a restricted menu; no optimality theorem is being transferred.

**16. Clarke et al. (2000).** [Counterexample-Guided Abstraction Refinement](https://doi.org/10.1007/10722167_15). Computer Aided Verification · Record

A spurious counterexample can motivate a better abstraction for verification. A genuine observation contradicting every candidate in a supplied rule family is different. Do not equate expanding that family with discovering a stakeholder goal.

**17. Bobu et al. (2021).** [Feature Expansive Reward Learning: Rethinking Human Input](https://arxiv.org/abs/2006.13208). HRI · [DOI](https://doi.org/10.1145/3434073.3444667) · Abstract

A human can explicitly teach a missing feature to a robot. This is a useful analogy, not a software benchmark. Adding a fourth day changes a numerical range; it does not demonstrate autonomous feature discovery.

**18. Damasceno et al. (2019).** [Learning to Reuse: Adaptive Model Learning for Evolving Systems](https://doi.org/10.1007/978-3-030-34968-4_8). Integrated Formal Methods · Record

Model reuse across versions can save queries or waste effort on irrelevant prior information. Compare a fresh start with simple replay as well as a richer record. Keep the question of what is binding separate from model reuse.

## When several answers fit

**19. Marx et al. (2020).** [Predictive Multiplicity in Classification](https://proceedings.mlr.press/v119/marx20a.html). ICML · Text

Ambiguity counts cases that some competitor can flip; discrepancy counts the most that one competitor can flip. Our per-correction audit has the first form, with review constraints instead of an error margin. Read the introduction and Figure 1.

**20. D'Amour et al. (2022).** [Underspecification Presents Challenges for Credibility in Modern Machine Learning](https://jmlr.org/papers/v23/20-1335.html). JMLR · Abstract

Models with comparable validation performance may differ in deployment. The queue imposes explicit obligations instead of an accuracy threshold. Explain which notion of passing is used before comparing alternatives.

**21. El-Yaniv and Wiener (2010).** [On the Foundations of Noise-free Selective Classification](https://jmlr.org/papers/v11/el-yaniv10a.html). JMLR · Abstract

Withholding a prediction trades coverage for error risk. Report the appeals deferral count as well as errors. Declining to predict a result and declining to impose a rule are separate decisions.

**22. Knight and Leveson (1986).** [An experimental evaluation of the assumption of independence in multiversion programming](https://doi.org/10.1109/TSE.1986.6312924). IEEE TSE · Record

Independently produced versions need not fail independently. Use this as a historical warning against a vote as proof. It is not evidence that the specific agents in this project share any particular error.

**23. Galhotra et al. (2017).** [Fairness Testing: Testing Software for Discrimination](https://arxiv.org/abs/1709.03221). ESEC/FSE · [DOI](https://doi.org/10.1145/3106237.3106277) · Abstract

Themis tests whether changing designated inputs changes outcomes. This is a useful precedent for our one-date contrasts, not evidence that date dependence constitutes unfairness. The validity of the paired histories matters.

**24. Richter and Papadakis (2026).** [Underspecification does not imply Incoherence: The Risks of Semantic Collapse in Coding Models](https://arxiv.org/abs/2607.01953). Preprint 2607.01953 · Abstract

Repeated answers to an incomplete prompt may converge on the same wrong interpretation. Comparing sampled implementations can miss an issue. Add within-version controls, without equating one observed sensitivity with a policy error.

## How to check a specification

**25. Ernst et al. (2001).** [Dynamically discovering likely program invariants to support program evolution](https://homes.cs.washington.edu/~mernst/pubs/invariants-tse2001-abstract.html). IEEE TSE · [DOI](https://doi.org/10.1109/32.908957) · Record

An observed regularity is a likely invariant. The fact that every sampled retry kept the record gives a useful conjecture, not a reason to require every future repair to do the same.

**26. Zhang et al. (2014).** [Feedback-driven dynamic invariant discovery](https://lingming.cs.illinois.edu/publications/issta2014.pdf). ISSTA · [DOI](https://doi.org/10.1145/2610384.2610389) · Record

iDiscovery feeds likely invariants into symbolic execution to generate follow-up tests. The feedback cycle is precedent. Test a new example against another allowed program before labeling the example mandatory.

**27. Goldweber et al. (2024).** [IronSpec: Increasing the Reliability of Formal Specifications](https://www.usenix.org/conference/osdi24/presentation/goldweber). OSDI · Abstract

Sanity checks, specification-testing proofs and specification mutation test the specification itself. A proof against an incomplete contract cannot settle whether it was the intended contract. Compare this with varying programs under a fixed contract.

**28. Cunha and Macedo (2026).** [Validating Formal Specifications with LLM-Generated Test Cases](https://arxiv.org/abs/2510.23350). Formal Methods · [DOI](https://doi.org/10.1007/978-3-032-26204-2_15) · Abstract

Generated positive and negative cases test structural Alloy specifications against natural-language requirements. This motivates checking nearby allowed cases as well as failures. Some target behaviours here are deliberately left undecided.

**29. Lee and Heo (2026).** [Expecto: Extracting Formal Specifications from Natural Language Description for Trustworthy Oracles](https://prosys.kaist.ac.kr/expecto/). PACMPL / PLDI · [DOI](https://doi.org/10.1145/3808332) · Project page

Expecto refines typed informal definitions and checks partial specifications during synthesis. A local consistency check is useful, but a coherent translation of one interpretation cannot rule out every other legitimate interpretation.

**30. Mendoza et al. (2026).** [Automating Requirements Formalization: Using LLMs and Low-Complexity Distinguishing Traces for Semantic Validation](https://cs.stanford.edu/~trippel/pubs/mendoza_ICSE26.pdf). ICSE · [DOI](https://doi.org/10.1145/3744916.3787815) · Abstract

ARTEMIS uses short, balanced distinguishing traces that a user accepts or rejects to narrow alternative temporal-logic translations. Both the choice of query and semantic validation are close precedents. Our reviewer searches without seeing the competing repair.

## What changes after a repair

**31. Maoz et al. (2010).** [A Manifesto for Semantic Model Differencing](https://arxiv.org/abs/1409.2485). Models and Evolution · Abstract

A difference witness is an instance admitted by one model and not the other. It establishes a directional difference. Neither the direction nor the existence of a difference establishes which version is desirable.

**32. Xin and Reiss (2017).** [Identifying Test-Suite-Overfitted Patches through Test Case Generation](https://cs.brown.edu/people/qxin/papers/testgen_issta17.pdf). ISSTA · [DOI](https://doi.org/10.1145/3092703.3092718) · Text

DiffTGen generates tests exposing differences between a faulty program and a patch; its evaluation uses a fixed version as an oracle. In our retry example neither repair is designated the reference for that choice.

**33. Geethal et al. (2023).** [Human-in-the-Loop Automatic Program Repair](https://boehme-lab.github.io/papers/TSE24-learn2fix.pdf). IEEE TSE · [DOI](https://doi.org/10.1109/TSE.2023.3305052) · Abstract

Learn2Fix queries a user to learn a bug oracle and support repair. Here a user can instead say either outcome is allowed, or leave the question open. Those are different labels from a failed test.

**34. Rothermel et al. (2001).** [Prioritizing test cases for regression testing](https://doi.org/10.1109/32.962562). IEEE TSE · Record

Test prioritization measures how early faults are detected. Our proposed first-confirmation curve counts distinct questions over a fixed budget, not faults per test. It is related to APFD, not a claim to have invented area-based scoring.

**35. Shen et al. (2026).** [EvoCode-Bench: Evaluating Coding Agents in Multi-Turn Iterative Interactions](https://arxiv.org/abs/2605.24110). Preprint 2605.24110 · Abstract

Cumulative executable tests check new and still-active requirements in persistent workspaces. This is a close evaluation neighbour. In our proposed comparison both reviewers see the same frozen revisions, including questions not yet resolved.

**36. Gui et al. (2026).** [MACBench: Benchmarking Multi-turn Agentic Coding with Evolving Requirements in Frontend Web Development](https://aclanthology.org/2026.emnlp-main.2172/). EMNLP · [DOI](https://doi.org/10.18653/2026.emnlp-main.2172) · Abstract

Evolving frontend requests are assessed during development and at the end. Score ordinary successful workflows after every change, rather than rewarding a repair that prevents all use. Iteration alone is not a contribution.

## How coding assistants clarify intent

**37. Fakhoury et al. (2024).** [LLM-Based Test-Driven Interactive Code Generation: User Study and Empirical Evaluation](https://arxiv.org/abs/2404.10100). IEEE TSE · [DOI](https://doi.org/10.1109/TSE.2024.3428972) · Abstract

TiCoder uses judgments on generated tests to clarify intent and rank code. It gives the reader a familiar interaction. Our example asks what the evidence warrants before anyone judges the retry.

**38. Mu et al. (2024).** [ClarifyGPT: A Framework for Enhancing LLM-Based Code Generation via Requirements Clarification](https://arxiv.org/abs/2310.10996). PACMSE / FSE · [DOI](https://doi.org/10.1145/3660810) · Abstract

ClarifyGPT uses a code consistency check to trigger clarification. Our stronger evidence requirement is that both competing answers satisfy the stated obligations. A disagreement between arbitrary generated programs may just be a bug.

**39. Vijayvargiya et al. (2026).** [Ambig-SWE: Interactive Agents to Overcome Underspecificity in Software Engineering](https://arxiv.org/abs/2502.13069). ICLR · Abstract

Ambig-SWE separately evaluates detecting insufficiency, asking and using the answer. Our distinction cannot simply be the separation of stages. Require a reproducible example of the choice and track it through a later edit.

**40. Edwards and Schuster (2026).** [Ask or Assume? Uncertainty-Aware Clarification-Seeking in Coding Agents](https://aclanthology.org/2026.findings-emnlp.15/). Findings of EMNLP · [DOI](https://doi.org/10.18653/2026.findings-emnlp.15) · Abstract

This work separates the detection of underspecified requests from execution. Use a single reviewer and a fixed repair procedure to test the value of the information supplied, before studying team organization.

**41. Fang et al. (2026).** [ClarifyCodeBench: Evaluating LLMs on Clarifying Ambiguous Requirements for Code Generation](https://arxiv.org/abs/2607.00711). Preprint 2607.00711 · Abstract

The benchmark scores asking key questions efficiently against annotated questions and answers. Our proposed unit is a demonstrated behavioural alternative, not a match to a reference question. State which cases have no predetermined preference.

**42. Eltahier et al. (2026).** [Automated Software Requirements Elicitation: A Systematic Mapping Study](https://doi.org/10.3390/info17080777). Information · Abstract

This map covers 74 studies from 2021 to 2025 on identifying requirements from text. Use it to contrast extracting statements that already exist with constructing a concrete question from behaviour. Its scope is not a census of executable approaches.
