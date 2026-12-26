# Stage 2 independent review

Reviewed c6c51d0a3807f7ca78aac02e3829c4ec78d22a8a. One performance candidate survived. Zero findings were disproved or vetoed. The audit JSON had no entries. The candidate came from 10wh.md.

## Survived: q_let positional scan

At src/nullutil/main.py:55, replace only the positional generator passed to any with a loop that returns None on the first argument identical to None. Keep the subsequent expression(*params) call. Equality-based membership could invoke user-defined equality.

Stage 1 always timed the original first. To check for order bias, I used timeit on CPython 3.12.14 with the original function and an in-memory copy differing only in this loop. After five warmup calls each, I alternated AB and BA for 12 pairs. Each ratio divides original elapsed time by loop elapsed time. The callback accepted positional arguments and asserted an arity of three, so an unexpected call on either rejection input would fail.

| Input | Calls per sample | Median speedup | Minimum |
| --- | ---: | ---: | ---: |
| 65,535 zeros followed by None in a list | 100 | 4.215x | 4.065x |
| [1, 2, 3] | 100,000 | 1.764x | 1.529x |
| (0, None) | 100,000 | 3.313x | 3.255x |

All long scans exceeded 1.5x. The short controls cover a successful call like the README example and a rejected tuple. These measurements do not establish gains for dictionaries, other interpreters or expensive callbacks.

## Compatibility and veto checks

All 16 unittest cases passed separately on the original and in-memory variant. Additional probes confirmed that iteration stops at None even for a list subclass that raises on further iteration, a nested [None] passes through, and an object with raising equality reaches the callback. Keep dictionary value checks, scalar handling and callback exceptions intact. The q_ method helper deliberately forwards [None] and cannot share the rejection rule.

The five root exports match the module objects and recorded signatures. Version 0.1.0 and the private qL7 default sentinel remain intact. Repository callers in tests and README examples depend on argument shape, falsy values and skipped calls. No external consumer suite was available.

No child sleeps occur in the tests. The single CI job runs make test once, including the explicit compile check. Both action tags match actions.lock. No CI savings claimed.

WORKFLOW_ACTIONS_LOCK_NEEDED: no
