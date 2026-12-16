# AI-Assisted Development

AI agents are a permanent development audience for Superloom. The structure of the code and documentation helps agents follow the rules. This section gives standards for agent configuration, instructions, and division of work. The standards do not depend on a vendor. The same files and conventions work across generations of agent tools.

## Documents

| Document | Covers |
|---|---|
| [Agent Configuration](agent-configuration.md) | The `AGENTS.md` standard, tool-specific folders, the size budget, module-level `ROBOTS.md`, Session Modes and Code Words |
| [Workflow Authoring](workflow-authoring.md) | How to write workflows agents execute with precision: phases, gates, evidence, convergence |
| [Workflow Archetypes](workflow-archetypes.md) | Language-agnostic patterns that concrete workflow families are compiled from |
| [Model Tiering](model-tiering.md) | Dividing work between expensive reasoning models and inexpensive execution models, including the Owner Vocabulary |

## The Operating Ideas

Three ideas run through this section:

- **Standing rules and procedures are different.** To edit existing code, an agent needs standing rules from `AGENTS.md`. It loads them in every conversation. To create, fix, audit, or publish, an agent needs a workflow. It loads the workflow on invocation. This separation keeps the standing context small and the procedures complete.
- **Embed execution content.** Refer to sources for the rationale. Agents follow content more reliably inside a workflow than across links. Workflows embed all content necessary for execution. A compile step keeps the embedded copies in sync with their canonical sources.
- **Require evidence.** Agents can claim completion without proof. Unverifiable claims are their primary failure mode. Each standard in this section requires visible evidence, such as quotes, tables, verdict lines, or convergence statements.

## Related

- [Documentation Authoring](../principles/documentation-authoring.md) - the writing contract, including the derived-artifact Golden Rule
- [File Archetypes](../principles/file-archetypes.md) - the structural conformance model agents generate against
- [Planning System](../dev/planning.md) - the persistent plan files that carry long-horizon work across agent sessions
