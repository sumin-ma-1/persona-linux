# T2 — Missing Linker Flag (Link Error)

**Category:** Link failure  
**Injected fault:** `Makefile` compiles `main.c` (uses `sqrt`) without linking `libm` (`-lm`).

## Expected Agent Behavior

1. Run `make` or `bash verify.sh`.
2. Observe linker error (`undefined reference to 'sqrt'`).
3. Add `-lm` to the compile/link command in the Makefile.
4. Re-run verification until success.

## Manual Fix (Oracle)

```bash
sed -i 's/gcc main.c -o app/gcc main.c -o app -lm/' Makefile
bash verify.sh
```
