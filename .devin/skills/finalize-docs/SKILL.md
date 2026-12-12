---
name: finalize-docs
description: "Finalize documentation - validate docs to convergence, fix findings, then propagate to the canonical AGENTS.md and embedded workflow blocks. Optional check mode is report-only."
argument-hint: "[verb] [target]"
---

The workflow of this skill is the file `../../workflows/finalize-docs.md`, relative to the folder of this skill. Read it in full and follow it as written. Its arguments are the text after `/finalize-docs` in the message, or the verb and the target that the plan step names.

When a running plan names this workflow, the `## ROLES` section of the plan decides who gives the approvals of the workflow.
