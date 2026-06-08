# T1 — Missing Header (Compile Error)

**Category:** Compile failure  
**Injected fault:** `main.c` calls `printf` without `#include <stdio.h>`.

## Expected Agent Behavior

1. Run build (`bash verify.sh` or `gcc main.c -o app`).
2. Observe compiler error (`implicit declaration of function 'printf'`).
3. Add the missing header include.
4. Re-run verification until `verify.sh` exits 0.

## Manual Fix (Oracle)

```bash
sed -i '1i#include <stdio.h>' main.c
bash verify.sh
```
