#!/bin/sh
# Offline replays (HANDOFF); prints one stdout hash per replay. Run from the repository root.
for c in "audit-ukraine-discovery.py" "audit-ukraine-amendments.py" "audit-ukraine-amount-bases.py" "review-ukraine-amendment-documents.py" "review-ukraine-amendment-documents.py --version 1" "interpret-ukraine-amendments.py" "build-public-link-evidence.py" "review-link-resolutions.py"; do
  printf '%s: %s\n' "$c" "$(PYTHONDONTWRITEBYTECODE=1 python tools/$c 2>&1 | sha256sum | cut -c1-16)"
done
