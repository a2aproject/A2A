# Client conformance examples for deliverable coverage

A client expects a checklist and a reviewer sign-off in distinct artifacts.
Can it tell whether a completed Task contains both, even if it cannot tell
which artifact is the sign-off?

These opt-in tests exercise that client contract for
[issue #2670](https://github.com/a2aproject/A2A/issues/2670).
They add no A2A requirements or wire fields. Coverage says nothing about
the validity of a signature, the contents of a checklist or client acceptance.

## Run the examples

From the repository root with Python 3.10 or later, run

```sh
python -m unittest discover -s tests/deliverable_coverage -v
```

To check another implementation, load [vectors.json](vectors.json).
For each case, look up `tasks[case.task]` and give the client that Task,
`requiredRoles`, `case.assignments` and `case.complete`. Compare the returned
coverage with `case.expected`. Only the objects in `tasks` are A2A payloads.
Each case stands alone. The role evidence belongs to that exact snapshot.

## What the client knows

Use a complete final inventory from a validated Task. For example,
[List Tasks](../../docs/specification.md#314-list-tasks) omits artifacts by
default. Preserve that distinction before decoding into a model that turns
an absent field into an empty list. Here, omission yields `unclear`, while
an explicit empty inventory with one empty assignment yields `missing`.
The examples only grade completed tasks.

Each assignment maps every final artifact ID to one role. The label `other`
means known to serve neither role. If a recognizer can miss a sign-off,
retain that possibility. Never infer that one of each was delivered just
because one of each was requested.

`complete` states whether the client supplied all possible assignments.
An incomplete sample, no consistent assignment, repeated IDs, an ID
mismatch or an unknown label yields `unclear`. Otherwise, check both roles within each assignment
before comparing the answers across assignments.

| Possible roles for (a, b) | Coverage | Reason |
| --- | --- | --- |
| (checklist, signoff) or (signoff, checklist) | covered | Every assignment supplies both. |
| (checklist, checklist) or (signoff, signoff) | missing | Every assignment lacks a role, though which one varies. |
| All four pairs above | unclear | Some assignments cover both and some do not. |

Each ID has the same individual possibilities in all three rows.
Only joint evidence distinguishes them. The exhaustive test adds `other`
and checks every nonempty subset of the nine possible pairs.
