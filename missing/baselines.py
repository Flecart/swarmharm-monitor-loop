"""Passive red-blue Mealy RPNI, plus an adapter for external AALpy.

Both learners see only the training traces and alphabet. A prediction starts
at the reset state. Unseen transitions use the *same* documented completion.
"""
from collections import Counter
from dataclasses import dataclass

Edges = dict[str, dict[str, tuple[int, str]]]


@dataclass
class Predictor:
    edges: Edges
    fallback: dict[str, int]

    @property
    def n_states(self):
        return len(self.edges)

    def _run(self, test):
        state = ""
        observations = []
        learned = 0
        for symbol in test:
            transition = self.edges[state].get(symbol)
            if transition is not None:
                output, state = transition
                learned += 1
            elif symbol in self.fallback:
                output = self.fallback[symbol]  # self-loop
            else:
                raise ValueError(f"Unknown symbol {symbol!r}")
            observations.append(output)
        return observations, learned

    def __call__(self, test: str) -> list[int]:
        return self._run(test)[0]

    def coverage(self, test: str) -> float:
        """Fraction of steps resolved without the completion rule."""
        return self._run(test)[1] / len(test) if test else 1.0


def _shortlex(word):
    return len(word), word


def _examples(traces, alphabet):
    if not alphabet or len(set(alphabet)) != len(alphabet):
        raise ValueError("Expected distinct symbols in a nonempty alphabet")
    labels = {}
    counts = {a: Counter() for a in alphabet}
    for word, outputs in traces:
        if not isinstance(word, str) or len(word) != len(outputs):
            raise ValueError("Expected a string with one output per input")
        for i, (a, y) in enumerate(zip(word, outputs), start=1):
            if a not in counts or type(y) is not int:
                raise ValueError("Expected an alphabet symbol and an integer output")
            prefix = word[:i]
            if labels.setdefault(prefix, y) != y:
                raise ValueError(f"Inconsistent output after {prefix!r}")
    # Repeating a trace or reordering the training set does not affect learning.
    labels = dict(sorted(labels.items(), key=lambda item: _shortlex(item[0])))
    for prefix, y in labels.items():
        counts[prefix[-1]][y] += 1
    fallback = {a: min(c, key=lambda y: (-c[y], y), default=0) for a, c in counts.items()}
    return labels, fallback


def _try_merge(edges, red, blue):
    """Fold blue into red, recursively identifying same-input successors.

    Parent links make cycles finite. Rows touched by the trial are copied so
    a conflicting output can invalidate the whole trial without side effects.
    """
    parent = {}
    rows = edges.copy()

    def find(state):
        while state in parent:
            state = parent[state]
        return state

    pending = [(red, blue)]
    while pending:
        left, right = map(find, pending.pop())
        if left == right:
            continue
        if _shortlex(right) < _shortlex(left):
            left, right = right, left
        parent[right] = left
        rows[left] = rows[left].copy()
        for a, (output, dest) in rows.pop(right).items():
            if a in rows[left]:
                other, succ = rows[left][a]
                if output != other:
                    return None
                pending.append((succ, dest))
            else:
                rows[left][a] = output, dest
    merged = {s: {a: (y, find(dest)) for a, (y, dest) in row.items()}
              for s, row in rows.items()}
    return merged, find


def _checked(edges, fallback, traces):
    machine = Predictor(edges, fallback)
    for word, outputs in traces:
        observed, learned = machine._run(word)
        if observed != list(outputs) or learned != len(word):
            raise ValueError("Learned machine failed to replay its training data")
    return machine


def fit(traces: list[tuple[str, list[int]]], alphabet: str) -> Predictor:
    """Dependency-free, deterministic red-blue RPNI adaptation."""
    labels, fallback = _examples(traces, alphabet)
    edges = {"": {}}
    for word, y in labels.items():
        edges[word] = {}
        edges[word[:-1]][word[-1]] = y, word
    red = {""}
    while True:
        blue = {dest for s in red for _, dest in edges[s].values()} - red
        if not blue:
            break
        candidate = min(blue, key=_shortlex)
        for anchor in sorted(red, key=_shortlex):
            trial = _try_merge(edges, anchor, candidate)
            if trial is not None:
                edges, find = trial
                red = {find(s) for s in red}
                break
        else:
            red.add(candidate)
    return _checked(edges, fallback, traces)


def fit_aalpy(traces: list[tuple[str, list[int]]], alphabet: str) -> Predictor:
    """External AALpy run_RPNI, fitted to the same prefix-closed examples."""
    from aalpy.learning_algs import run_RPNI

    labels, fallback = _examples(traces, alphabet)
    examples = [(tuple(word), output) for word, output in labels.items()]
    model = run_RPNI(examples, "mealy", algorithm="gsm",
                     input_completeness=None, print_info=False)
    if model is None:
        raise ValueError("AALpy rejected the traces")
    ids = {state: str(i) for i, state in enumerate(model.states)}
    ids[model.initial_state] = ""
    edges = {
        ids[state]: {a: (state.output_fun[a], ids[dest])
                     for a, dest in state.transitions.items()}
        for state in model.states
    }
    return _checked(edges, fallback, traces)


def _matched_scores():
    """Replay the cached three-probe data per model. Never call a gateway."""
    import os
    os.environ["OFFLINE"] = "1"
    from missing.probes import ALPHABET, MODELS, probes
    from missing.targets import cases

    for model in MODELS:
        for case in cases():
            tests, key = probes(model, case)
            training = [(word, case.run(word)) for word in case.seed + tests]
            machine = fit_aalpy(training, ALPHABET[case.family])
            exact = correct = covered = steps = 0
            suite = case.heldout()
            for word in suite:
                given = case.run(word)
                predicted, learned = machine._run(word)
                exact += predicted == given
                correct += sum(a == b for a, b in zip(predicted, given))
                covered += learned
                steps += len(word)
            yield dict(model=model, case=case.id, probes=key, states=machine.n_states,
                       exact=exact, traces=len(suite), correct=correct, steps=steps,
                       covered=covered)


if __name__ == "__main__":
    import json
    from importlib.metadata import version
    for result in _matched_scores():
        print(json.dumps(dict(aalpy=version("aalpy"), **result)))
