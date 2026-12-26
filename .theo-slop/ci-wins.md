# CI execution time

**0 verified wins. Credited savings are 0.000 seconds per run.** Queue wait is excluded. The local median for `make test` is 0.424866 seconds on CPython 3.12.14. GitHub runner times for Python 3.14 are unmeasured.

The sole workflow, `.github/workflows/ci.yml`, runs one Ubuntu job with a 15-minute timeout and cancels superseded runs by ref. Checkout v7.0.1 and setup-python v7.1.0 match the release tags in `actions.lock`.

The job invokes `make test` once. Its single build prerequisite compiles the source before unittest discovery. Removing it would drop the explicit compilation check. No dependency installation, Nix or Cargo work, tool compilation, duplicate build or job limit requires intervention. There is no dependency cache to populate.

WORKFLOW_ACTIONS_LOCK_NEEDED: no
