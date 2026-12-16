---
name: compile-workflows-from-docs
description: "Compile concrete workflow families for any implementation repository from language-agnostic archetypes and language-specific documentation. Self-verifies through a headless workshop."
argument-hint: "[target-repo] [language]"
---

The workflow of this skill is the file `../../workflows/compile-workflows-from-docs.md`, relative to the folder of this skill. Read it in full and follow it as written. Its arguments are the text after `/compile-workflows-from-docs` in the message, or the verb and the target that the plan step names.

When a running plan names this workflow, the `## ROLES` section of the plan decides who gives the approvals of the workflow.
