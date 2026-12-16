# Playwright Practice

This repository contains examples and experiments for practicing how Playwright works.

# Locator Practice

See the [repository README](../README.md) for environment setup and general Playwright instructions.

## Exercises

Read `practice/LOCATOR_PRINCIPLES.md`, then complete
`practice/test_locator_exercises.py`. The `TODO` tests are intentionally incomplete.
Compare your work with `practice/solutions/test_locator_solutions.py`.

Run these commands from the repository root:

```powershell
python -m pytest locator-practice/practice/test_locator_exercises.py -k test_06 -v
python -m pytest locator-practice/practice/solutions -v
python -m playwright codegen locator-practice/practice/locator_lab.html
```

These are outside `testpaths`, so CI is not affected.
