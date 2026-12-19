# My AI Agent Eval Said 10/10. Four Answers Were Wrong.

Can you trust the grader in your agent eval? Three graders scored the same 10 hand-labeled answers. A substring check passed all 10, including 4 wrong ones. Exact match passed 3 and threw out 3 right answers. Reading only the final line passed 6 and agreed with the hand labels on 10 of 10.

## Run it

```sh
python3 graders.py
```

Python 3.11, standard library only. It prints each grader's scores and rewrites `results.json`.

## What's real and what's scripted

- Real: the three graders and every score they compute.
- Hand-written: the 10 answers in `fixtures.json` and their `correct` labels. No model was called. They're written the way agents often answer: some explain themselves before `FINAL:`, some differ only in case or a trailing period.

## How the code works

1. **`fixtures.json`**: 10 rows, each with `expected` (the right answer), `answer` (what the agent said) and `correct` (my label: is the answer actually right?).
2. **`graders.py`** has three graders with the same signature, `grade(expected, answer) -> bool`:
   - `contains`: passes if `expected` appears anywhere in the answer, ignoring case. Expected `3`, answer `FINAL: 13`: `3` is inside `13`, so it passes.
   - `exact`: takes the text after the last `FINAL:` and compares it exactly. `Paris.` with a period and `Yes` vs `yes` fail.
   - `final_line`: takes the text after the last `FINAL:`, strips spaces and a trailing period, lowercases both sides, then compares.

   ```python
   def final_line(expected: str, answer: str) -> bool:
       final = answer.rsplit("FINAL:", 1)[-1].strip().rstrip(".").lower()
       return final == expected.lower()
   ```
   `main()` runs every grader over every row and counts four things per grader: passes, agreement with the labels, false passes (wrong answer passed) and false fails (right answer failed).

## Results

| Grader | Passed | Agrees with labels | False pass | False fail |
|---|---|---|---|---|
| contains | 10/10 | 6/10 | 4 | 0 |
| exact | 3/10 | 7/10 | 0 | 3 |
| final_line | 6/10 | 10/10 | 0 | 0 |

6 of the 10 answers are actually correct. `claims.json` maps each number the video states to its field in `results.json`, and rerunning `python3 graders.py` rewrites `results.json` so anyone can compare.

## Change it

- Add rows to `fixtures.json` from your own agent's output, label them by hand, and rerun. The agreement column is the number to watch.
- Add a fourth grader to `GRADERS` (numeric tolerance, a regex, a model judge) and see where it disagrees with your labels.

## Limits

- 10 hand-written rows, built to show the failure modes. They don't show how often these graders fail on your own agent's answers.
- The tempting wrong conclusion: "final_line is the right grader". It scored 10/10 here because these answers end with `FINAL:`. Free-text summaries, rubrics and model judges need their own check against hand labels.
