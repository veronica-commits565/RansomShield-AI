# RansomShield AI — Verification report

## Verified in the build workspace

- Backend automated tests: **18 passed**.
- Folder browser API and monitoring API tests from the existing suite.
- File-event monitoring tests from the existing suite.
- Five-agent workflow and ML endpoint tests from the existing suite.
- Offline assistant and PDF report tests from the existing suite.
- New individual-file upload endpoint: tested with a normal text file, a misleading double-extension executable filename, and an over-limit upload.
- Individual file check reads the upload in memory, calculates SHA-256, does not save or execute it, and enforces a 10 MB limit.
- ZIP archive integrity checked after packaging.

## Not verified in this workspace

- React/Vite production build: **not verified**; npm dependency installation timed out in this environment.
- Actual Windows File Explorer dialog and upload on the user's laptop: **not manually verified**.
- Live Gemini response with the user's API key: **not verified**.
- Full end-to-end run on the user's Windows laptop: **not verified**.

## Important limitation

The individual-file feature is a basic educational heuristic based on filename extensions and metadata plus a SHA-256 hash. It is not an antivirus engine, does not inspect file behavior, and cannot confirm that a file is safe or malicious. Do not use it as a substitute for Windows Security or professional endpoint protection.
