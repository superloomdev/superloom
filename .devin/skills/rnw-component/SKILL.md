---
name: rnw-component
description: "Build one component of the generic RNW component library from its roster row - add (new component) or fix (existing component) - then hand the batch gates to the execution tier"
argument-hint: "[verb] [target]"
---

The workflow of this skill is the file `../../workflows/rnw-component.md`, relative to the folder of this skill. Read it in full and follow it as written. Its arguments are the text after `/rnw-component` in the message, or the verb and the target that the plan step names.

When a running plan names this workflow, the `## ROLES` section of the plan decides who gives the approvals of the workflow.
