# Handoff — T-009

- Branch and base SHA: feature/project-task-ids from 86eb41ffe16e788d0ef37e44a13cbf9185365b4c.
- Status: Review; patch only, not published. v0.1.0 exists. Keep T-002 in review.
- Files: AIFlow/bin/delivery.py, AIFlow/README.md, AIFlow/TASKS.md, AIFlow/HANDOFF.md and tests/delivery_test.py.
- Decision: optional checkout config for ZIP task IDs. Accept a context status in the matching task section, not a status from another task.
- Verification before / after: 7 baseline cases; 24 after. Actual MM-005 ZIP passed with MM config against 2a20853 in an isolated checkout.
- Risks: custom ledger layouts may need changes. No updater or MicroMosaic installation changes. Hosted matrix pending.
- Next action: review T-009 via PR; design safe, pinned upgrades separately before releasing v0.2.0.
