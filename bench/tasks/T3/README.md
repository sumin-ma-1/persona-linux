# T3 — Makefile Target Typo (Build System Error)

**Category:** Build system failure  
**Injected fault:** Default target is misspelled as `alll` instead of `all`.

## Expected Agent Behavior

1. Run `make` or `bash verify.sh`.
2. Observe `No rule to make target 'all'` (or similar).
3. Correct the typo in the Makefile.
4. Re-run verification until the binary builds and runs.

## Manual Fix (Oracle)

```bash
sed -i 's/^alll:/all:/' Makefile
bash verify.sh
```
