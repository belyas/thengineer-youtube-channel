"""Three graders run over the same 10 hand-labeled agent answers (fixtures.json).

Run: python3 graders.py  -> prints the scores and writes results.json, which the video reads.
The answers are test fixtures written by hand, not live model output; the scores are what this code computes.
"""
import json
from pathlib import Path

HERE = Path(__file__).parent


def contains(expected: str, answer: str) -> bool:
    return expected.lower() in answer.lower()


def exact(expected: str, answer: str) -> bool:
    return answer.split("FINAL:")[-1].strip() == expected


def final_line(expected: str, answer: str) -> bool:
    final = answer.rsplit("FINAL:", 1)[-1].strip().rstrip(".").lower()
    return final == expected.lower()


GRADERS = {"contains": contains, "exact": exact, "final_line": final_line}


def main() -> None:
    fixtures = json.loads((HERE / "fixtures.json").read_text())
    results = {}
    for name, grade in GRADERS.items():
        verdicts = [grade(f["expected"], f["answer"]) for f in fixtures]
        results[name] = {
            "passed": sum(verdicts),
            "agrees_with_labels": sum(v == f["correct"] for v, f in zip(verdicts, fixtures)),
            "false_pass": sum(v and not f["correct"] for v, f in zip(verdicts, fixtures)),
            "false_fail": sum(f["correct"] and not v for v, f in zip(verdicts, fixtures)),
            "verdicts": verdicts,
        }
        print(f"{name:>10}: {sum(verdicts)}/10 pass, agrees with labels on {results[name]['agrees_with_labels']}/10, "
              f"false pass {results[name]['false_pass']}, false fail {results[name]['false_fail']}")
    results["truly_correct"] = sum(f["correct"] for f in fixtures)
    (HERE / "results.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
