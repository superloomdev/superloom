# Code Readability

The framework formats code for readers, not typists. A source file is read tens of times for each edit. In AI-assisted development, tools generate most files. The formatting rules help readers review files quickly and with confidence. A reader can find their place in seconds and see structural errors before reading an expression.

This document states the universal readability rules. Exact counts, banner widths, and comment syntax per language live in the `languages/` layer.

## On This Page

- [The Scanning Model](#the-scanning-model)
- [Vertical Rhythm](#vertical-rhythm)
- [Section Banners](#section-banners)
- [Public and Private Grouping](#public-and-private-grouping)
- [Step Comments](#step-comments)
- [Mechanical Enforcement](#mechanical-enforcement)
- [Function Documentation Headers](#function-documentation-headers)
- [Naming](#naming)
- [Prose Quality in Code](#prose-quality-in-code)
- [Language Implementations](#language-implementations)

---
## The Scanning Model

The rules below share one mental model: **a reader scrolls a file at speed and stops only where something matters.** Every formatting decision either creates a reliable stopping cue or removes visual noise between cues.

Three cue levels, from coarse to fine:

1. **Section banners** mark the major regions of a file (loader, public surface, private surface). A reader jumps between them without reading anything else.
2. **Vertical spacing** distinguishes boundaries by blank-line count alone: more space means a bigger boundary. A reader perceives structure peripherally, without reading.
3. **Step comments** narrate the logic inside a function, one line per logical block. A reader follows the algorithm by reading only the comments, then descends into code where needed.

A reader can scan the file at three speeds. Banners identify the file's regions. Comments tell what a function does. The full code shows whether it is correct. The formatting must support all three levels.

---

## Vertical Rhythm

The rule: **blank-line counts are a strict hierarchy, applied identically in every file.** The bigger the structural boundary, the more blank lines. Nothing else about spacing is left to taste.

The universal hierarchy has three levels:

| Boundary | Relative spacing |
|---|---|
| Between major sections of a file | Largest |
| Between function definitions | Middle |
| Between logical blocks inside a function | Smallest |

Spacing that varies by author carries no information. A fixed hierarchy signals structure without conscious effort. If every file uses the same counts, a reviewer can recognize unusual spacing as a structural error.

Each language implementation fixes the exact counts (JavaScript uses 3/2/1) and the edge cases (spacing around control-flow blocks, after early returns, inside object literals).

**The formatter wins.** If the language's standard formatter caps blank lines, reduce the counts to fit. Section banners mark the largest break instead of a third blank line. Under a cap of two, the counts become 2/2/1: two between sections, two between functions, one between blocks. The formatter is the single source for layout. A conflicting rule is undone on every save.

---

## Section Banners

**Mark major file regions with prominent START and END banner comments.** Use few banners. Give them the same shape in each file.

A banner is a full-width comment line that names a region: module loader, public functions, private functions, or exports. Sections are large and few. A file should not have more than four or five banners. A reader scans unfamiliar code by its banners, as a book reader uses chapter headings.

Two rules keep banners useful:

- **Identical shape everywhere.** Same width, same wording pattern, same placement, in every file of the same archetype. A banner that varies is a banner that must be read instead of recognized.
- **Banners divide, they do not decorate.** A banner exists only where a genuine structural region begins or ends. Decorative banners dilute the signal.

---

## Public and Private Grouping

The rule: **all public functions live together in one region, all private functions in another. The two regions never interleave.**

The public region is the module's contract. The private region holds its implementation. The separation lets a reviewer read the API in one contiguous region. A reader can also locate implementation details directly.

Within each region, related functions are grouped under second-level section headers when the region grows beyond a handful of functions. The grouping criterion is responsibility, not alphabet.

---

## Step Comments

The rule: **every logical block inside a function is preceded by a one-line comment stating what the next few lines do.** No bare block of code without a narrating comment above it.

This is the most opinionated rule in the framework, and the most defended. The reasons:

- **Comments are the medium-speed reading layer.** A reader who follows only the step comments gets the full algorithm without parsing a line of code. This is the layer most reviewers actually use.
- **Comments are drift detectors.** When a change makes a comment wrong, the mismatch is visible in review. A wrong comment next to right code, or right comment next to wrong code, is precisely the class of error AI-generated changes introduce.
- **Comments force decomposition.** A block that cannot be described in one line is two blocks. The rule pushes functions toward small, nameable steps.

Step comments state *what and why*, never *how*. The code already shows how. Step comments do not reference internal documentation paths. A reader can understand the comment from the file alone.

What counts as a block, and which blocks need a comment, is fixed. These rules hold in every language:

| Rule | Detail |
|---|---|
| Every block gets a one-line step comment | A block is one to five statements that do one thing. One blank line separates blocks. The first block of a function also gets a comment. This rule includes a one-statement body |
| Every branch, loop and exception handler is its own block | Each `if`, loop and `try` starts a new block with its own comment, and so does the statement after it. The comment says what the branch decides and what happens inside it |
| The guard after a call is its own block | A call and the check of its result are two steps, two comments: "Read the record", then "Return the failure if the read failed" |
| Every return is commented | Success and failure returns alike, each with a comment directly above it. A return inside a branch body of one or two statements is covered by the branch's comment |
| A loop or branch body with more than two statements gets a comment per step | The comment above the loop states what the sweep does. A body of one or two statements stays together under it |
| A catch block's comment states the fallback | It says what happens instead, not that the call failed |
| A function that is passed to a call follows the same rules | The body of a callback gets its own comments, also a body of one statement. The comment of the statement that holds the callback does not cover it |
| Each further condition of a branch has its own comment | An `else if` has its comment as the first line of its body. A last `else` with a body of one or two statements is covered by the comment of the branch |
| The statement that leaves a case has its own comment | In a multi-way branch such as `switch`, the `break` of a case has a comment directly above it. It counts as a statement of the case |
| A directive for a tool is not a step comment | A comment that gives an instruction to a linter or a compiler does not narrate the code. The step comment is above the directive |
| One blank line follows the function's documentation header | The first step comment opens the body after that blank line |

Test files keep the arrange, act, assert layout without step comments. A test name states what the test checks. Test doubles are code and follow every rule above.

---

## Mechanical Enforcement

The rule: **every language layer ships a step-comment checker that runs inside its lint command, and lint fails on any finding.**

The checker reads each function body. It reports any block whose first line has no comment immediately above it. Blocks include the first statement of a body, a statement after a blank line, a branch, a loop, and an exception handler. The statement after a branch, loop, or handler also starts a block. Each return outside a short branch body needs its own comment. The checker reports a documentation header with no blank line after it. It reports an `else if` body that does not start with a comment, and a `break` of a case with no comment above it. It does not count a directive for a tool as a comment.

The checker proves presence, not quality. A reviewer still judges what a comment says.

A compiler, test suite, and type checker do not see step comments. Without a checker, a translation to a new language or a generated file can violate the rule at once. The violation remains invisible until someone reads the code. The checker makes the rule a gate with no per-run cost.

Before you trust an empty result, prove that the checker reports a planted block with no comment. If a language layer has no checker, record the gap in its formatting document. Enforce the rule with a manual gate until the checker ships.

---

## Function Documentation Headers

The rule: **every public function carries a structured documentation header naming its purpose, parameters, and return shape.**

The header answers "what does this function expect, and what does it give back" without the reader entering the body. Combined with a consistent return envelope (see [Error Handling](error-handling.md)), the header makes every public function auditable from its signature block alone.

Headers follow the language's native documentation convention, such as JSDoc in JavaScript or docstrings in Python. Use the framework's fixed field order. Headers for private functions follow the same standard.

---

## Naming

The rule: **names are chosen for the reader who arrives with no context.** Full words over abbreviations, specific over generic, one term per concept across the whole codebase.

- Functions are verbs or verb phrases stating what they do (`createSession`, `validateConfig`), not what they are (`sessionHelper`, `configUtil`).
- A concept keeps one name everywhere. If the documentation calls it a loader, no file calls it a bootstrapper.
- Casing conventions per identifier kind (functions, constants, config keys, files) are fixed per language and never mixed within one.

---

## Prose Quality in Code

Comments, error messages, and documentation strings follow the prose standards for documentation. Use American English spelling and plain declarative sentences. Do not use filler vocabulary. Use standard hyphens instead of em dashes. [Documentation Authoring](documentation-authoring.md) gives the full rules, which also apply inside source files.

---

## Language Implementations

| Language | Document |
|---|---|
| JavaScript | [`languages/js/code-formatting.md`](../languages/js/code-formatting.md) |
