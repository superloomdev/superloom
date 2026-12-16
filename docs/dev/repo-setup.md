# Repository Setup (One-Time)

Use this guide to create the GitHub repository for the first time. The repository already exists at [github.com/superloomdev/superloom](https://github.com/superloomdev/superloom). **If you are a regular contributor, go directly to [`onboarding-git-account.md`](onboarding-git-account.md).**

## On This Page

- [GitHub Repository](#github-repository)
- [Step 1 - Add the Remote](#step-1-add-the-remote)
- [Step 2 - Push](#step-2-push)
- [Step 3 - Verify on GitHub](#step-3-verify-on-github)
- [Step 4 - Recommended Repository Settings (GitHub)](#step-4-recommended-repository-settings-github)
- [Repository `.gitignore` Convention](#repository-gitignore-convention)

---
## GitHub Repository

- **Organization:** superloomdev
- **Repository name:** superloom
- **URL:** https://github.com/superloomdev/superloom
- **Visibility:** Public
- **Description:** An opinionated Node.js framework with modular helper libraries, architecture guidelines, and a demo project. The same codebase runs on Docker and AWS Lambda.

When creating: **do not initialize with a README, .gitignore, or license** - the repository already has all of these.

---

## Step 1 - Add the Remote

```bash
git remote add origin git@github.com:superloomdev/superloom.git
```

If you have multiple GitHub accounts, override the remote to use your SSH alias (configured per [`onboarding-git-account.md`](onboarding-git-account.md)):

```bash
git remote set-url origin git@github-contrib:superloomdev/superloom.git
```

---

## Step 2 - Push

```bash
git push -u origin main
```

---

## Step 3 - Verify on GitHub

Go to https://github.com/superloomdev/superloom and confirm all files are present.

---

## Step 4 - Recommended Repository Settings (GitHub)

After the first push, configure the following under **Settings**:

- **Default branch:** `main`
- **Branch protection on `main`:**
  - Require pull request before merging
  - Require at least 1 approval
  - Disallow force pushes
- **Actions → General:** Allow GitHub Actions for CI/CD

---

## Repository `.gitignore` Convention

Every repository in the `superloomdev` org has **exactly one `.gitignore` file, at the repository root.** No per-module or per-subdirectory `.gitignore` files.

Git reads `.gitignore` files at every directory level and cascades rules down automatically. A root-level file already covers all subdirectories. Per-module files are therefore redundant, and worse, they imply intentional deviation from the root rules when there is none. This causes confusion and encourages drift.

**Rules:**

- The root `.gitignore` governs the entire repository - all modules, all subdirectories.
- Do not create a `.gitignore` inside any module, helper, or subdirectory.
- If you need a new pattern, add it to the root `.gitignore`. For example, add a pattern for a new type of generated artifact. Explain what the pattern covers in a comment.

**When you create a repository**, give it a root `.gitignore` for its purpose. This includes language-specific module repositories such as `js-helper-modules`. Such a repository usually adds language-specific patterns to the general patterns. A JS repository adds `node_modules/` and `package-lock.json`. A Python repository adds `__pycache__/` and `.venv/`.

Keep one file per repository, at its root. Do not add copies per module.
