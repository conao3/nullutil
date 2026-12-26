# Stage 1 audit

Full review of the three files in `audit.json` identifies no purge candidates or confirmed bugs. All 16 tests pass across ten runs. See `baseline.json` for timings and `api-surface.before.txt` for the five exported signatures.

| Scope | Evidence |
| --- | --- |
| Public imports | The package re-exports the original functions directly. The identity check fails if a root export points to a wrapper or a different helper. |
| Coalescing | Identity checks distinguish falsy values from the fallback. Mock calls and exceptions test the lazy factory separately. |
| Member and item access | The tests distinguish attribute retrieval from invocation, and a missing item from a present null. Invalid calls and unrelated lookup errors must propagate. |
| Conditional evaluation | Mock assertions check argument shape and skipped calls. The similar dispatch in `q_` and `q_let` has distinct semantics. A list containing None reaches the method in `q_` and prevents evaluation in `q_let`. Dictionary checks inspect values while sequences supply positional arguments. |
| Remaining checks | The docstrings describe public contracts. There are no inline comments, legacy branches, redundant wrappers or sleeps in the Python files. |

The long argument scan in `10wh.md` is a performance candidate only.
