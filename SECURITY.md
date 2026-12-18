# Security Review Notes

## Scope

Static inspection of the uploaded `UnlockLab-FullBreak.zip` archive on
2026-12-18. No executable, batch file, DLL, Python script, or installer was run.

## High-risk findings

1. `RUN.bat` adds `certs/ca.crt` to the current user's Trusted Root store.
2. `license_server.py` binds HTTP and HTTPS listeners to `0.0.0.0`.
3. The server's response generator emits synthetic activation, credit, plan,
   role, and permission fields.
4. `PERMANENT-SETUP.bat` adds a certificate to the machine Root store, adds
   hosts entries mapping observed domains to `127.0.0.1`, and creates an
   on-logon scheduled task with the highest run level (or a Startup shortcut).
5. The archive contains `certs/ca.key` and multiple private-key files under
   `certs/site/`. Treat all included private keys as compromised/public.
6. `REMOVE-PERMANENT.bat` attempts to remove hosts lines using substring
   matching and saves a backup to `%TEMP%`; it does not automatically restore
   the backup. Do not assume cleanup is complete.
7. The EXE and DLL files were not dynamically analyzed, signature-verified, or
   malware-scanned as part of this documentation task.

## Handling recommendations

- Do not run on a primary workstation.
- Do not connect the VM to bridged, NAT, or host-only networking during tests.
- Do not install the included CA or private keys outside the disposable VM.
- Do not use the permanent setup script.
- Revert the VM snapshot after testing.
- Do not publish logs, memory dumps, or private keys.

## Verification limitations

This review confirms the presence and contents of selected text files and the
archive inventory only. It does not prove that the binaries implement the
source-described behavior, are safe, or are compatible with any target.
