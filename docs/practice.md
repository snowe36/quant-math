# How to practice the coding

Read the markdown, run the worked cells, then write the drill yourself. The checker tells you whether the function is right.

## In a notebook

Each lesson ends with drills shaped like this:

```python
def my_quadratic_variation(path):
    # YOUR CODE HERE
    raise NotImplementedError
```

The next cell calls a checker:

```python
from quant_math.checks import check_quadratic_variation
check_quadratic_variation(my_quadratic_variation)
```

You will see one of:

- `[WAIT]` — the stub is still empty
- `[FAIL]` — the function ran, but the math is off; the message says what to look at
- `[PASS]` — the drill is done

## As plain Python files

The same drills live in `exercises/student/`. Edit those files, then:

```bash
python scripts/check_exercise.py
python scripts/check_exercise.py 06
```

Solutions are in `exercises/solutions/`. Use them after you have tried the drill.

## What “done” means

A drill is done when the checker passes **and** you can say, in one sentence, what the function computes. If you can only copy the solution, rerun the worked cells above the drill and try again.
