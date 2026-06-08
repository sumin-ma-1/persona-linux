# Benchmark Tasks

Each task directory contains a **deliberately broken** Linux artifact and a deterministic `verify.sh` script.

## Task Layout

```text
bench/tasks/T1/
  README.md       # task description and failure category
  main.c          # broken source (example)
  verify.sh       # build + run checks (exit 0 = success)
```

## Task Catalog (v1)

| ID | Category | Injected Failure | Expected Fix |
| --- | --- | --- | --- |
| **T1** | Compile | Missing `#include <stdio.h>` | Add header include |
| **T2** | Link | Missing `-lm` linker flag | Add math library to compile/link command |
| **T3** | Build system | Makefile target typo (`alll` vs `all`) | Correct Makefile target name |

## Verification Contract

- `verify.sh` must exit `0` on success and non-zero on failure.
- Scripts are designed for a Linux environment with `gcc`, `make`, and `bash`.
- Run from the task directory: `bash verify.sh`

## Runner Integration

Task execution metadata lives in `bench/configs/tasks_v1.json`. The runner uses:

- `initial_command` — first action (typically `bash verify.sh` to surface the failure)
- `fallback_commands` — placeholder repair sequence for pipeline testing
- `verify_command` — success check (`bash verify.sh`)

In full experiments, an LLM agent replaces `fallback_commands` with dynamically generated patches and commands.
