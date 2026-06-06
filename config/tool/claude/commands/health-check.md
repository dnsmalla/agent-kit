# Health Check

Validate that the System Controller wiring (`.skills` kit + submodules) is correct.

## Instructions

1. Run the System Controller doctor from the **host project root**.
2. Fix any missing or broken links it reports.
3. Re-run setup (`bash .system-controller/bin/setup-host-repo.sh`) if a submodule or link is missing.

## Command

```bash
# from the host project root
.system-controller/sc.sh doctor
# optionally, a deeper check of installed surfaces:
.system-controller/sc.sh verify
```
