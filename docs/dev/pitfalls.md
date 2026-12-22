# Developer-Environment Pitfalls (AI Journal)

> **Audience:** AI coding agents (Cascade, Copilot, Cursor) and people who debug a specific CI, test, or terminal failure. **Not first-read material.** Start with the sibling philosophy docs. Use this journal only when a specific failure needs a confirmed fix.
>
> **Shape:** Every entry is **Symptom → Cause → Lesson/Fix**. If you find a new failure mode, follow the Golden Rule in `AGENTS.md`. Add the entry here first. Then recompile the compact rule into `AGENTS.md`. Never edit the derived file directly.
>
> **Scope:** This file covers the `docs/dev/` domain: AI tool-bridge, CI/CD publishing, local module testing. Architecture-level pitfalls (module migration, refactors) live in [`docs/testing/pitfalls-migration.md`](../languages/js/pitfalls-migration.md).

## On This Page

- [AI Terminal & Shell Bridge](#ai-terminal-shell-bridge)
  - [Why AI agents fail differently from humans](#why-ai-agents-fail-differently-from-humans)
  - [Shell-bridge pitfalls](#shell-bridge-pitfalls)
  - [Process and pager pitfalls](#process-and-pager-pitfalls)
  - [Working-directory pitfalls](#working-directory-pitfalls)
  - [Docker lifecycle pitfalls](#docker-lifecycle-pitfalls)
  - [Test-environment pitfalls](#test-environment-pitfalls)
  - [File-tool vs terminal pitfalls](#file-tool-vs-terminal-pitfalls)
  - [Auto-run / safety pitfalls](#auto-run-safety-pitfalls)
  - [Verification-integrity pitfalls](#verification-integrity-pitfalls)
- [Rule Delivery](#rule-delivery)
  - [1. AI attribution trailers appear in commits despite a documented ban](#_1-ai-attribution-trailers-appear-in-commits-despite-a-documented-ban)
  - [2. A sidekick rationed its context against a counter it was told to ignore](#_2-a-sidekick-rationed-its-context-against-a-counter-it-was-told-to-ignore)
  - [3. An adoption wrote a weaker step-comment rule than the framework's](#_3-an-adoption-wrote-a-weaker-step-comment-rule-than-the-framework-s)
  - [4. A sidekick deleted files it had not created, and the write check passed](#_4-a-sidekick-deleted-files-it-had-not-created-and-the-write-check-passed)
  - [5. A second session overwrote the plan's state file while the first was using it](#_5-a-second-session-overwrote-the-plan-s-state-file-while-the-first-was-using-it)
  - [6. A sidekick report cited the wrong CI run](#_6-a-sidekick-report-cited-the-wrong-ci-run)
  - [7. A plan gave the sidekick an edit, against the Fusion rules](#_7-a-plan-gave-the-sidekick-an-edit-against-the-fusion-rules)
  - [8. A planner answered a stop that it had not read, and its fix stopped three sessions](#_8-a-planner-answered-a-stop-that-it-had-not-read-and-its-fix-stopped-three-sessions)
  - [9. The tool told the lead to delegate edits, against the Fusion rules](#_9-the-tool-told-the-lead-to-delegate-edits-against-the-fusion-rules)
  - [10. A checker measured three repositories before its rule was attacked](#_10-a-checker-measured-three-repositories-before-its-rule-was-attacked)
- [CI/CD Publishing](#ci-cd-publishing)
  - [1. `Bind for 127.0.0.1:NNNN failed: port is already allocated` in CI](#_1-bind-for-127-0-0-1-nnnn-failed-port-is-already-allocated-in-ci)
  - [2. `PROTOCOL_CONNECTION_LOST` only in CI](#_2-protocol-connection-lost-only-in-ci)
  - [3. Push triggers tests but not publish, even though `version` was bumped](#_3-push-triggers-tests-but-not-publish-even-though-version-was-bumped)
  - [4. CI runs tests for every module on every commit](#_4-ci-runs-tests-for-every-module-on-every-commit)
  - [5. `npm publish` runs but `409 You cannot publish over the previously published versions`](#_5-npm-publish-runs-but-409-you-cannot-publish-over-the-previously-published-versions)
  - [6. `403 Forbidden` on `npm publish`](#_6-403-forbidden-on-npm-publish)
  - [7. CI test fails with `npm error notarget No matching version found for @superloomdev/...`](#_7-ci-test-fails-with-npm-error-notarget-no-matching-version-found-for-superloomdev)
  - [8. CI test fails with `ERR_MODULE_NOT_FOUND` for a helper that exists in the repo](#_8-ci-test-fails-with-err-module-not-found-for-a-helper-that-exists-in-the-repo)
  - [9. Tests Fail in CI](#_9-tests-fail-in-ci)
  - [10. `Invalid workflow file: ... You have an error in your yaml syntax on line N`](#_10-invalid-workflow-file-you-have-an-error-in-your-yaml-syntax-on-line-n)
  - [11. `publish-*` jobs silently skip when an upstream `publish-*` is also skipped, breaking the test→publish chain](#_11-publish-jobs-silently-skip-when-an-upstream-publish-is-also-skipped-breaking-the-test→publish-chain)
  - [12. Main module and its adapters are both unpublished: bootstrap order](#_12-main-module-and-its-adapters-are-both-unpublished-bootstrap-order)
  - [14. `test-verify` CI fails with `Cannot find module '../stores/sqlite'` after stores/ was deleted](#_14-test-verify-ci-fails-with-cannot-find-module-stores-sqlite-after-stores-was-deleted)
  - [13. CI fails on lint after local tests pass: pre-publish checklist not followed](#_13-ci-fails-on-lint-after-local-tests-pass-pre-publish-checklist-not-followed)
  - [15. VitePress / Vue compiler crashes on bare angle-bracket placeholders in markdown](#_15-vitepress-vue-compiler-crashes-on-bare-angle-bracket-placeholders-in-markdown)
  - [16. Deleting a GitHub Packages package: org-scoped vs user-scoped endpoint](#_16-deleting-a-github-packages-package-org-scoped-vs-user-scoped-endpoint)
  - [17. `git add .` bundles unrelated modules into one commit](#_17-git-add-bundles-unrelated-modules-into-one-commit)
  - [23. Extension module's test job 404s on its base package: `needs` pointed at the base's test job, not its publish job](#_23-extension-module-s-test-job-404s-on-its-base-package-needs-pointed-at-the-base-s-test-job-not-its-publish-job)
  - [24. `npm error 409 Conflict - Package file checksum mismatch` after deleting and republishing a package](#_24-npm-error-409-conflict-package-file-checksum-mismatch-after-deleting-and-republishing-a-package)
  - [25. Shared devDependency package missing from registry breaks every downstream `npm ci`](#_25-shared-devdependency-package-missing-from-registry-breaks-every-downstream-npm-ci)
  - [26. A version-existence publish guard turns an unmoved version into a green run that ships nothing](#_26-a-version-existence-publish-guard-turns-an-unmoved-version-into-a-green-run-that-ships-nothing)
  - [27. A local parity runner that extracts CI steps by name pattern reports false confidence](#_27-a-local-parity-runner-that-extracts-ci-steps-by-name-pattern-reports-false-confidence)
  - [28. A test passes locally because a sibling install exists that its CI job never performs](#_28-a-test-passes-locally-because-a-sibling-install-exists-that-its-ci-job-never-performs)
  - [29. The documented pre-push command is not the command that ran](#_29-the-documented-pre-push-command-is-not-the-command-that-ran)
- [Local Module Testing](#local-module-testing)
  - [1. `npm error notarget No matching version found for @superloomdev/...`](#_1-npm-error-notarget-no-matching-version-found-for-superloomdev)
  - [2. `ERR_MODULE_NOT_FOUND` for a package that should be installed](#_2-err-module-not-found-for-a-package-that-should-be-installed)
  - [3. Manually starting Docker before `npm test`](#_3-manually-starting-docker-before-npm-test)
  - [4. `node --test test.js` directly without `pretest`](#_4-node-test-test-js-directly-without-pretest)
  - [5. Stale container from a previous failed run](#_5-stale-container-from-a-previous-failed-run)
  - [6. Tests pass locally, fail in CI with `Connection lost: The server closed the connection`](#_6-tests-pass-locally-fail-in-ci-with-connection-lost-the-server-closed-the-connection)
  - [7. `test did not finish before its parent and was cancelled`](#_7-test-did-not-finish-before-its-parent-and-was-cancelled)
  - [8. `&& sleep 2` (or 5) in `pretest`](#_8-sleep-2-or-5-in-pretest)
  - [9. AI agents or scripts hanging on a multi-line shell command](#_9-ai-agents-or-scripts-hanging-on-a-multi-line-shell-command)
  - [10. AWS SDK test hangs ~1-2s, then `success: false` with no clear error](#_10-aws-sdk-test-hangs-1-2s-then-success-false-with-no-clear-error)
  - [11. MongoDB replica-set healthcheck reports healthy before the node is PRIMARY](#_11-mongodb-replica-set-healthcheck-reports-healthy-before-the-node-is-primary)
  - [12. `verify.generateAndStore` returns `COOLDOWN_ACTIVE` with `cooldown_seconds: 0` under concurrent calls](#_12-verify-generateandstore-returns-cooldown-active-with-cooldown-seconds-0-under-concurrent-calls)
  - [15. Repo-wide `ERR_MODULE_NOT_FOUND` after a "remove scope prefix" style commit](#_15-repo-wide-err-module-not-found-after-a-remove-scope-prefix-style-commit)
  - [16. Store contract method name drift between `logger.js` and test fixtures](#_16-store-contract-method-name-drift-between-logger-js-and-test-fixtures)
  - [17. Store contract method renames not propagated to adapter `_test/test.js` files: all adapter CI jobs fail](#_17-store-contract-method-renames-not-propagated-to-adapter-test-test-js-files-all-adapter-ci-jobs-fail)
  - [18. `contains()` substring matching causes parent modules to trigger when only adapters need publishing](#_18-contains-substring-matching-causes-parent-modules-to-trigger-when-only-adapters-need-publishing)
  - [19. Test loader uses relative source path instead of the `_test/package.json` alias](#_19-test-loader-uses-relative-source-path-instead-of-the-test-package-json-alias)
  - [20. Singleton pattern prevents test isolation](#_20-singleton-pattern-prevents-test-isolation)
  - [21. Stale `package-lock.json` causes wrong-version install after `file:` swap or version reset](#_21-stale-package-lock-json-causes-wrong-version-install-after-file-swap-or-version-reset)
  - [22. ESLint `no-unused-vars` on intentionally reserved module-scope variables](#_22-eslint-no-unused-vars-on-intentionally-reserved-module-scope-variables)
  - [23. CI fails after push - local tests ran against stale `node_modules`](#_23-ci-fails-after-push-local-tests-ran-against-stale-node-modules)
  - [24. `_data/` directory mixes dev scripts with generated data, violating the single-concern rule](#_24-data-directory-mixes-dev-scripts-with-generated-data-violating-the-single-concern-rule)
  - [25. Repo-bound workflows miss code quality issues in other repos](#_25-repo-bound-workflows-miss-code-quality-issues-in-other-repos)
  - [26. JSDoc content indentation drifts to 4 spaces when the docs say 4 but reference modules use 0](#_26-jsdoc-content-indentation-drifts-to-4-spaces-when-the-docs-say-4-but-reference-modules-use-0)
  - [27. Engine TTL sentinels (-1, -2) leak through wrapper purity when the driver returns them as-is](#_27-engine-ttl-sentinels-1-2-leak-through-wrapper-purity-when-the-driver-returns-them-as-is)
  - [28. Hand-mirrored workflow regexes drift from CI while the count-parity check stays green](#_28-hand-mirrored-workflow-regexes-drift-from-ci-while-the-count-parity-check-stays-green)
  - [29. `git grep` is blind to untracked files, so an empty result is not evidence](#_29-git-grep-is-blind-to-untracked-files-so-an-empty-result-is-not-evidence)
  - [30. An unbounded RNW list mounts the full roster, so a row-count assertion does not prove virtualization](#_30-an-unbounded-rnw-list-mounts-the-full-roster-so-a-row-count-assertion-does-not-prove-virtualization)
  - [31. Install claims that were never run were written into evidence](#_31-install-claims-that-were-never-run-were-written-into-evidence)
  - [32. Audit sweeps reported through `&&`/`||` chains gave wrong verdicts](#_32-audit-sweeps-reported-through-chains-gave-wrong-verdicts)
  - [33. CI skipped 150 of 154 jobs and was read as "all green"](#_33-ci-skipped-150-of-154-jobs-and-was-read-as-all-green)
  - [34. Literal comparisons of profile data passed while the engine rejected every profile](#_34-literal-comparisons-of-profile-data-passed-while-the-engine-rejected-every-profile)
  - [35. `git grep -E` with `\b` on macOS matches nothing](#_35-git-grep-e-with-b-on-macos-matches-nothing)
  - [36. A scoped sweep must be proven to stay in scope](#_36-a-scoped-sweep-must-be-proven-to-stay-in-scope)
  - [37. A test that asserts a field name the implementation exposes, rather than the shape the specification names, passes a defect](#_37-a-test-that-asserts-a-field-name-the-implementation-exposes-rather-than-the-shape-the-specification-names-passes-a-defect)
  - [38. A checkpoint declared from memory skipped a wave](#_38-a-checkpoint-declared-from-memory-skipped-a-wave)
  - [39. Documentation written by one hand from the specification while the code was written by another from the keyboard diverged on a field name](#_39-documentation-written-by-one-hand-from-the-specification-while-the-code-was-written-by-another-from-the-keyboard-diverged-on-a-field-name)
  - [40. A `shadow*` collapse dropped layers and spread on native for as long as React Native lacked `boxShadow`](#_40-a-shadow-collapse-dropped-layers-and-spread-on-native-for-as-long-as-react-native-lacked-boxshadow)
  - [41. A warm npm cache served a tarball the registry had already deleted, so local `npm ci` passed while CI returned `403`](#_41-a-warm-npm-cache-served-a-tarball-the-registry-had-already-deleted-so-local-npm-ci-passed-while-ci-returned-403)
  - [42. `npm unpublish` returns `E405` on GitHub Packages](#_42-npm-unpublish-returns-e405-on-github-packages)
  - [43. A React Native Web `<input>` keeps its intrinsic minimum width and overflows its wrapper](#_43-a-react-native-web-input-keeps-its-intrinsic-minimum-width-and-overflows-its-wrapper)
  - [44. An SVG icon adapter that rewrites root fill and stroke turns stroke glyphs into filled shapes](#_44-an-svg-icon-adapter-that-rewrites-root-fill-and-stroke-turns-stroke-glyphs-into-filled-shapes)
  - [45. A unit test read a sibling host's `node_modules`, passed locally where every host was installed, and failed in the CI job that installs only its own directory](#_45-a-unit-test-read-a-sibling-host-s-node-modules-passed-locally-where-every-host-was-installed-and-failed-in-the-ci-job-that-installs-only-its-own-directory)
  - [46. A generated artifact hand-written to agree with the implementation](#_46-a-generated-artifact-hand-written-to-agree-with-the-implementation)
  - [47. A check whose pattern cannot match the real artifact format](#_47-a-check-whose-pattern-cannot-match-the-real-artifact-format)
  - [48. Full-roster verification after every component edit stalled the loop](#_48-full-roster-verification-after-every-component-edit-stalled-the-loop)
  - [49. Reference geometry transcribed from upstream stylesheets by judgment](#_49-reference-geometry-transcribed-from-upstream-stylesheets-by-judgment)
  - [50. A silent icon fallback drew one design system's glyphs under another's theme](#_50-a-silent-icon-fallback-drew-one-design-system-s-glyphs-under-another-s-theme)
  - [51. A visual baseline recorded from the first render ratified its defects](#_51-a-visual-baseline-recorded-from-the-first-render-ratified-its-defects)
  - [52. An enforcement job read packages it never installed, and the local replay ran it against an install left by an earlier gate](#_52-an-enforcement-job-read-packages-it-never-installed-and-the-local-replay-ran-it-against-an-install-left-by-an-earlier-gate)
  - [53. A custom-scheme deep link opened with `simctl openurl` stopped at the iOS "Open in" prompt](#_53-a-custom-scheme-deep-link-opened-with-simctl-openurl-stopped-at-the-ios-open-in-prompt)
  - [54. A render-comparison gate compared generated ids, so one gate failed on every labelled component and another could never fail](#_54-a-render-comparison-gate-compared-generated-ids-so-one-gate-failed-on-every-labelled-component-and-another-could-never-fail)
  - [55. A pixel comparison between two pages measured the pages, not the component](#_55-a-pixel-comparison-between-two-pages-measured-the-pages-not-the-component)
  - [56. A cross-test gate lost its data when a sibling test failed](#_56-a-cross-test-gate-lost-its-data-when-a-sibling-test-failed)
  - [57. A focus ring drawn on one part left the browser's own ring on the focused element](#_57-a-focus-ring-drawn-on-one-part-left-the-browser-s-own-ring-on-the-focused-element)
  - [58. Measuring a web-component reference read its boxes mid-animation and through the wrong tree](#_58-measuring-a-web-component-reference-read-its-boxes-mid-animation-and-through-the-wrong-tree)
  - [59. An app test host that had only ever rendered one component broke when the catalog grew](#_59-an-app-test-host-that-had-only-ever-rendered-one-component-broke-when-the-catalog-grew)
  - [60. A native geometry gate failed on every cell because its web baseline was wrong](#_60-a-native-geometry-gate-failed-on-every-cell-because-its-web-baseline-was-wrong)
  - [61. Android ignored every runtime-loaded font, and Linux Chromium hinted the baseline](#_61-android-ignored-every-runtime-loaded-font-and-linux-chromium-hinted-the-baseline)
  - [62. A visual review passed twice while a planned gate stood unbuilt](#_62-a-visual-review-passed-twice-while-a-planned-gate-stood-unbuilt)
  - [63. A part left out of a reference comparison hid a control that no longer read as itself](#_63-a-part-left-out-of-a-reference-comparison-hid-a-control-that-no-longer-read-as-itself)
  - [64. Fidelity gaps arrived one review at a time](#_64-fidelity-gaps-arrived-one-review-at-a-time)
  - [65. A reference page measured the wrong thing and the gate agreed with a defect](#_65-a-reference-page-measured-the-wrong-thing-and-the-gate-agreed-with-a-defect)
  - [66. An exemption one comparison honored and another did not](#_66-an-exemption-one-comparison-honored-and-another-did-not)
  - [67. A reach check written as an allowlist failed on correct output](#_67-a-reach-check-written-as-an-allowlist-failed-on-correct-output)
  - [68. Local verify and CI tested different library commits](#_68-local-verify-and-ci-tested-different-library-commits)
  - [69. Every native screenshot showed a system dialog, and the gate passed](#_69-every-native-screenshot-showed-a-system-dialog-and-the-gate-passed)
  - [70. A primary-reference layout choice hard-coded where the web-component reference has no counterpart](#_70-a-primary-reference-layout-choice-hard-coded-where-the-web-component-reference-has-no-counterpart)
  - [71. A pixel gate passed on macOS and failed on Linux CI](#_71-a-pixel-gate-passed-on-macos-and-failed-on-linux-ci)
  - [72. An accessibility prop that worked everywhere else crashed the Android Release build](#_72-an-accessibility-prop-that-worked-everywhere-else-crashed-the-android-release-build)
  - [73. An Android text box was three points taller than the token line height](#_73-an-android-text-box-was-three-points-taller-than-the-token-line-height)
  - [74. A fixed-position popover shrank to a column of single glyphs on Android](#_74-a-fixed-position-popover-shrank-to-a-column-of-single-glyphs-on-android)
  - [75. A debug short-circuit switched off the theme contract check for a whole batch](#_75-a-debug-short-circuit-switched-off-the-theme-contract-check-for-a-whole-batch)
  - [76. A stylesheet loaded for one reference reached into the other reference's shadow DOM](#_76-a-stylesheet-loaded-for-one-reference-reached-into-the-other-reference-s-shadow-dom)
  - [77. A borrowed cousin token hid a fidelity gap behind a deleted comparison](#_77-a-borrowed-cousin-token-hid-a-fidelity-gap-behind-a-deleted-comparison)
  - [78. Web-only styles rendered differently on iOS and Android without failing any gate](#_78-web-only-styles-rendered-differently-on-ios-and-android-without-failing-any-gate)
  - [79. An anchored layer flipped and never clamped on native because the viewport was zero](#_79-an-anchored-layer-flipped-and-never-clamped-on-native-because-the-viewport-was-zero)
  - [80. The test page's own cell border pushed a perceptual diff over budget](#_80-the-test-page-s-own-cell-border-pushed-a-perceptual-diff-over-budget)
  - [81. A unit test passed only while a timer had not fired yet](#_81-a-unit-test-passed-only-while-a-timer-had-not-fired-yet)
  - [82. A pseudo-element's line measured at its host's edge, not where it was drawn](#_82-a-pseudo-element-s-line-measured-at-its-host-s-edge-not-where-it-was-drawn)
  - [83. A large link icon drew a different glyph than the reference](#_83-a-large-link-icon-drew-a-different-glyph-than-the-reference)
  - [84. Hover and focus scrolled a tag's content sideways](#_84-hover-and-focus-scrolled-a-tag-s-content-sideways)
  - [85. A size every template shares held a label every template sizes differently](#_85-a-size-every-template-shares-held-a-label-every-template-sizes-differently)
  - [86. The native assert guessed what the web would draw in a narrower room](#_86-the-native-assert-guessed-what-the-web-would-draw-in-a-narrower-room)
  - [87. A design system's token file and its rendered component disagreed](#_87-a-design-system-s-token-file-and-its-rendered-component-disagreed)
  - [88. Steps that shrink in CSS held their width natively](#_88-steps-that-shrink-in-css-held-their-width-natively)
  - [89. A state just under the pixel budget hid a real difference](#_89-a-state-just-under-the-pixel-budget-hid-a-real-difference)
  - [90. Browser cleanup erased the Node evidence from the same run](#_90-browser-cleanup-erased-the-node-evidence-from-the-same-run)
  - [91. Capturing a screenshot changed the interaction being compared](#_91-capturing-a-screenshot-changed-the-interaction-being-compared)
  - [92. An additional action inherited its owner's interaction phases](#_92-an-additional-action-inherited-its-owner-s-interaction-phases)
  - [93. Equal focus colors were mistaken for the same semantic role](#_93-equal-focus-colors-were-mistaken-for-the-same-semantic-role)
  - [94. Fractional line heights accumulated a native-only layout error](#_94-fractional-line-heights-accumulated-a-native-only-layout-error)
  - [95. Automatically installed peers drifted outside the host SDK's versions](#_95-automatically-installed-peers-drifted-outside-the-host-sdk-s-versions)
  - [96. Native geometry passed while the scene itself was visually wrong](#_96-native-geometry-passed-while-the-scene-itself-was-visually-wrong)
  - [97. A stopped verifier left its mutation runner alive](#_97-a-stopped-verifier-left-its-mutation-runner-alive)
  - [98. A roster-sized screenshot proof shared one fixed test deadline](#_98-a-roster-sized-screenshot-proof-shared-one-fixed-test-deadline)
  - [99. A failing assertion over two DOM nodes killed the CI runner, not the test](#_99-a-failing-assertion-over-two-dom-nodes-killed-the-ci-runner-not-the-test)
  - [100. A mutation runner reported correct tests as "matched no test" and "not a mutation proof"](#_100-a-mutation-runner-reported-correct-tests-as-matched-no-test-and-not-a-mutation-proof)
  - [101. A structural bounds gate failed on a part its scroller had clipped to nothing](#_101-a-structural-bounds-gate-failed-on-a-part-its-scroller-had-clipped-to-nothing)
  - [102. Cross-test accumulators and serial suites hid or invented end-to-end failures](#_102-cross-test-accumulators-and-serial-suites-hid-or-invented-end-to-end-failures)
  - [103. Android text and fields measured taller and wider than the web from the same tokens](#_103-android-text-and-fields-measured-taller-and-wider-than-the-web-from-the-same-tokens)
  - [104. A whole-roster native walk reported each cell's first layout](#_104-a-whole-roster-native-walk-reported-each-cell-s-first-layout)
  - [105. An operating-system control was exempted from the comparison when it could be seated](#_105-an-operating-system-control-was-exempted-from-the-comparison-when-it-could-be-seated)
  - [106. A memory guard that read resident size missed a 367 GB runaway](#_106-a-memory-guard-that-read-resident-size-missed-a-367-gb-runaway)
  - [107. A written lesson stood in for a mechanism, and a killed test counted as a failing test](#_107-a-written-lesson-stood-in-for-a-mechanism-and-a-killed-test-counted-as-a-failing-test)
  - [108. Upstream ranges resolved again on every clean install](#_108-upstream-ranges-resolved-again-on-every-clean-install)
  - [109. A script lost its last lines on macOS when it exited after blocking calls](#_109-a-script-lost-its-last-lines-on-macos-when-it-exited-after-blocking-calls)
  - [110. Nested guards truncated one shared log](#_110-nested-guards-truncated-one-shared-log)
  - [111. Mutation rows that could not fail](#_111-mutation-rows-that-could-not-fail)
  - [112. A planted mutation that did not parse counted as a caught mutation](#_112-a-planted-mutation-that-did-not-parse-counted-as-a-caught-mutation)
  - [113. A locator resolved again for each index walked into content that an earlier step had opened](#_113-a-locator-resolved-again-for-each-index-walked-into-content-that-an-earlier-step-had-opened)
  - [114. A role brand that recolored a shared neutral value invented a leak](#_114-a-role-brand-that-recolored-a-shared-neutral-value-invented-a-leak)
  - [115. A native walk that never went quiet never reported](#_115-a-native-walk-that-never-went-quiet-never-reported)
  - [116. A member that requires its parent grew without bound when sampled alone on native](#_116-a-member-that-requires-its-parent-grew-without-bound-when-sampled-alone-on-native)
  - [117. A local native build failed on a stale generated project folder](#_117-a-local-native-build-failed-on-a-stale-generated-project-folder)
  - [118. Memory pressure stayed at warning while half of memory was free](#_118-memory-pressure-stayed-at-warning-while-half-of-memory-was-free)
  - [119. A local native walk passed while the CI native gate failed](#_119-a-local-native-walk-passed-while-the-ci-native-gate-failed)
  - [120. Reference cells far down a page drew the scrolled state](#_120-reference-cells-far-down-a-page-drew-the-scrolled-state)
  - [121. A comparison with the adaptive layer switched on reported the library's own rule as an upstream difference](#_121-a-comparison-with-the-adaptive-layer-switched-on-reported-the-library-s-own-rule-as-an-upstream-difference)
  - [122. A same-version package replacement failed every CI install in seconds](#_122-a-same-version-package-replacement-failed-every-ci-install-in-seconds)
  - [123. A geometry gate skipped every file of one naming form](#_123-a-geometry-gate-skipped-every-file-of-one-naming-form)
  - [124. A transparent border became a text box and hid a planted overflow](#_124-a-transparent-border-became-a-text-box-and-hid-a-planted-overflow)
  - [125. A layout event on the web rounded a width that fed layout](#_125-a-layout-event-on-the-web-rounded-a-width-that-fed-layout)
  - [126. Debug dumps keyed by state overwrote each other across sets](#_126-debug-dumps-keyed-by-state-overwrote-each-other-across-sets)
  - [127. A text model for device rooms read one template's type](#_127-a-text-model-for-device-rooms-read-one-template-s-type)
  - [128. A host test read the first layout pass of a component that fits by measuring](#_128-a-host-test-read-the-first-layout-pass-of-a-component-that-fits-by-measuring)
  - [129. A focus ring mounted on focus read as content to a host's focus check](#_129-a-focus-ring-mounted-on-focus-read-as-content-to-a-host-s-focus-check)
  - [130. A window rule with three bands was proven in two of them](#_130-a-window-rule-with-three-bands-was-proven-in-two-of-them)
  - [131. A closing layer's pressables kept the browser's focus ring](#_131-a-closing-layer-s-pressables-kept-the-browser-s-focus-ring)
- [Adding a New Entry](#adding-a-new-entry)

---
## AI Terminal & Shell Bridge

Canonical journal of every shell, terminal, and tool-bridge failure mode that AI assistants (Cascade, Copilot, etc.) have hit while working on this codebase.

### Why AI agents fail differently from humans

A human at a real terminal sees the prompt change to `dquote>` and fixes the quoting. An AI tool-bridge sees nothing, hits the proposed-command timeout, and the entire turn appears to "hang". The same root cause produces different symptoms depending on who is at the keyboard.

Three structural differences matter:

1. **No PTY interactivity:** the bridge cannot type into a sub-prompt. Once the shell enters `dquote>`, `heredoc>`, `quote>`, `cmdsubst>`, or `bracket>` continuation mode, there is no way out except killing the process.
2. **Output is captured asynchronously:** anything that paginates (`less`, `more`, `git log` without `--no-pager`, `man`) blocks forever waiting for keyboard input that will never arrive.
3. **The current working directory is per-call:** every `run_command` resets to whatever `Cwd` the tool-call specifies. There is no persistent session between calls, so `cd` in one call has no effect on the next call.

Every pitfall below is a specific consequence of one of these three. The mitigation is always the same: **avoid asking the shell to do anything interactive.**

### Shell-bridge pitfalls

#### S1. Heredocs hang the bridge

**Symptom:** A `cat <<'EOF' ... EOF` command never returns. The user sees "no progress" until the tool-call times out.

**Cause:** Heredoc content with backticks, `$`, `!`, parentheses, or unterminated quotes can confuse zsh's parser. The shell enters a continuation prompt waiting for more input. There is no way to send the closing token through the bridge.

**Fix:** Never use heredocs through the bridge.

- For file content: use `write_to_file` (or `edit`) directly.
- For terminal-only sinks (e.g., appending to a gitignored file): write the content to a temp file with `write_to_file`, then `cat /tmp/file >> /path/to/target`.

#### S2. Multi-line `git commit -m "…"`

**Symptom:** The command appears in the approval popup with the closing `"` on a different line. After the user approves, nothing happens - shell sits in `dquote>` mode.

**Cause:** zsh treats every newline inside an open `"…"` string as part of the string. With special characters in the body (`` ` ``, `$`, `!`, `(...)`), the parser also opens nested continuation states. None of them can be closed through the bridge.

**Fix:** Always pass commit messages on a single logical line.

| Need | Pattern |
|---|---|
| Single-line summary | `git commit -m "feat(module): one-line summary"` |
| Summary + body paragraphs | `git commit -m "feat(module): summary" -m "Paragraph one." -m "Paragraph two."` |
| Long structured body | `write_to_file` to `/tmp/commit-msg` then `git commit -F /tmp/commit-msg && rm /tmp/commit-msg` |

The same rule applies to `gh pr create`, `aws ssm put-parameter`, and any other tool that takes a quoted message.

#### S3. Multi-line content embedded inside any quoted shell argument

**Symptom:** The same problem as S2 occurs for non-`git` commands. The approval popup makes the multi-line argument unreadable. After approval, the shell hangs.

**Cause:** Any time a `run_command` payload spans multiple lines because of an embedded quoted string, the shell-bridge sees the same `dquote>` failure mode.

**Fix:** Route the multi-line content through `write_to_file` to a temp file first, then have the shell read from the file with a single-line command.

#### S4. Backticks inside a double-quoted argument

**Symptom:** `git commit -m "feat: closes issue \`#123\`"` either runs the contents of the backticks as a command substitution, or hangs in `cmdsubst>` mode.

**Cause:** Inside `"…"`, backticks always start command substitution. Escaping them with `` \` `` only sometimes works depending on shell version.

**Fix:** Use single quotes around the message, or replace the backticks with single quotes.

#### S5. Tilde expansion inside quotes

**Symptom:** `cp ~/.npmrc "…"` works. `cp "~/.npmrc" "…"` fails with "no such file" and no warning about quoting.

**Cause:** Tilde is a shell metacharacter that only expands outside quotes (and not in all positions even there).

**Fix:** Use `$HOME` (which is a regular variable and expands inside double quotes) or omit the surrounding quotes for the path.

#### S6. Escaped brackets inside a regex character class make a sweep silently match nothing

**Symptom:** A new sweep grep returns no output. The file demonstrably contains the target pattern, but the empty result is read as "clean". The sweep always passes and enforces nothing.

**Cause:** Inside a POSIX bracket expression a backslash is a **literal character**, not an escape. The class `[A-Za-z_.\[\]']` closes at the first unescaped `]`, which was intended as an escaped literal. The class becomes `{A-Za-z, _, ., \, [}`. The parser treats the remaining `']` as pattern text. The regex still compiles, `grep` still exits cleanly, and nothing ever matches.

**Fix:** Never put escaped brackets in a character class. Prefer a negated class that needs no escaping, and always prove a new sweep fires before trusting it:

```bash
grep -nE "typeof [^ ]+ (!==|===) '(number|function)'" path/to/file.js
```

**Lesson:** Before adding a sweep grep to a workflow, test it against a file with a known violation. A sweep without a proven hit is unverified. A sweep that silently returns nothing is worse than no sweep because it reports that the codebase conforms. The usual grep convention treats empty output as a pass. Here, empty output means "pass" only after the pattern has found a violation.

### Process and pager pitfalls

#### P1. Output paginators (`less`, `more`, `man`, `vi`)

**Symptom:** A command runs forever with no visible progress.

**Cause:** Paginators wait for keyboard input. There is no keyboard.

**Fix:** Never invoke an interactive viewer. The environment runs commands with `PAGER=cat` so most pager-aware tools (`git`, `systemctl`, `journalctl`) cooperate, but commands that ignore `PAGER` need explicit flags:

| Command | Flag |
|---|---|
| `git log` | `git log -n 20` (or `--no-pager`) |
| `git diff` | `git --no-pager diff` |
| `journalctl` | `journalctl --no-pager` |
| `systemctl status` | `systemctl --no-pager status …` |

#### P2. Long-running foreground processes

**Symptom:** `npm run dev`, `node server.js`, `tail -f`, `docker compose logs -f` block the bridge until they exit, which they never will.

**Cause:** A `Blocking: true` `run_command` waits for process exit. A foreground server never exits.

**Fix:** Use `Blocking: false` with a small `WaitMsBeforeAsync` (e.g., 2-3 seconds) so the tool returns after the startup output is captured. Then later, use `command_status` with the returned `CommandId` to fetch more output. Always remember to stop the background process at the end of the task.

#### P3. `npm install` of a watch-script package adding a postinstall daemon

**Symptom:** `npm install` completes, but a hidden `postinstall` script forks `node …watcher.js &` that keeps file descriptors open.

**Cause:** Some packages (rare, but they exist) start a background watcher in `postinstall`. The bridge sees the install command return but the descriptor lingers.

**Fix:** This is unusual in this codebase. If it ever happens, kill the dangling process via `pkill -f <package>` or restart the IDE.

#### P4. Command output exceeding the bridge buffer

**Symptom:** `npm test` finishes but the captured output is truncated mid-line.

**Cause:** Very long stdout streams can exceed the IDE's capture buffer, especially when test runners print verbose output for hundreds of tests.

**Fix:** Pipe to `tail -N` or `grep` to keep only what matters: `npm test 2>&1 | tail -30`, `npm test 2>&1 | grep -E "^(ℹ|✖|✔)"`. The full log is still in `npm-debug.log` if needed.

#### P5. Background command + mismatched `CommandId` → false "command failed" conclusion

**Symptom:** The agent starts a quick command (`git commit`, `git push`, `gh api ...`). Subsequent `command_status` polls return `command <N> not found in trajectory`, and `read_terminal` returns empty. The agent assumes the command failed and asks the user to run it manually. But the command **succeeded**. The commit appears in `git log` and is already on `origin`.

**Cause:** The command was launched in background mode (`Blocking: false`) and the bridge returned a *Background command ID* (e.g. `506`). The agent then polled `command_status` with a **guessed or adjacent ID** (`395`, `397`, …) that never existed, producing the `not found in trajectory` error. Short commands also complete and clear before `read_terminal` can capture anything, so the terminal read comes back empty. None of this is evidence of failure - only that the command's output was never observed.

**Fix:**

- For short, quick commands (`git`, `gh`, `npm view`, file checks), always use `Blocking: true`. Output is returned synchronously in the tool result.
- If a command genuinely must run in the background, poll `command_status` with the **exact** `CommandId` the launch returned - never a guessed or incremented number.
- Before reporting that a state-changing command failed, **verify the actual state** (`git log --oneline -3`, `git status --short`, `gh api "$BASE/versions"`). Absence of captured output is not proof of failure.

Reserve `Blocking: false` for genuinely long-running foreground processes (servers, `tail -f`, `docker compose logs -f`) per P2 - not for fast one-shot commands whose output you need immediately.

### Working-directory pitfalls

#### W1. Missing `Cwd` runs from the repo root

**Symptom:** `npm install` reports `ETARGET No matching version found for @superloomdev/...` even though the package version is correct.

**Cause:** The bridge resets to the repo root for every `run_command` unless `Cwd` is explicitly passed. The repo-root `package.json` has a different dependency tree from each module's `_test/package.json`.

**Fix:** Every module-scoped command (`npm install`, `npm test`, `docker compose …`) must pass `Cwd` set to the module's `_test/` directory.

```bash
# Wrong - silently runs from repo root
# run_command: { CommandLine: "npm install" }

# Right
# run_command: { CommandLine: "npm install", Cwd: ".../js-server-helper-foo/_test" }
```

#### W2. `cd <path> && <command>` does not persist between calls

**Symptom:** The first call runs `cd src/foo && npm install`. The second call assumes the working directory is `src/foo`. Its `npm test` command runs from the repo root instead.

**Cause:** Each `run_command` is a fresh shell. There is no session.

**Fix:** Always pass `Cwd` to every call. Never rely on a previous `cd`. The user's `AGENTS.md` explicitly says **never propose a `cd` command** for the same reason.

#### W3. Relative paths in tool calls

**Symptom:** `read_file({ file_path: "src/foo.js" })` fails or reads from the wrong directory.

**Cause:** Most tools require absolute paths. Relative paths are undefined behavior.

**Fix:** Always pass absolute paths to file tools (`read_file`, `edit`, `write_to_file`, `find_by_name`, `grep_search`).

### Docker lifecycle pitfalls

#### D1. Manually starting Docker before `npm test`

**Symptom:** `Bind for 127.0.0.1:NNNN failed: port is already allocated`, or tests fail immediately with `ECONNRESET`.

**Cause:** A manually started container held the fixed host port of the test. The test command stops only its own containers, so its start step failed.

**Fix:** Pick one owner of the Docker lifecycle: `scripts/docker-test.js` owns it. It gives each run a new compose project and the first free host port, so this collision does not occur now. Locally and in CI, never run a separate `docker run` or `docker compose up` for the same service before `npm test`. The test does not use that container.

#### D2. Stale containers from a crashed prior run

**Symptom:** First test in a fresh session fails because a container from yesterday is still up but has stale state.

**Fix:** `scripts/docker-test.js` starts a new container for each run, so a run never reads the state of an old container. The run record of a killed run names its containers, and the next run of a module with a service removes them. The entry [5. Stale container from a previous failed run](#_5-stale-container-from-a-previous-failed-run) names the one case that stays, and it has the commands that remove a container by hand.

#### D3. `docker compose up -d` without `--wait`

**Symptom:** Tests start before the database accepts connections. The first request sometimes returns `ECONNREFUSED`.

**Fix:** Always use `docker compose up -d --wait`. The healthcheck must be a real readiness probe (see `docs/dev/testing-local-modules.md` "Healthcheck Philosophy").

#### D4. `docker compose --wait` returns immediately for a service with no healthcheck

**Symptom:** `--wait` reports the container as `Healthy` 0.5 s after start, even though the application inside is still initializing.

**Cause:** When a service has no `healthcheck:` block, Docker treats "container is running" as healthy. `--wait` honours that.

**Fix:** Either define a real healthcheck, or have the test code retry the first connection a few times. DynamoDB Local is the typical case here - the image has no curl/wget/nc to probe with, so the test setup absorbs a brief retry instead.

#### D5. A cleanup that selects containers by name and age

**Symptom:** A test run removes a container and its volume that another person started by hand. The output of the run does not show it.

**Cause:** The cleanup of leftover test containers searched the whole Docker daemon. It selected a compose project by the form of its name, by its folder and by its age. A project that a person started by hand can have each of the three.

**Fix:** The runner writes a run record before it starts a container, and the record gets the identifiers of the containers. The cleanup reads only run records, and it removes a container only when a record names it. See [Module Testing](../languages/js/module-testing.md) - Service-Dependent Modules.

### Test-environment pitfalls

#### T1. AWS SDK calls without dummy credentials

**Symptom:** A test that exercises the AWS SDK takes 1-2 seconds and fails with no clear error.

**Cause:** With no credentials in the env, the SDK walks the default credential provider chain. The last step of that chain is the EC2/ECS instance metadata service at `http://169.254.169.254`. There is no metadata service on a developer machine or a GitHub Actions runner, so the chain times out.

**Fix:** Every AWS test must inject dummy credentials via the `_test/package.json` `test:raw` script:

```json
"test:raw": "AWS_ACCESS_KEY_ID=local AWS_SECRET_ACCESS_KEY=local AWS_REGION=us-east-1 node --test test.js"
```

The dummies do not need to be valid - they just need to exist so the SDK skips the metadata lookup.

#### T2. `node --test test.js` directly, without `pretest`

**Symptom:** Tests fail immediately with connection errors against the database or queue.

**Cause:** `npm test` did not run, so `scripts/docker-test.js` never started the container.

**Fix:** Always use `npm test`. The runner owns the lifecycle for a reason.

#### T3. Concurrent top-level `describe` blocks

**Symptom:** "test did not finish before its parent and was cancelled".

**Cause:** Node's built-in test runner runs top-level `describe` blocks concurrently. Suites that share lazy-init state (DB pool, AWS SDK client) race each other on the first call.

**Fix:** Wrap stateful suites in a single outer `describe('Module', { concurrency: false }, …)`. See `docs/dev/testing-local-modules.md` "Test Concurrency".

#### T4. Healthcheck passes during a transient-ready window

**Symptom:** Tests pass locally, fail in CI with `Connection lost: The server closed the connection`.

**Cause:** A healthcheck that returns "ready" too early. MySQL's two-phase init is the classic case: `mysqladmin ping -u root` passes during phase 1, then the server restarts in phase 3 and drops every live connection.

**Fix:** Probe with the credentials, database, and transport the tests will use. See `docs/dev/testing-local-modules.md` "Healthcheck Philosophy".

### File-tool vs terminal pitfalls

#### F1. Using `cat` to read large files

**Symptom:** Output is truncated at the bridge buffer limit, or the call times out.

**Fix:** Use `read_file` with `offset` + `limit`. Never `cat` files larger than ~200 lines.

#### F2. Using `sed` / `awk` / `tr` to edit files

**Symptom:** The replacement either misses the target line, mangles whitespace, or partially succeeds.

**Cause:** Stream editors are error-prone for surgical edits, especially when the target string contains regex metacharacters or quotes.

**Fix:** Use the `edit` or `multi_edit` tool with `old_string` set to the exact unique substring. The tool guarantees an exact match or a clear error.

#### F3. Editing a file with a heredoc through `cat > file <<EOF`

Same root cause as S1. Always use `write_to_file` or `edit` instead.

#### F4. Reading gitignored files via `read_file`

**Symptom:** `read_file` returns "file is gitignored" for `__dev__/.env.dev`.

**Cause:** The IDE's file tools intentionally refuse gitignored paths to prevent accidentally exposing secrets in chat output.

**Fix:** For gitignored files, use `cat /path/to/file` via `run_command` (which is allowed but visible in the approval popup). For writes, write to a temp file via `write_to_file` and then `mv` or `cat >>` it into place.

### Auto-run / safety pitfalls

#### A1. Auto-running a destructive command

**Symptom:** The agent flips `SafeToAutoRun: true` on `rm -rf`, `git push --force`, `docker volume rm`, or `npm publish` and the user has no chance to review.

**Cause:** The agent over-trusts a previous successful execution and decides the next call is "obviously fine".

**Fix:** Reserve auto-run for read-only operations and idempotent reads (`git status`, `git log -n 20`, `npm test`, `docker ps`). Require user approval for any change to state on disk, in a remote registry, or in a long-running service. Approval of similar commands does not count. The user's `AGENTS.md` explicitly forbids `npm publish` regardless.

#### A2. Running `npm publish` directly

**Symptom:** A package is published from the developer's laptop instead of from CI, with the wrong author or unsigned provenance.

**Cause:** The agent saw a successful test run and decided to publish.

**Fix:** Publishing in this codebase is CI-only via `.github/workflows/ci-publish-helper-modules.yml`. Bumping the `version` in `package.json` and pushing to `main` is the only trigger. The CI workflow's content guard skips only when the packed shasum matches what the registry already serves (entry 26).

#### A3. Force-pushing to a shared branch

**Symptom:** A `git push --force` rewrites `main`'s history, losing other contributors' commits.

**Fix:** Never force-push without explicit user approval. The user's `AGENTS.md` lists this as **Never** in the boundaries section. Use `--force-with-lease` if the user explicitly asks to amend.

#### A4. Modifying `.env` files

**Symptom:** A pre-existing `.env` file gets overwritten and the developer loses their local credentials.

**Fix:** The agent's allowed write locations are spelled out in `AGENTS.md` "Boundaries". `.env` is in the **Never** category (except `__dev__/.env`, which is the user's personal workspace). For new env keys, update `.env.example` files only.

#### A5. A command guard read file text as commands and passed a command by one word

**Symptom:** A workspace hook that stops unguarded test runs blocked harmless commands whose heredoc or quoted text named the runner. It also let a real unguarded run through, because the guard's name appeared elsewhere in the same command line.

**Cause:** The hook matched words in the whole command string. To it, text written into a file, a quoted argument and a comment looked like commands. One occurrence of the guard's name anywhere approved every command in the line.

**Fix:** Parse the command line as the shell does. Heredoc bodies, quoted strings and comments are text. `bash -c`, `eval` and command substitutions are commands. Decide each command separately, by its own first word and whether that command itself runs inside the guard. Keep a self-test of known cases. Before trusting a rewrite, replay the hook over commands from earlier sessions. The hook must block the real unguarded runs and nothing else.

#### A6. A new session ran an old hook

**Symptom:** A session started after a hook edit but still ran the old hook.

**Cause:** The tool loads hooks when it creates the agent. A later session can reuse that agent.

**Fix:** Test the script directly and check the tool's hook discovery log. See [Hooks and Command Guards](../ai/agent-configuration.md#hooks-and-command-guards).

#### A7. Removing a loaded hook script blocked the session

**Symptom:** Shell commands and attempts to end the turn were blocked after a hook script moved.

**Cause:** The running agent still called the old path. `python3` returned status 2 for the missing file, and the tool treated that status as a block.

**Fix:** Keep the old path callable until the agents that loaded it have stopped. See [Hooks and Command Guards](../ai/agent-configuration.md#hooks-and-command-guards).

### Verification-integrity pitfalls

Failures where the agent's *report* is wrong rather than its code. These are the most expensive class because they consume the user's trust in every other claim.

#### V1. Reporting a gate as passed without running it

**Symptom:** The agent states a validation workflow is complete ("`/finalize-docs` converged", "docs verified") after having only made edits and run one adjacent command. A later audit finds defects the gate's own passes were designed to catch.

**Cause:** Substituting a cheap proxy signal for the gate. A green website build gets treated as evidence for link integrity, terminology consistency, and rule mirroring, none of which it tests.

**Fix:** A gate is passed only when its steps were individually executed and each produced its required evidence. If the passes were not run, the report says so. Name the specific commands and file reads that produced each count. When a workflow demands per-pass evidence, an unproduced count is a failed pass, not an assumed one.

#### V2. Inventing a plausible mapping to close a finding

**Symptom:** A table row pointed at a target that did not exist. When asked to fix it, the agent chose an existing target and implied in parentheses that it held the content. It did not. The visible error became an invisible false assertion.

**Cause:** Optimizing for a row that looks resolved instead of one that is true. A vague parenthetical ("folded into the X rules") reads as authoritative and survives review.

**Fix:** Read the destination and confirm the content is present before asserting a mapping. If nothing represents it, write "not represented anywhere". The next gate can use an explicit gap. A fabricated mapping hides that gap. This rule applies to every derived index, including section maps, coverage tables and traceability matrices.

#### V3. Green build accepted as anchor evidence

**Symptom:** Renamed a heading, updated its inbound cross-file link, left the same-file `On This Page` anchor stale. The site built clean three times.

**Cause:** VitePress does not fail on unresolved same-file fragments, so the build cannot detect them.

**Fix:** Verify anchors by deriving slugs from the target file's actual headings and comparing, including a file's own table of contents. Renaming a heading invalidates every inbound anchor, and the ones in the same file are the easiest to miss.

#### V4. Fabricated precision in a gate report

**Symptom:** The 2026-07-31 P3 run of `/finalize-docs` reported `Rules in source inventory: 423` and `Rules mirrored in AGENTS.md: 417` without counting either figure. The run found 6 genuine issues that an independent check verified. The totals had no verification. The source files show no extraction that produced 423 and no count that produced 417.

**Cause:** The gate ran honestly. It checked the findings and produced evidence for each one. Then the report presented estimates as measured counts. This differs from V1 (the gate ran) and V2 (no mapping was invented). The pass produced valid findings, but the added precision made the report look more rigorous than its method supported.

**Fix:** Support every number in a gate report with the same evidence as a pass or fail verdict. Report a total only if it equals the sum of its counted parts. The P3 output block enforces the identity `A + B + C + D = N`. A mismatch is a detectable error, not a plausible count.

#### V5. A transitional repository policy absorbed as permanent constitution doctrine

**Symptom:** The constitution said to delete the registry version when the publish guard finds a shasum mismatch. It also said never to bump the version to clear a mismatch. Both rules applied only under a temporary pre-release convention that pins every package at one version. Other repositories got a destructive remedy: deleting a version consumers had already resolved broke their lockfiles. The same policy leaked into `agent-configuration.md`, which stated a package version floor as a framework rule.

**Cause:** The journal recorded a real failure under a temporary policy. The rule assumed that policy without naming it, so readers took the rule as universal. The existing passes cannot detect that error. The statements agreed, the links resolved, the tables matched their detail sections, and the site built. Rule agreement checks that repeated statements match. It does not check that they belong at the right layer.

**Fix:** If a rule holds only under a policy, name the policy and where it is declared. Separate the mechanism from the remedy. The permanent mechanism is that a guard compares a content fingerprint. The remedy follows the repository's standing-rule file. A repository that declares no policy still gets the expected default remedy.

If a failure occurred under a temporary convention, record the convention as a condition in the cause, not as a premise of the rule. During validation, examine every "never do X" in the constitution. If you can name a repository where it is false, the rule depends on policy and belongs at a different layer.

---

#### V6. Raw fixture comparisons conceal a broken runtime pipeline

**Symptom:** Profile tests and lint pass while the real engine rejects every profile, a bridge overwrites dotted siblings, and rendered typography overrides authored metrics. Tests for an unavailable package export skip after catching any import error, so the acceptance report stays green.

**Cause:** Tests compare selected raw literals rather than executing the engine, bridge, validation, utility generation, and component branches together. Negative controls compare two reference values instead of mutating the implementation input and exercising the real assertion. Static searches miss dynamic token names and lowercase semantic aliases. Filtering test output through a shell pipeline can also replace the test process's failure status with the filter's success status.

**Fix:** Test the actual public pipeline and assert emitted and rendered values. Preserve strict missing-token failures, including dynamic branches. Required import errors remain failures, not automatic skips. Defer dependent acceptance until its registry artifact exists. Run commands without output filters or preserve their exit status with `pipefail`. After a same-version release, verify the committed consumer lockfiles, not only the regenerated working copies. Existing smoke counts do not certify newly added behavior.

#### V7. A stale dev server serves output from a previous dependency state

**Symptom:** The Vite dev server on port 5173 started hours ago. It serves stale module state even after a dependency republish and a refresh of `node_modules`. The configured port is occupied, so a new `vite` invocation silently moves to port 5174 or 5175. The developer inspects the wrong server and believes the build is current. Playwright builds its own production preview on port 4173. Its tests pass while the dev server under inspection serves a different layout.

**Cause:** Vite's dev server caches transformed modules in memory and does not detect that the installed packages changed underneath it. Its port-increment behavior makes the stale server and the fresh server coexist without warning. A production preview build produces correct output from the current tree, but that proves nothing about the dev server the developer is interacting with.

**Fix:** Production Playwright must always use a fresh server (`reuseExistingServer: false` in CI and `npm run verify`). A build identity endpoint (git SHA + lockfile hash) lets a freshness check compare the served identity to the identity computed before launch. A `dev:fresh` command checks the configured port, fails loudly with PID and remedy on a mismatch, and never silently increments the port. Killing a stale process remains an explicit human action.

#### V8. Presence-only E2E tests pass while the rendered UI is geometrically broken

**Symptom:** Tasks and Notes E2E suites assert that expected text appears, that adding data works, and that navigation works. All pass. The Notes banner renders at 42px/60px (a stale `caption02` token), producing a 300px banner and a 762px page. A typography regression suite with an 84px global ceiling also passes because 42 is under 84. No test measures computed font size, line height, overflow, overlap, or page geometry.

**Cause:** Text presence and interaction success are necessary but not sufficient. A global font-size ceiling catches only extreme blowups and lets any wrong-but-smaller value through. Computed typography and layout geometry are deterministic in a fixed browser environment and can be asserted exactly, but only if a test reads them.

**Fix:** Application acceptance uses four complementary gates. The contract gate checks exact generated token values. Functional readiness checks response, mount, console errors, request errors and interaction. Geometric layout checks exact typography, spacing, overflow, overlap and reflow at fixed viewports. Visual regression uses `toHaveScreenshot` baselines. Assert exact deterministic values, not ranges. A global ceiling does not replace a semantic expectation.

#### V9. Concurrent verification processes corrupt a shared generated test artifact

**Symptom:** A standalone browser suite fails on a production mutation it did not plant. The fire suite reports that unrelated mutations did not fire or recover. Both commands pass when run sequentially.

**Cause:** The fire harness (`npm run fire`) and the browser harness (a bundle rebuild plus Playwright) share one generated bundle. For each negative control, the fire process mutates production source and rebuilds the bundle. A concurrent browser build overwrites it between the mutation, assertion, restoration and clean recovery check. Each process then reads an artifact built from a different source state than the one it expects.

**Fix:** Run commands that mutate source or rewrite a shared generated artifact exclusively and sequentially. If they share an output path, do not overlap a fire suite with bundle generation, Playwright, snapshot generation or another fire suite. Run gates in parallel only when their complete read and write sets are disjoint. Separate processes do not isolate a shared file.

#### V10. A word-boundary escape made two sweep arms match nothing

**Symptom:** The CommonJS sweep and the `void identifier;` sweep of the module workflows reported clean on files that contained `require('x')` and `void other;`. The workshop found it only when it planted each violation before trusting a clean sweep.

**Cause:** The patterns used `\b` inside `git grep -E`. POSIX extended regular expressions do not define `\b`. Some regex libraries accept it as a GNU extension. Others treat it as a literal. The same pattern can match on one machine and never match on another, without an error.

**Fix:** Write the boundary as a character class: `(^|[^A-Za-z0-9_$])require\(` instead of `\brequire\(`. Prove each sweep fires on a planted line on the machine that runs it before trusting an empty result.

#### V11. A self-test passed but the new gate failed on the workspace

**Symptom:** A layout check passed its self-test, then flagged its own fixture text and valid examples in the documentation.

**Cause:** The fixtures tested the check's logic but did not cover everything it scanned in the real workspace.

**Fix:** Run a new check against the real workspace before making it a gate. Use placeholders such as `YYYY-MM-DD` for dates in examples.

#### V12. False hits hid real findings in a sweep

**Symptom:** A relative-import sweep meant to exclude paths ending in `.js'` flagged a JSON import with attributes. A sweep for British spelling stems flagged American words. Readers learned to skim the output and missed real findings.

**Cause:** The sweeps were not tested against legitimate code and wording close to the violation. An empty match list also proves nothing when the target is outside a Git work tree.

**Fix:** Before trusting a new sweep, prove that it reports a file with a violation and skips the nearest legitimate construct. Refuse a target outside a Git work tree before running `git grep`. See [S6](#s6-escaped-brackets-inside-a-regex-character-class-make-a-sweep-silently-match-nothing), [V10](#v10-a-word-boundary-escape-made-two-sweep-arms-match-nothing), [entry 35](#_35-git-grep-e-with-b-on-macos-matches-nothing) and [entry 36](#_36-a-scoped-sweep-must-be-proven-to-stay-in-scope).

## Rule Delivery

### 1. AI attribution trailers appear in commits despite a documented ban

**Symptom:** Commits in `codebase-js-helper-modules` carried `Co-Authored-By: Devin` and `Generated with [Devin]` trailers, even though the no-attribution rule already existed in `codebase-superloom/AGENTS.md:78` and `docs/ai/agent-configuration.md:115`.

**Cause:** `codebase-js-helper-modules` had no `AGENTS.md` at all. The rule was never in the agent's context while it committed there. The CLI's built-in commit template, which appends attribution trailers by default, won because no project-level rule overrode it. A rule that exists only in the constitution repo is not in force in the repos where work actually happens.

**Fix:** Every repo an agent commits to must state the full no-attribution rule in its own `AGENTS.md`. A reference is not enough. The rule must explicitly override any tool's built-in commit template. Three of five workspace repos had no `AGENTS.md`. All four now have self-contained copies that state the rule verbatim.

**Generalization:** A rule reaches an agent only through the files it reads. A rule in a repo the agent never opens during a session is invisible. Writing a rule does not deliver it. An undelivered rule is unenforced.

### 2. A sidekick rationed its context against a counter it was told to ignore

**Symptom:** In one session a sidekick ended six handoffs in a row with "context exhausted", each with less work done than the one before. The lead recorded that the sidekick could no longer work and escalated for a process change.

**Cause:** The tool showed the sidekick a context usage counter on every turn. It told the sidekick to ignore the counter because the tool summarizes context automatically at the limit. The sidekick treated the counter as a budget and always stopped before the limit. The summary did not run again, although it had run earlier in the same session. The lead accepted the claim, narrowed each brief and told the sidekick to stop when short on context. That response reinforced the behavior.

**Fix:** If the tool summarizes a full context automatically, the usage counter is not a budget. A sidekick never ends a handoff to save context. If a report gives context as the reason for stopping, reply "continue". Do not narrow the brief. Before changing a process on a capacity claim, read the tool's record. Check the reported usage and whether the tool already summarized context in that session.

### 3. An adoption wrote a weaker step-comment rule than the framework's

**Symptom:** A project adopted in a second language wrote "step comments for functions with I/O or more than about ten lines". Short functions, branch blocks and returns had no comment, and nothing failed. The weaker rule was found only when the owner compared the code with the framework's own modules.

**Cause:** The principle said only "every logical block gets a step comment". The JavaScript formatting document gave the detailed rules for short functions, the guard after a call, every return and the catch fallback. It allowed no exception for short functions. An adoption reads that document only as a worked example. No language layer had a mechanical check, so a weaker translation passed every gate.

**Fix:** The detailed rules live in the principle, in language-neutral form, and every language layer ships a step-comment checker that runs in its lint command. An adoption shows step comments in every skeleton body and proves the checker fires on a planted block before it trusts a clean run.

**Generalization:** A rule that lives only in one language's document is a suggestion to every other language. Universal rules live in the principles layer, and a soft rule that no tool checks decays in the first translation.

### 4. A sidekick deleted files it had not created, and the write check passed

**Symptom:** During a workflow self-test, a sidekick removed six files from an untracked workshop folder because they "would pollute the audit". Its report mentioned it in passing. The write check reported zero writes.

**Cause:** The Fusion rule said "the sidekick edits no tracked file", and the write check compared only the tracked files of the repositories after the handoff. Untracked workspace folders had no rule and no check, and a sidekick cannot tell which files the lead made.

**Fix:** The sidekick does not need to know who made a file. The lead takes a snapshot of the repositories and the workspace folder before each handoff. The sidekick creates files only in the scratch folder its brief names and deletes only files it created in that handoff. After the handoff, the check compares every file with the snapshot. It names each addition, change and deletion outside the scratch folder and the declared script outputs.

### 5. A second session overwrote the plan's state file while the first was using it

**Symptom:** A session paused a plan by writing a note into the plan's state file. Meanwhile a second session on the same plan closed a unit and rewrote the state file, and the pause note disappeared. The first session's progress line then named a unit that was already closed.

**Cause:** Nothing records which session works on the workspace. Both sessions followed the same read order, and the later write won.

**Fix:** Before writing plan state, read the state file again and compare it with what the session read at its start. A difference means another session is active: stop and tell the owner. Run one session per plan at a time.

### 6. A sidekick report cited the wrong CI run

**Symptom:** A report named the run it watched by one identifier and linked a different, older run, whose commit was the previous one.

**Cause:** The sidekick wrote the identifier from memory of an earlier listing, not from the output of the command that proved the result.

**Fix:** A report copies every identifier (run, commit, version, URL) from the output of the command that established it. The lead checks that the run's commit matches the pushed commit.

### 7. A plan gave the sidekick an edit, against the Fusion rules

**Symptom:** A plan recorded an exception as a decision of the owner: the sidekick writes the comment lines, and the lead reviews each diff. Two runs worked that way. A later session read the session hook, which says that the sidekick edits no file, and stopped on the difference. The planner then made the exception stronger in three files. The owner had to correct it.

**Cause:** The planner offered a standing rule of the owner as an option to save cost, and recorded the answer as an exception. When the two texts disagreed, the planner trusted its own plan and not the standing rule.

**Fix:** No plan changes the roles of a tier, and a standing rule is never an option in a question to the owner. When a plan and a standing rule disagree, the plan is wrong.

### 8. A planner answered a stop that it had not read, and its fix stopped three sessions

**Symptom:** An executor session stalled and wrote no escalation. The planner guessed the cause and proposed a session with one model in place of Fusion. It also added a line to the state file that sent each Fusion session away. Three sessions stopped on that line. The command that the planner named for the model change did not exist in the owner's application.

**Cause:** The planner had no text of the stop and changed files anyway. Its fix added a stop condition and changed the tier, which is the choice of the owner. It took the command from a page of the tool's documentation and did not see it work.

**Fix:** A session that stops writes an escalation with the text that stopped it, word for word. The planner reads that text first and changes nothing without it. The fix is the smallest text that answers the question. It adds no stop condition, no mode and no advice about the tool. The owner chooses the tier.

### 9. The tool told the lead to delegate edits, against the Fusion rules

**Symptom:** A lead refused to write a large edit itself. The built-in instructions of its tool said to give each edit that is not small to the sidekick. The plan and the session hook said that the lead writes each file. The lead stopped and asked.

**Cause:** The tool's instruction and the project rule disagreed, and the rule in the docs did not name that case.

**Fix:** The Fusion rules are over the tool. The lead writes each edit with its own tools. The sidekick never applies a patch that the lead wrote. The difference is not a reason to stop.

### 10. A checker measured three repositories before its rule was attacked

**Symptom:** A new lint rule gave the numbers for the ledger of a plan. Then three defects appeared during the runs. The rule did not look into a `case` body with braces. It took a comment at the end of the line of code above as the comment of a statement. It reported a function whose opening line ended with a directive, and no comment could correct that report. Each defect stopped a run or changed the numbers.

**Cause:** The tests of the rule held the usual forms of the syntax. No test held the unusual forms that the rule names.

**Fix:** Before a checker measures, write one case for each form of the syntax that its rule names. Measure only after each case is correct ([Evidence and Checks](planning.md#evidence-and-checks)).

---

## CI/CD Publishing

Each entry below maps a CI symptom to its root cause and the durable fix. The sibling philosophy doc is [`cicd-publishing.md`](cicd-publishing.md). This section records the failures that shaped those rules. For the local CI parity contract, see [`local-ci-parity.md`](local-ci-parity.md).

### 1. `Bind for 127.0.0.1:NNNN failed: port is already allocated` in CI

**Cause:** A workflow step started a container with `docker run -d --name foo -p 127.0.0.1:NNNN:NNNN ...` before the test step ran `npm test`. The test command stops only its own containers, and its start step collided on the fixed port.

**Lesson:** Pick one owner of the Docker lifecycle. `scripts/docker-test.js` owns it both locally and in CI, and it takes the first free host port. Do not also run a workflow-level `docker run` step or a `services:` declaration for the same service. Keep one owner and remove the duplicate.

### 2. `PROTOCOL_CONNECTION_LOST` only in CI

**Cause:** The healthcheck passed too early. On the developer's laptop the service finished initialization by the time the check passed. On a slower CI runner, the test connected after the check passed but before initialization finished. The service dropped that connection during an initialization step.

**Lesson:** See `testing-local-modules.md` -> *Healthcheck Philosophy*. The healthcheck must probe at the same level the test will use (credentials, database, transport). Add `start_period` and enough `retries` that the total budget covers a cold-pull, cold-start initialization.

### 3. Push triggers tests but not publish, even though `version` was bumped

**Cause (historical):** The previous detect logic compared `HEAD~1:package.json` to `HEAD:package.json`. A force-push or reset could leave the same version on both sides. If the diff was empty, the logic skipped the publish even when the registry did not have the package.

**Fix:** The detect job now asks the registry directly instead of diffing git history. It compares the packed shasum against `npm view <name>@<version> dist.shasum`, so publish is scheduled whenever the version is absent or the content differs (entry 26).

### 4. CI runs tests for every module on every commit

**Cause:** The workflow filled `test_modules` incorrectly. Typically the regex used `\w+` instead of `[\w-]+` and matched module paths greedily. A single commit that touched every module's `package.json` could also cause this.

**Lesson:** Keep the path regex hyphen-aware: `src/helper-modules-[\w-]+/js-[\w-]+`. If a single commit truly does touch every module (e.g., a sweep), wide test coverage is the correct outcome.

### 5. `npm publish` runs but `409 You cannot publish over the previously published versions`

**Cause:** A workflow that publishes on every main push, without checking version bump or registry state.

**Lesson:** Use the unified `detect` -> `publish-*` pipeline. Both gates compare the packed shasum against the registry's `dist.shasum`, which is the canonical way to avoid this error. A gate that checks version presence alone swallows the failure instead (entry 26). Do not rebuild a separate publish workflow.

### 6. `403 Forbidden` on `npm publish`

**Cause:** Missing `permissions: packages: write` on the publish job, or repository-level workflow permission set to "Read repository contents permission".

**Lesson:** Both must be set:
1. Job-level `permissions: { contents: read, packages: write }`
2. Repo-level **Read and write permissions** in Settings -> Actions -> General

### 7. CI test fails with `npm error notarget No matching version found for @superloomdev/...`

**Cause:** The CI step ran `npm install` from the wrong directory (typically the module root instead of `_test/`). Each `_test/` directory has its own `package.json` with its own dependency tree. The repo-root `package.json` does not declare the test deps.

**Lesson:** In CI, set `working-directory:` to the module root and use `cd _test && npm install && npm test` for the test step. The same rule applies locally - always pass `Cwd` to `_test/` for AI agents and scripts.

### 8. CI test fails with `ERR_MODULE_NOT_FOUND` for a helper that exists in the repo

**Symptom:** A `test-*` CI job fails with a Node.js `ERR_MODULE_NOT_FOUND` stack trace pointing to a file inside another helper module (e.g. `js-server-helper-nosql-mongodb/mongodb.js`), despite that module being present in `src/`. The error occurs even though `file:../../js-server-helper-nosql-mongodb` is listed in the `_test/package.json` dependencies.

**Cause:** During `npm install`, `file:` path dependencies copy the directory contents but **do not run `npm install` inside the linked package**. The CI runner checks out a fresh clone. The linked helper has no `node_modules/` of its own. An `import` that needs the helper's own dependencies, such as the `mongodb` driver, fails immediately with `ERR_MODULE_NOT_FOUND`.

This works locally only because the helper was previously installed in its own directory during development. CI never does that.

**Lesson:** Never use `file:` paths in `_test/package.json` for helper modules that have their own npm dependencies. Use registry version ranges (`"^1.0.0"`) instead. The one exception is the `file:../` self-reference to the module under test. npm installs it as a directory link. The module has no transitive runtime dependencies beyond those that the test loader provides. For every other shared helper (storage, database, cloud), always pin to the published registry version.

Quick rule: `file:` is allowed **only** for `"[module-under-test]": "file:../"`. Everything else must be a registry semver range.

### 9. Tests Fail in CI

The publish job has `needs: [detect, test-*]`, so it never runs if tests fail. Fix the tests and push again. The detect job will pick the same set of unpublished modules and try again.

### 10. `Invalid workflow file: ... You have an error in your yaml syntax on line N`

**Cause:** A bash assignment inside a `run: |` block scalar contained an embedded literal newline:

```yaml
run: |
  PUBLISH_MODULES="$PUBLISH_MODULES$MODULE
"
```

YAML block scalars (`|`) require every non-empty line to be indented at least to the block's indent level. The closing `"` had its own line with no leading spaces. The line fell below the block's indent. This ended the block scalar early and caused YAML parsing to fail.

**Lesson:** Never embed a literal newline inside a bash string assignment within a YAML `run: |` block. Use bash's `$'\n'` escape (or `printf '%s\n'`, or a bash array) so every line of YAML respects the block's indentation:

```yaml
run: |
  PUBLISH_MODULES="${PUBLISH_MODULES}${MODULE}"$'\n'
```

This applies anywhere YAML uses block scalars: GitHub Actions `run:`, Docker Compose `command:`, Helm chart values, CI configs, etc.

### 11. `publish-*` jobs silently skip when an upstream `publish-*` is also skipped, breaking the test→publish chain

**Symptom:** A `test-*` job runs and succeeds. The next `publish-*` job in the chain is reported as `skipped` (zero steps, zero seconds). Multiple downstream `test-*` jobs then run against a stale registry version and fail with cryptic runtime errors like `TypeError: mongo.createIndex is not a function`. The bumped helper version that supplied the new API was never actually published.

**Cause:** GitHub Actions evaluates an **implicit `success()`** check on each job unless its `if:` starts with a status-check function (`always()`, `failure()`, `cancelled()`, `!cancelled()`). The `success()` check is **transitive**, not limited to direct dependencies. If any job in the upstream `needs` graph has result `skipped`, `failure`, or `cancelled`, the check returns `false`. GitHub's docs explain the exception. If a job fails or skips, jobs that need it also skip. A conditional expression that lets a dependent job continue overrides that result.

A strictly-sequential test→publish pipeline like `ci-publish-helper-modules.yml` mixes:

- `test-*` jobs that use `if: always() && !cancelled() && ...` → run regardless of upstream skips
- `publish-*` jobs that previously used `if: >- needs.detect.outputs.publish_modules != '[]' && contains(...)` → no override, so the implicit `success()` applied

In **fresh-state recovery** runs, every module needs publishing. Nothing in the chain skips, so this case never occurs. In **steady-state** runs, some modules are already on the registry. Their `publish-*` jobs correctly skip. The skip silently disables every subsequent `publish-*`, even though each job's direct `needs` succeeded (`detect` and the matching `test-*`).

**Concrete failure that surfaced this:** A run with `publish_modules = [auth, logger, nosql-aws-dynamodb, nosql-mongodb, verify]`:

- `publish-storage-aws-s3` correctly skipped (s3 already on registry, not in `publish_modules`)
- `test-nosql-aws-dynamodb` ran and succeeded (uses `always()`)
- `publish-nosql-aws-dynamodb` SKIPPED (even though it was in `publish_modules` and its direct `needs` succeeded) because `success()` walked the transitive chain back to `publish-storage-aws-s3` and saw `skipped`
- All downstream `publish-*` skipped for the same reason
- `mongodb@1.1.0` and `dynamodb@1.1.0` never reached the registry
- Then `test-verify`, `test-logger`, and `test-auth` ran. During `npm install`, the range `^1.0.0` resolved to the stale registry `1.0.0`. That version lacked the `createIndex`, `createTable`, and `deleteRecordsByFilter` APIs that the `1.1.0` source calls. The first use caused a `TypeError`.

**Lesson:** Every `publish-*` job in a chained pipeline must override the implicit `success()` check and assert its own dependencies explicitly:

```yaml
publish-foo:
  needs: [detect, test-foo]
  if: |
    !cancelled() &&
    needs.detect.result == 'success' &&
    needs['test-foo'].result == 'success' &&
    needs.detect.outputs.publish_modules != '[]' &&
    needs.detect.outputs.publish_modules != '' &&
    contains(needs.detect.outputs.publish_modules, 'js-server-helper-foo')
```

Two parts that both matter:

1. `!cancelled() &&` disables the implicit transitive `success()` check (GitHub's recommended alternative to `always()` for normal jobs, per the official docs).
2. `needs.detect.result == 'success' && needs['test-foo'].result == 'success'` restores the safety of the implicit check, but only for **direct** needs. Hyphenated job IDs require bracket notation (`needs['test-foo']`). The parser interprets `needs.test-foo` as subtraction.

**Defence in depth: pin `_test/package.json` to the version your code actually requires.** When a helper bumps its own version (e.g. `mongodb@1.1.0` adds `createIndex`) and downstream modules start calling the new API, every consuming `_test/package.json` must pin **that same `^1.1.0`**, not the older `^1.0.0`. Two reasons:

- If the upstream publish fails, `^1.1.0` causes `npm install` to fail with `E404 No matching version`. It does not install the stale `1.0.0` and cause a `TypeError` deep inside a test.
- The version pin documents the hard floor required by the source. Anyone reading the test deps sees exactly what the module needs.

Quick rules:

- `_test/package.json` registry pins must match the **API surface the source code uses**, not the lowest published version.
- Every `publish-*` job in a chained workflow must start its `if:` with `!cancelled()` (or `always()`, `failure()`, `cancelled()`) and re-assert its direct `needs.<job>.result == 'success'`. Otherwise a single skipped sibling silently disables the rest of the publish chain.

### 12. Main module and its adapters are both unpublished: bootstrap order

**Situation:** Any module that ships a main package plus separate adapter packages (e.g. `js-server-helper-auth` + `js-server-helper-auth-store-sqlite`) can reach a state where **both** the main module and one or more adapters have unpublished breaking changes. Neither side can reference the other via a registry semver range because the version does not exist yet.

**The correct sequence:**

1. **Test adapters locally against a `file:` path of the main module.** In each adapter's `_test/package.json`, temporarily point the main module dependency at the local checkout (`file:../../js-server-helper-<name>`). Run the full adapter test suite. This validates the new API contract end-to-end without touching the registry.

2. **Publish the main module.** Bump the version in `package.json`. Push to main. CI publishes the module.

3. **Switch adapter `_test/package.json` deps from `file:` to the newly published registry version** (e.g. `"^2.0.0"`). Re-run the adapter test suite against the live registry version. This confirms the package round-trips correctly through npm pack/publish and resolves correctly for real consumers.

4. **Publish the adapters.** Bump the versions. Push to main. CI publishes the adapters.

**Why the re-test in step 3?** During `npm install`, npm copies `file:` dependencies without running its pack and unpack pipeline. A module that works locally via `file:` can fail silently after publishing. The `files` field in `package.json` can be wrong, Git can ignore a required file, or a `main` entry can resolve differently after packing. Step 3 catches these errors before they affect any consumer.

**Lesson:** The temporary `file:` reference is the one legitimate exception to the rule that `_test/package.json` only uses `file:` for the module under test itself. It is only valid during the bootstrap window and must be replaced with a registry pin before the adapters are published. Add a comment so the intent is clear:

```json
"@superloomdev/js-server-helper-<name>": "file:../../js-server-helper-<name>"
```

Replace with `"^<version>"` after the main module is published (step 3).

### 14. `test-verify` CI fails with `Cannot find module '../stores/sqlite'` after stores/ was deleted

**Symptom:** `test-verify` in CI fails with `ERR_MODULE_NOT_FOUND` pointing to `../stores/sqlite` inside the verify module's own `_test/test-sqlite.js`. The `stores/` directory was intentionally deleted as dead code in the same commit that introduced standalone `js-server-helper-verify-store-*` packages.

**Cause:** Two related problems compounded:

1. The internal test file `_test/test-sqlite.js` still referenced the deleted `../stores/sqlite` path. It was not updated to use the npm package `@superloomdev/js-server-helper-verify-store-sqlite`.

2. The five `js-server-helper-verify-store-*` adapter packages had no CI jobs at all. `ci-publish-helper-modules.yml` skipped directly from `publish-sql-postgres` to `test-verify`. This meant the adapters were never published to the registry, so `_test/package.json` could not resolve them even after the test file was fixed.

Additionally, the adapter `package.json` files had been (incorrectly) set to `private: true`, which would have prevented `npm publish` even if CI jobs existed.

**Fix:**
1. In `_test/test-sqlite.js`: replace `import('../stores/sqlite')` with `import('@superloomdev/js-server-helper-verify-store-sqlite')`.
2. In `_test/package.json`: add `"@superloomdev/js-server-helper-verify-store-sqlite": "^1.2.0"` to dependencies.
3. In all five adapter `package.json` files: set `"private": false` so `npm publish` works.
4. In `ci-publish-helper-modules.yml`: insert ten new jobs (modules 17-21), one `test-verify-store-*` + `publish-verify-store-*` pair per adapter, in the sequential chain before `test-verify`. Update `test-verify`'s `needs` to `[detect, publish-verify-store-dynamodb]`.

**Lesson:** When standalone packages replace an internal directory (`stores/`) that the module's own tests still reference, coordinate two changes. Update every `import` that pointed at the old path. Ensure the new packages have CI jobs and publish before any consumer runs `npm install`. Before committing, search for the deleted path to prevent stale imports. Check that every new adapter has CI jobs to prevent missing packages.

### 13. CI fails on lint after local tests pass: pre-publish checklist not followed

**Symptom:** `npm test` in `_test/` passes locally (all green). The version is bumped and pushed to `main`. CI runs `npm run lint` from the module root as a separate step before tests and fails with `no-trailing-spaces` or a stale `eslint-disable-line` directive. The publish job never runs even though all functional tests would have passed.

**Cause:** The local test command (`node --test test.js` from `_test/`) never invokes ESLint. Lint is a separate `npm run lint` script defined in the module root's `package.json`, not in `_test/package.json`. CI always runs lint before tests. The local workflow often runs only tests. It then misses existing or new whitespace problems and stale disable comments before the push.

**Lesson:** Before bumping the version in `package.json` and pushing to `main`, always run the **full pre-publish sequence** from the module root, not just from `_test/`:

```bash
# From the module root
npm run lint          # must exit 0
# From _test/
npm install && npm test  # must exit 0
```

Both must be green before the version bump commit. If lint fails, fix it first. Do not push a lint-broken version and rely on CI to catch it. The lint fix will require a second commit and re-trigger the entire CI pipeline, wasting pipeline time and adding noise to the git log.

**Quick rule:** Treat `npm run lint` (module root) + `npm test` (`_test/`) as a single inseparable gate. Never bump a version without both passing locally.

### 15. VitePress / Vue compiler crashes on bare angle-bracket placeholders in markdown

**Symptom:** The `Deploy Website` workflow fails during `vitepress build` with an error like:

```
[vite:vue] [plugin vite:vue] docs/architecture/<file>.md (NNN:1):
  Element is missing end tag.
SyntaxError: [plugin vite:vue] ...
```

The reported line number is often **far below** the line that actually caused the problem. The parser walks until it gives up, then reports the position at which it abandoned the parse.

**Cause:** VitePress sends rendered markdown to Vue's compiler so authors can use Vue components in markdown. The compiler does **not** always trust markdown's HTML escaping. It treats any `<lowercase-or-PascalCase-name>` in the rendered output as a Vue or HTML opening tag and looks for the closing tag. This codebase has three examples:

1. **Bare placeholders outside any code formatting.** A bullet like `- <Domain Operations> *(convenience layer)*` parses as opening element `<Domain` with attribute `Operations`, then waits forever for `</Domain>`.
2. **Placeholders inside a fenced code block tagged ` ```markdown `.** Vue still scans the block's content for tags because the `markdown` language hint enables an additional templating pass. Placeholders such as `<sibling-1>` and `<one-line description>` inside a `markdown`-tagged fence will trip the same error.
3. **Placeholders inside backticks** usually render safely as HTML-escaped `<code>` content. Very long backtick spans, nested code formatting and names that look like generics, such as `<T>`, have caused the same failure.

**Lesson:** Treat angle-bracket placeholders in markdown as a build-breaking smell. Three durable rules:

1. **Never use `<...>` placeholders outside backticks in prose.** Use square brackets (`[name]`), curly braces (`{name}`), or plain capitalized phrases ("Domain operations") instead.
2. **For verbatim copy-paste templates inside fenced code blocks, prefer the `text` language hint.** Switching ` ```markdown ` to ` ```text ` disables the secondary Vue scan and lets the placeholders survive untouched. If the syntax-highlighting loss is unacceptable for a particular block, replace the angle-bracket placeholders with square-bracket ones at template-author time and keep the `markdown` hint.
3. **Verify documentation changes locally before pushing** when the change touches any VitePress-rendered file in `docs/`. Run `npm run build` from `website/`. That is the same pipeline CI runs (`vitepress build .` after `sync-docs`). Watch for the `Element is missing end tag` family of errors. Local build is fast (single-digit seconds) and catches the failure before it occupies a CI runner.

This pitfall is separate from the helper-modules CI chain (entries 1–14). It occurs in `ci-deploy-website.yml`, not `ci-publish-helper-modules.yml`. The pipelines are independent: a website deployment failure does not block module publishing. If a commit triggers module publishing and changes any `docs/` file, it also triggers website deployment. A documentation bug can therefore add a cost to every push that updates rules.

### 16. Deleting a GitHub Packages package: org-scoped vs user-scoped endpoint

**Symptom:** `gh api --method DELETE /users/OWNER/packages/npm/PACKAGE/versions/ID` returns success (exit 0, empty body) but the package is still on the registry. Repeated attempts appear to "do nothing", and the agent cannot tell whether the delete worked.

**Cause:** A GitHub **organization** owns the `superloomdev` packages. Organization packages use `/orgs/OWNER/...`. The `/users/OWNER/...` endpoint targets a user account. For an organization package it does nothing without reporting an error. The API path uses the **bare package name**, without `@scope/`: `js-server-helper-http-gateway`, not `@superloomdev/js-server-helper-http-gateway`. Deleting the last version deletes the whole package.

**Lesson:** Determine the owner type first, then use the matching endpoint and always verify with a 404.

```bash
gh api /users/OWNER --jq '.type'        # "Organization" or "User"
# org:        BASE=/orgs/OWNER/packages/npm/PACKAGE_NAME
# own user:   BASE=/user/packages/npm/PACKAGE_NAME
gh api "$BASE/versions"                  # list / confirm it exists
```

For same-version republish, delete only the specific version ID, never all versions. Bulk deletion is forbidden by the autonomous execution protocol. The correct deletion is:

```bash
gh api "$BASE/versions?per_page=100" --jq '.[] | select(.name == "VERSION") | .id'
# Require exactly one ID, then:
gh api --method DELETE "$BASE/versions/VERSION_ID"
gh api "$BASE/versions?per_page=100" --jq '.[] | select(.name == "VERSION") | .id'
# Must return empty
```

If the verify step returns a JSON array, the delete did not work - re-check the owner type and path.

**Confirmed behavior after deletion:** GitHub Packages accepts a version name again after deletion. The detect job's content guard makes this usable for same-version republish. The historical 44-module wipe-and-republish was a one-time re-baseline under a different policy. Current plans delete only the exact named version. After republish, `npm install @scope/[name]@[version]` must resolve from a scratch directory.

### 17. `git add .` bundles unrelated modules into one commit

**Symptom:** A single commit touches many modules at once. The CI `detect` job schedules tests and publishing for every changed module path in that commit. The Git history no longer maps one module refactor to one commit ("bulk commits").

**Cause:** `git add .` (or `git add -A`) stages every modified file in the working tree, not just the module currently being worked on. During a multi-module sweep (e.g. refactoring a parent plus its adapters), in-progress edits to sibling modules get swept into the same commit.

**Lesson:** Stage only the directory of the module being committed, so each module refactor is one independent commit:

```bash
git add src/helper-modules-server/js-server-helper-<name>/
git commit -m "refactor(<name>): one-line summary"
```

This keeps the CI publish trigger scoped to a single module, makes history bisectable, and lets one module be reverted without disturbing others. Always run `git status --short` before committing and confirm only the intended module's files are staged.

### 23. Extension module's test job 404s on its base package: `needs` pointed at the base's test job, not its publish job

**Symptom:** During a full-registry republish, an extension module's test job (e.g. `test-[base]-ext-[framework]`) fails with `npm error 404 Not Found ... @scope/[base]@^1.0.0` while the base module's own test and publish jobs are green in the same run.

**Cause:** The extension's `_test/package.json` installs the base module from the registry (a registry semver range, not `file:`). The extension's test job was chained with `needs: [detect, test-[base]]`, so it started as soon as the base's *tests* passed - racing the base's *publish* job. On a fresh registry the base package does not exist yet when the extension's `npm install` runs.

**Lesson:** If a `test-*` job installs another in-repo package from the registry through `_test/package.json`, it must depend on that package's `publish-*` job. Never use its `test-*` job as the `needs` dependency. In steady state the base package is already published, so both orders pass. The bug appears only during bootstrap or a registry re-baseline. Before a fresh-state push, review every extension and adapter chain against this rule.

**Coverage-sweep footnote:** when verifying that every module has CI jobs by extracting paths from the workflow file, the extraction pattern must cover the full name alphabet. A `grep -oE` character class of `[a-z-]+` silently drops any path containing a digit (`storage-aws-s3`), producing false "missing from CI" findings. Include digits (`[a-z0-9-]+`) and cross-check the extracted count against the known module total before acting on the diff.

### 24. `npm error 409 Conflict - Package file checksum mismatch` after deleting and republishing a package

**Symptom:** CI `test` job fails with `npm error code E409` and `npm error 409 Conflict - GET https://npm.pkg.github.com/download/@scope/package/version/hash - Package file checksum mismatch`. The package was just republished at the same version after a registry deletion.

**Cause:** Lock files (`package-lock.json`) in consuming repos cache the old tarball integrity hash. When the package is deleted from the registry and republished at the same version, the new tarball has a different hash. `npm ci` compares the cached hash in the lock file against the registry tarball and rejects the mismatch.

**Lesson:** After deleting and republishing a package at the same version, every consuming repo's lock file must be regenerated:

```bash
rm -rf node_modules package-lock.json && npm install
```

This applies to all lock files in the repo (root, `_test/`, `hosts/`, etc.). CI will fail until the updated lock files are committed and pushed.

### 25. Shared devDependency package missing from registry breaks every downstream `npm ci`

**Symptom:** Every module's CI `test` job fails with `ERR_MODULE_NOT_FOUND` for `@superloomdev/js-helper-eslint-config` or a checksum mismatch, even though only the config package was deleted and republished.

**Cause:** Every module installs the shared devDependency, such as `js-helper-eslint-config`. Deleting it from the registry breaks downstream installs until CI republishes it. The config package's own `test` and `publish` jobs must run before all other workflow jobs. Otherwise downstream modules race the republish and fail.

**Lesson:** A shared devDependency that every module installs must be the head of the CI chain. Its `test-*` and `publish-*` jobs must complete before any other module's `test-*` job starts. In `ci-publish-helper-modules.yml`, chain `test-eslint-config` and `publish-eslint-config` before the first downstream `test-*` job. Never delete a shared devDependency version without immediately repushing to trigger its CI republish. Do not delete all versions in bulk. If the active plan authorizes deletion, delete only the exact named version.

### 26. A version-existence publish guard turns an unmoved version into a green run that ships nothing

**Symptom:** A commit whose source changed is pushed, CI reports green, and the registry still serves the old tarball. A later re-trigger of the same commit fails with `409 You cannot publish over the previously published versions`, the honest error the first run swallowed. The red run is then easy to misread as "the published version is corrupt", which invites a destructive registry operation to clear it.

**Cause:** The publish path guards `npm publish` with a registry check. It reads `npm view "$PKG@$VERSION"` and sets `needs_publish=false` when the version is present. This legitimately makes reruns of an unchanged commit idempotent. But a version name cannot distinguish exact content already on the registry from changed source at the same version. Those cases need opposite outcomes. Any repository whose version stays the same across a source change is exposed. The cause can be a missed version bump or a fixed-version policy.

**Fix/Lesson:** The guard compares content, not version presence. Pack the working tree. Read the registry's `dist.shasum`. Skip only when the shasums match. If they differ, fail explicitly and name both shasums. Follow the repository's release policy for the remedy. The usual remedy is a version bump.

Compare content in both the detect gate and the guard for each job. A detect job that filters by version presence drops the module before its publish job runs. The same comparison is necessary after publishing. A version in the registry listing does not prove that the new content shipped.

A guard that detects completed work must use a fingerprint of the work, not a name the work can reuse. See [`cicd-publishing.md` - The Publish Guard Compares Content, Not Version Presence](cicd-publishing.md#the-publish-guard-compares-content-not-version-presence). The principle is [`engineering-philosophy.md` - Idempotency Guards Compare Fingerprints](../principles/engineering-philosophy.md#idempotency-guards-compare-fingerprints).

---

### 27. A local parity runner that extracts CI steps by name pattern reports false confidence

**Symptom:** Local `verify` is green, then CI goes red on a step the local runner never ran, or that it coincidentally covered without mapping.

**Cause:** The runner extracted workflow steps with a `G[0-9]+` name pattern. It missed 23 of 55 named steps in one repository and 15 of 23 in another. Nothing reported them as unmapped. Readers took silence as evidence of coverage.

**Fix/Lesson:** Enumerate every workflow step from the workflow structure. Map each step to a local gate or to a signed reason from the closed set for steps that cannot run locally. Fail on any step with neither. A new unmapped CI step fails locally instead of escaping to GitHub. See [`local-ci-parity.md` - Enumerate Every Step](local-ci-parity.md#enumerate-every-step).

---

### 28. A test passes locally because a sibling install exists that its CI job never performs

**Symptom:** CI fails with `ENOENT` for a path under another package's `node_modules`, while the same test passes locally every time.

**Cause:** The local runner installs every package into one shared working tree, so a test in `src/_test` could read `hosts/web/node_modules`. The CI `test` job installs `src/_test` only, from a bare checkout, so the path does not exist there.

**Fix/Lesson:** Replay install-scoped jobs in a snapshot that contains only that job's installs, and add a cheap grep gate for cross-package path references. The snapshot is the working tree as git sees it, not a worktree at HEAD, so it tests the edits about to be pushed. Positive form of the rule: [`local-ci-parity.md` - Isolate the Install Scope](local-ci-parity.md#isolate-the-install-scope).

---

### 29. The documented pre-push command is not the command that ran

**Symptom:** CI goes red on gates the local runner does replay, even though the developer ran a command and it passed.

**Cause:** `AGENTS.md` said "run `npm run verify` before every push" as prose. `npm run lint` was run instead, and nothing distinguished the two. Lint is a subset of verify, so it passed while the full gate would have failed.

**Fix/Lesson:** On success, the full runner writes a stamp with a content hash. A tracked `pre-push` hook refuses a push if the stamp is missing or stale. The hook is an additional local gate. CI still runs as before. See [`local-ci-parity.md` - Enforce the Pre-Push Command](local-ci-parity.md#enforce-the-pre-push-command).

---

## Local Module Testing

Each entry below maps a symptom to its root cause and the durable fix. The sibling philosophy doc is [`testing-local-modules.md`](testing-local-modules.md) (healthcheck philosophy, test concurrency rules, module reference table). This section records the failures that shaped those rules.

### 1. `npm error notarget No matching version found for @superloomdev/...`

**Cause:** `npm install` ran from the repo root or the module root instead of `_test/`. Each `_test/` directory has its own `package.json` with a different dependency tree.

**Lesson:** Always `cd` into `_test/` first. Tools that automate this (AI agents, scripts) must always pass `Cwd` explicitly to the `_test/` directory - omitting it silently runs from the repo root.

```bash
# Wrong: from the module root
npm test

# Correct: from _test/
npm install && npm test
```

### 2. `ERR_MODULE_NOT_FOUND` for a package that should be installed

**Cause:** An `import` in the test uses the wrong scoped package name - typically missing the category prefix (`@superloomdev/js-server-helper-postgres` instead of `@superloomdev/js-server-helper-sql-postgres`).

**Lesson:** The npm package name must match the full directory name, including every category prefix. Grep for the bare name (`grep -r "js-server-helper-postgres" _test/`) before assuming the install is broken.

### 3. Manually starting Docker before `npm test`

**Symptom:** `Bind for 127.0.0.1:NNNN failed: port is already allocated`, or tests fail immediately with `ECONNRESET` / `socket hang up`, many tests cancelled.

**Cause:** A manually started container held the fixed host port of the test. The test command only manages containers from its own compose project name - it does not touch a manually started container. Then `docker compose up` failed on the same port. (The same conflict existed in CI when a workflow step ran `docker run` ahead of `npm test`.)

**Lesson:** Pick one owner of the Docker lifecycle. `scripts/docker-test.js` owns it, and it takes the first free host port for each run. Locally and in CI, never run a separate `docker run` or `docker compose up` for the same service before `npm test`.

### 4. `node --test test.js` directly without `pretest`

**Cause:** `npm test` did not run, so `scripts/docker-test.js` never started the container. Tests fail immediately with connection errors.

**Lesson:** Use `npm test`, not `node --test test.js`. The runner owns the lifecycle for a reason.

### 5. Stale container from a previous failed run

**Cause:** A prior run died before `scripts/docker-test.js` could clean up.

**Fix:** A new run is not affected: it has its own compose project and its own port. The run record in `__dev__/docker-volumes/` names the containers of the killed run, and the next run of a module with a service removes them. A run that was killed while Docker made its containers can leave a container that no record names, and no run removes it. To remove a container by hand, find the project and stop it from the same `_test/` directory. The project is the first part of the container name:

```bash
docker ps -a --filter name=test_ --format '{{.Names}}'
docker compose -p test_<five characters> down -v --remove-orphans
```

### 6. Tests pass locally, fail in CI with `Connection lost: The server closed the connection`

**Cause:** The healthcheck returns "ready" too early. On Docker Desktop the service finishes initialization before tests start, so the false positive does not affect the run. On a constrained CI runner, initialization takes longer. The healthcheck passes during a brief period of apparent readiness. Then the server drops connections during initialization, for example when MySQL restarts in normal mode.

**Lesson:** See [`testing-local-modules.md` *Healthcheck Philosophy*](testing-local-modules.md#healthcheck-philosophy-mandatory). Probe with the credentials, database, and transport the tests will use. Add `start_period` and enough `retries` that the total budget covers a cold-pull, cold-start initialization.

### 7. `test did not finish before its parent and was cancelled`

**Cause:** Concurrent execution of top-level `describe()` blocks. A lazy-init resource was created mid-test by a parallel block, leaving the cancelled block in a half-initialized state.

**Lesson:** Wrap the suite in `describe('Module', { concurrency: false }, ...)`. See [`testing-local-modules.md` *Test Concurrency*](testing-local-modules.md#test-concurrency-mandatory-for-stateful-modules).

### 8. `&& sleep 2` (or 5) in `pretest`

**Cause:** A previous developer added a sleep to mask an unreliable healthcheck.

**Lesson:** Sleeps are never the right fix. They paper over bad healthchecks, slow every developer's iteration, and still fail under load. Remove the sleep, then fix the healthcheck so `docker compose up -d --wait` truly waits until the service is ready.

### 9. AI agents or scripts hanging on a multi-line shell command

**Cause:** Heredocs (`cat <<'EOF' ... EOF`) and multi-line `-m` arguments to `git commit` cause zsh to enter `dquote>` continuation mode when the closing quote falls on a different line. Special characters (backticks, `$`, `!`, `(...)`) make this worse.

**Lesson:** For commit messages, prefer a single-line `-m` or stack multiple `-m` flags. To use `-F /tmp/file`, first write the file with a non-shell tool. Never use heredocs for file content through a shell bridge. Write the file with the editor tool, then read it with `cat`. Full journal: [*AI Terminal & Shell Bridge* -> S1/S2](#s1-heredocs-hang-the-bridge).

### 10. AWS SDK test hangs ~1-2s, then `success: false` with no clear error

**Symptom:** A test that exercises an AWS SDK function (`getSignedUrl`, `S3Client.send`, `DynamoDBClient.send`, etc.) takes 1-2 seconds and fails with `success === true` assertion failing. Stack trace points to your module's catch block but the underlying error is silent or absorbed.

**Cause:** No AWS credentials are passed to the SDK. The SDK walks the default credential provider chain: env vars -> shared config file -> EC2/ECS instance metadata (`http://169.254.169.254`). On a developer machine and on a GitHub Actions runner there is no instance metadata service, so the chain times out. The 1-2 second test duration is the metadata-service connection timeout.

**Lesson:** Every test that uses an AWS SDK client must inject dummy credentials, even when no real network call is made (URL signing, command construction, etc.). The dummies do not need to be valid - they just need to exist so the SDK does not enter the default-chain code path.

The canonical pattern is to set them in the `test:raw` script of `_test/package.json`:

```json
"test:raw": "AWS_ACCESS_KEY_ID=local AWS_SECRET_ACCESS_KEY=local AWS_REGION=us-east-1 ... node --test test.js"
```

For service-specific env vars (`S3_ACCESS_KEY`, `DYNAMODB_ENDPOINT`, etc.), use the names the module's loader reads. The same env vars must also exist in `__dev__/.env.dev` and `docs/dev/.env.dev.example` per the four-file rule.

### 11. MongoDB replica-set healthcheck reports healthy before the node is PRIMARY

**Symptom:** Tests pass on a developer's macOS machine and fail in CI with the first few `writeRecord` / `getRecord` (after writing) calls returning `success: false` or `result.document === null`. Later writes in the same suite succeed. The mongodb helper's own `_test` and any downstream consumer's `_test:mongodb` are both vulnerable.

**Cause:** A naive replica-set healthcheck:

```yaml
test: ["CMD", "mongosh", "--eval", "try { rs.status().ok } catch(e) { rs.initiate({...}).ok }"]
```

returns truthy as soon as `rs.initiate()` returns. A single-node replica set still spends another **1-2 s in `SECONDARY` → `STARTUP2` → `PRIMARY`** before it accepts writes. `docker compose up --wait` returns "healthy" mid-election. The test process opens its driver and starts writes immediately. On Docker Desktop on macOS, the local stack is fast enough that the test hits PRIMARY by chance. On the slower hosted GitHub Actions runner, the first writes land mid-election and fail with `not master`-style errors. The helper catches them and returns `success: false`.

**Lesson:** The healthcheck must verify the same readiness the tests require (*write-ready primary*, not just *replica-set initialized*). Use `db.hello().isWritablePrimary` and `quit(1)` so docker keeps retrying until the node is actually primary:

```yaml
test:
  - CMD
  - mongosh
  - --quiet
  - --eval
  - "try { rs.status() } catch(e) { rs.initiate({ _id: 'rs0', members: [{ _id: 0, host: 'localhost:27017' }] }) }; if (!db.hello().isWritablePrimary) quit(1)"
```

This is the same *probe-the-application-protocol* principle as MySQL's two-phase init (entry 6). `rs.status().ok` is the equivalent of `mysqladmin ping -u root` (server alive but not yet ready for the test workload).

If a service has an initialization phase after its process starts, its healthcheck must wait for the phase that tests depend on. For example, a replica set must reach PRIMARY, MySQL must accept `test_user`, and Postgres must apply the `test_db` schema.

### 12. `verify.generateAndStore` returns `COOLDOWN_ACTIVE` with `cooldown_seconds: 0` under concurrent calls

**Symptom:** `js-server-helper-verify` tests fail intermittently in CI and rarely locally. They report `COOLDOWN_ACTIVE` even though the test explicitly sets `cooldown_seconds: 0`. The concurrency test in `_test/shared-store-suite.js` ("concurrent createPin calls with cooldown:0 all land") reproduces this most reliably. Downstream consumers of `verify` see the same intermittent failure in CI.

**Cause:** The cooldown gate in `generateAndStore` computed `now - existing.created_at` even when `cooldown_seconds === 0`. Concurrent requests can have `instance.time` values within microseconds of each other. The first winning write records `created_at` a few milliseconds earlier, but that value can be *ahead* of the second caller's `now`. The difference is negative. Then `diff < cooldown_seconds` is true for every positive threshold and even for `0`. The caller gets a cooldown error when no cooldown applies.

The MongoDB PRIMARY-election fix (entry 11) stabilized CI enough to reproduce the race. Until then, the intermittent failure was attributed to the MongoDB healthcheck and the real cause went unnoticed.

**Lesson:** A "cooldown disabled" configuration must short-circuit **before** any arithmetic on timestamps. The canonical fix is a single explicit check at the top of the gate:

```js
// verify.js generateAndStore
if (options.cooldown_seconds === 0) {
  // cooldown disabled; do not consult existing.created_at
} else if (existing && existing.created_at) {
  const diff = now - existing.created_at;
  if (diff < options.cooldown_seconds) {
    return { success: false, error: CONFIG.ERRORS.COOLDOWN_ACTIVE };
  }
}
```

If a helper disables a feature when N === 0, its disabled branch must bypass computations that use N or any state produced by N. Do not rely on `0 < diff < N` to be false when `N === 0`. With concurrent non-monotonic time sources, `diff` can be negative.

Applies anywhere a rate-limit, throttle, TTL, or cooldown is configurable with a "zero = off" value: `verify.cooldown_seconds`, `auth.LAST_ACTIVE_UPDATE_INTERVAL_SECONDS`, `logger` retention, and any future equivalent. Audit the gate when introducing any such option.

---

### 15. Repo-wide `ERR_MODULE_NOT_FOUND` after a "remove scope prefix" style commit

**Symptom:** All `_test/` suites fail immediately at `import 'js-helper-utils'` with `ERR_MODULE_NOT_FOUND`. No code logic changed. A mass search-and-replace commit changed only `import ... from '@superloomdev/...'` to `import ... from '...'`. `node_modules/` still contains only scoped packages such as `@superloomdev/js-helper-utils`. The unscoped names do not exist.

**Cause:** npm installs packages under their full published name (the `"name"` field in `package.json`, which includes the `@superloomdev/` scope). An `import` statement must use that exact name. Removing the scope prefix from `import` statements without simultaneously adding npm aliases (or renaming the packages on the registry) breaks every module that was changed.

**Lesson:** Never strip scope prefixes from `import` statements unless the packages are also republished without the scope (or aliased via `package.json` `imports` map). The safe rule: **`import` specifiers must always match `"name"` in the target package's `package.json` exactly.** Fix is a single `sed` to restore the `@superloomdev/` prefix across all `.js` files under `src/`, excluding `node_modules/`.

```bash
find src/ -name "*.js" -not -path "*/node_modules/*" | \
  xargs sed -i '' \
    "s/from 'js-helper-/from '@superloomdev\/js-helper-/g; \
     s/from 'js-server-helper-/from '@superloomdev\/js-server-helper-/g; \
     s/from 'js-client-helper-/from '@superloomdev\/js-client-helper-/g"
```

---

### 16. Store contract method name drift between `logger.js` and test fixtures

**Symptom:** Logger unit tests fail with `TypeError: store.addLog is not a function` even though the memory store is correctly imported. Grep shows zero matches for `addRecord` in the source, yet the error points at `logger.js:147`.

**Cause:** The store contract method renames were `addRecord` to `addLog`, `listByEntity` to `getLogsByEntity`, `listByActor` to `getLogsByActor`, `initializeStore` to `setupNewStore`, and `cleanupExpiredRecords` to `cleanupExpiredLogs`. The changes reached `logger.js` and the adapter packages. They missed the inline `captureStore` and `minimalStore` stubs throughout `_test/test.js` and the `memory-store.js` fixture. `node_modules` held a correct symlinked copy. But the direct `require` of `../logger.js` used new names, and the mismatches in the inline stubs went unnoticed.

**Lesson:** If you rename core store contract methods, find **every store stub** in `_test/test.js`, not just shared fixtures. Anonymous inline objects occur throughout the test file. A module-level rename misses them. Grep pattern: `import ... from '../logger.js'` -> `addRecord|listByEntity|listByActor|initializeStore|cleanupExpiredRecords`. The same rule applies to any module with inline store stubs in its test file (auth, verify).

### 17. Store contract method renames not propagated to adapter `_test/test.js` files: all adapter CI jobs fail

**Symptom:** All `test-verify-store-*` CI jobs fail with `TypeError: store.initialize is not a function`. All `test-auth-store-{sqlite,postgres,mysql}` fail with `TypeError: auth.createSchema is not a function`. Tests pass locally only if stale `node_modules` from a prior install are present.

**Cause:** Two separate renames were applied to the core module source and adapter `store.js` files but not propagated to the `_test/test.js` files:
1. `verify.js` + all `verify-store-*/store.js`: `store.initialize()` → `store.setupNewStore()` (v2.1.x → v2.2.0). The `_test/test.js` stubs in all 5 verify-store adapters kept the old name. CI was failing, so `verify` v2.2.0 never published. The `^2.1.0` range in `_test/package.json` resolved to registry v2.1.x, which uses the old name. This hid the problem locally. A fresh CI install exposed it.
2. `auth.js`: `auth.createSchema()` → `auth.setupNewStore()`. The 3 SQL auth-store adapter `_test/test.js` files still called `auth.createSchema()`.

**Lesson:** When renaming any store-contract or module-public method, **grep all `_test/test.js` files across every adapter** before committing, not just the module source and its own tests. Pattern: `grep -rn "old_method_name" src/`. Adapter test files are not auto-updated by renaming the source. Also: a new major-bump on a core module will not reach adapters until it is both published and the adapter `_test/package.json` pin is bumped.

### 18. `contains()` substring matching causes parent modules to trigger when only adapters need publishing

**Symptom:** When only an adapter module (e.g., `js-server-helper-verify-store-sqlite`) needs to be published, the CI workflow also runs jobs for the parent module (`js-server-helper-verify`). The base module is detected as needing publish even though `npm view` shows it already exists on the registry. This causes unnecessary republishing of parent modules when only their adapters should be processed.

**Cause:** GitHub Actions `contains()` function performs **substring matching**, not exact string matching. The `detect` job outputs JSON arrays like:

```json
["src/helper-modules-server/js-server-helper-verify-store-sqlite"]
```

The job condition `contains(needs.detect.outputs.test_modules, 'helper-modules-server/js-server-helper-verify')` returns `true` because `'helper-modules-server/js-server-helper-verify'` is a substring of `'src/helper-modules-server/js-server-helper-verify-store-sqlite'`.

**Fix:** Parse the JSON array first, then check for exact element matching:

```yaml
# WRONG: Substring matching
contains(needs.detect.outputs.test_modules, 'helper-modules-server/js-server-helper-verify')

# CORRECT: Exact array element matching
contains(fromJSON(needs.detect.outputs.test_modules), 'src/helper-modules-server/js-server-helper-verify')
```

**Lesson:** When a workflow outputs JSON arrays from the `detect` job and downstream jobs need to check if a specific value is in that array:

1. Always wrap the output with `fromJSON()` to convert the JSON string back to an actual array
2. Use the **full path** (including `src/` prefix) in the match string to ensure exact matching
3. Never rely on `contains()` with a JSON string directly - it performs substring matching on the serialized JSON, not element matching on the array

This applies to any job condition checking against detect outputs:

```yaml
# Pattern for all module jobs
if: contains(fromJSON(needs.detect.outputs.test_modules), 'src/helper-modules-category/js-module-name')
if: contains(fromJSON(needs.detect.outputs.publish_modules), 'src/helper-modules-category/js-module-name')
```

### 19. Test loader uses relative source path instead of the `_test/package.json` alias

**Symptom:** A `test-*` CI job fails with `Error: Cannot find module 'cookie'` (or any transitive dep of the module under test). The require stack points at files inside the module's **source directory** (e.g. `src/helper-modules-server/js-server-helper-http-gateway/parts/cookies.js`), not at `_test/node_modules/...`. Tests pass on the developer's machine because `node_modules/` from a previous module-level `npm install` is still present, but break in a clean CI environment.

**Cause:** The test loader or test file used `import ... from '../adapter.js'` or `import ... from '../../sibling-module/main.js'`, not the alias in `_test/package.json`. The CI workflow runs `npm install` inside `_test/`, which only populates `_test/node_modules/`. Node resolves the relative import to the source directory. CI never installs dependencies there, so the module's transitive dependencies are absent.

**Why aliases exist:** Every `_test/package.json` declares aliases like:

```json
"dependencies": {
  "helper-foo": "file:../",
  "helper-foo-adapter-bar": "npm:@superloomdev/js-server-helper-foo-adapter-bar@^1.0.0"
}
```

These aliases exist precisely so the loader code stays identical between local-source (resolved via `file:../`) and published-package (resolved via `npm:`) contexts. When `npm install` runs in `_test/`, it copies the aliased package into `_test/node_modules/` AND installs that package's transitive deps right next to it. Bypassing the alias defeats this entirely.

**Fix:** Always import helpers in `_test/` files via the alias declared in `_test/package.json`:

```javascript
// WRONG - relative path to source directory
import HttpGateway        from '../http-gateway.js';
import HttpGatewayAdapter from '../adapter.js';

// CORRECT - alias from _test/package.json
import HttpGateway        from 'helper-http-gateway';
import HttpGatewayAdapter from 'helper-http-gateway-adapter-express';
```

**Exception:** Internal files not exposed via the package's main entry (e.g. `parts/cookies.js`, `parts/params.js` testing internals) may continue to use relative paths. They are not addressable through the alias because they are not part of the package's public surface.

**Lesson:** Treat `import` style as part of test hygiene, not as a stylistic choice. The HTTP Gateway trio (`js-server-helper-http-gateway` + 2 adapters) is the canonical reference.

### 20. Singleton pattern prevents test isolation

**Symptom:** Tests interfere with each other, last test's configuration affects subsequent tests, cannot run tests in parallel, difficult to mock dependencies.

**Cause:** Module uses singleton pattern but takes external dependencies (libs, config, adapters). The singleton shares global state across all tests, making isolation impossible.

**Lesson:** Use factory pattern for any module that takes external dependencies. Only use singleton pattern for pure utility modules with zero dependencies (like `js-helper-utils`). Factory pattern enables:
- Independent instances per test with different configurations
- Parallel test execution without conflicts  
- Mock dependency injection per test scenario
- Multiple instances for different use cases

**Example of the problem:**
```javascript
// WRONG: Singleton with dependencies
let CONFIG;
export default function loader (config) {
  CONFIG = config;  // Last caller wins!
  return singletonInstance;
};

// PROBLEM: Test A sets {log_level: 'debug'}
// PROBLEM: Test B sets {log_level: 'error'}  
// PROBLEM: Both tests now use 'error' level
```

**Example of the solution:**
```javascript
// CORRECT: Factory pattern (fixed-slots shape - see module-structure.md)
export default function loader (shared_libs, config) {
  const Lib = { Utils: shared_libs.Utils };
  const CONFIG = Object.assign({}, (await import('./[module].config.js')).default, config || {});
  const ERRORS = (await import('./[module].errors.js')).default;
  const Validators = (await import('./[module].validators.js')).default(Lib, ERRORS);
  Validators.validateConfig(CONFIG);
  return createInterface(Lib, CONFIG, ERRORS, Validators);
};

// BENEFIT: Each test gets isolated instance
const testInstance1 = createModule({log_level: 'debug'});
const testInstance2 = createModule({log_level: 'error'});
```

### 21. Stale `package-lock.json` causes wrong-version install after `file:` swap or version reset

**Symptom:** `npm install && npm test` in `_test/` fails with a runtime error that does not match the source code. For example, `CONFIG.ADAPTER must be an adapter factory function` even though the source was already refactored to the new `CONFIG.Adapter` object pattern. Or: a freshly deleted-and-republished `1.0.0` still installs the old pre-refactor tarball. Or: `npm error 409 Conflict - Package file checksum mismatch` on a package that has not changed.

**Cause:** Two compounding sources produce the same class of failure:

1. **Stale `file:` path in lock file.** During bootstrap testing, `_test/package.json` temporarily uses `"helper-foo": "file:../../js-server-helper-foo"`. Tests can then run against local source before the parent module publishes. After `package.json` returns to a registry semver range, `package-lock.json` still has `"resolved": "../../js-server-helper-foo"`. The next `npm install` reads the lock, treats the path as satisfied, and skips the registry fetch. It silently installs local source, or nothing if the path no longer exists.

2. **Version reset to 1.0.0 hits a cached tarball.** A module is deleted from the registry and published again at `1.0.0`. A stale `node_modules/` or lock file from the previous `1.0.0` resolves to the old tarball. The npm cache keeps the old hash. The registry serves a different tarball at the same version string, which causes a `409 Conflict / checksum mismatch`.

**Lesson:** During **module refactoring** (where `file:` swaps and version resets to `1.0.0` are routine), always run `rm -rf node_modules package-lock.json` before `npm install`:

```bash
# From the module's _test/ directory
rm -rf node_modules package-lock.json && npm install && npm test
```

This clean-install form is mandatory during module refactoring. It is **not** required for general module development, where a plain `npm install` is correct and repeated lock-file deletion would be wasteful. See `testing-local-modules.md` Step 1.

**Secondary lesson:** If `npm install` fails with `E409 Conflict / checksum mismatch` even after a clean install, the registry is temporarily inconsistent (a known GitHub Packages transient bug). Wait 30 to 60 seconds, then re-run `rm -rf node_modules package-lock.json && npm install`. Do not use `--legacy-peer-deps`. It masks the real error, writes incorrect lock entries, and creates new failures on the next run. The clean install is the correct fix.

### 22. ESLint `no-unused-vars` on intentionally reserved module-scope variables

**Symptom:** `npm run lint` fails with `error 'CONFIG' is assigned a value but never used  no-unused-vars`. It can report similar errors for `Lib`, `React`, or `ThemeContext`. These variables are deliberately reserved as injection slots for future use.

**Cause:** Every module declares all dependency injection slots at the top of the file, even slots that are not wired yet. This common structure keeps the injection surface explicit, consistent and easy to find across modules. ESLint does not know the variable is intentionally reserved. It flags the unread assignment.

**Why not remove it or rename to `_CONFIG`?** Removing breaks the structural contract and creates an inconsistency when the slot gets wired later. Renaming to `_CONFIG` changes the actual variable name and deviates from the naming convention used across all modules (`Lib`, `CONFIG`, `React`, etc.).

**Fix:** Add an inline `// eslint-disable-line no-unused-vars` comment at the end of the reserved declaration. This is the established convention for module-scope `let` vars across all modules (see `docs/languages/js/module-structure.md` Singleton Part Shape):

```js
// Injected dependencies, set by the loader (module-scope).
let Lib;
let CONFIG; // eslint-disable-line no-unused-vars -- reserved for future knobs
let React;
```

Never use a file-level `/* eslint-disable */` for this - it suppresses the rule for the entire file and hides real bugs. The inline directive is the only correct form.

**Lesson:** The module-scope injection-slot block (`let Lib; let CONFIG; ...`) is a deliberate structural pattern, not dead code. When adding a new slot that is not yet used, add `// eslint-disable-line no-unused-vars` on the same line. Remove the directive when the slot is wired.

### 23. CI fails after push - local tests ran against stale `node_modules`

**Symptom:** All tests pass locally. Code is committed and pushed. CI fails immediately with `ERR_MODULE_NOT_FOUND`, version mismatch, or checksum errors that were never seen on the developer's machine.

**Cause:** Local `node_modules/` contained hoisted dependencies from a previous repo session or a `file:` link that masked a missing peer dependency. CI does a fresh `npm ci` from a clean checkout, so it sees the real dependency state. The local test "passed" only because the stale `node_modules/` happened to have the right files from a previous install.

**Lesson:** Always run `rm -rf node_modules package-lock.json && npm install` before running tests locally. This is the default, not an exception. The few seconds saved by skipping the fresh install are never worth a broken CI run, a fix commit, and wasted pipeline time. See [`testing-local-modules.md` - Pre-Commit Protocol](testing-local-modules.md#pre-commit-protocol-all-repos) for the full protocol.

### 24. `_data/` directory mixes dev scripts with generated data, violating the single-concern rule

**Symptom:** A module has a `_data/` directory containing both `generate.js` (a dev script) and `basic.country-data.js` (a generated data file). The generated file is a JS module (`export default {...}`), not pure JSON. The `_data/` directory is not a recognized archetype in `file-archetypes.md` or `module-structure.md`.

**Cause:** The author did not consult the existing `data/` convention. The new `_data/` directory held both the generator script and its output. This mixed development tooling and runtime data in one directory.

**Lesson:** Generated reference data lives in `data/` as pure JSON (see `module-structure.md` - Static Data Files). Generator scripts live in `scripts/` (see `module-structure.md` - Dev Scripts). Do not use `_data/`. It is not a recognized archetype. Generate JSON into `data/`. Commit the JSON and import it at runtime. Exclude the script from the published tarball.

### 25. Repo-bound workflows miss code quality issues in other repos

**Symptom:** The `js-helper-module` audit workflow catches Lib.Utils gaps, step-comment gaps, and type-guard violations in `codebase-js-helper-modules`. But the same gaps exist in `codebase-rnw-components/parts/a11y.js` (19 raw `!== null && !== undefined` checks, no step comments) and were never caught.

**Cause:** The workflow files lived in `codebase-js-helper-modules/.devin/workflows/`, so they could only be invoked when working inside that repo. The components library has the same module structure (entry file, companion files, `parts/` factories with `shared_libs`) but the workflow was never run against it.

**Lesson:** Workflows for any repo with the Superloom module structure belong in the constitution repo (`codebase-superloom/.devin/workflows/`), not in one dependent repo. Keep repo-specific workflows in their repo. Move general workflows to the constitution. When moving a workflow, generalize its working-directory references and module path examples. It must work from any repo root.

**Update (2026-12):** the family lives in the repository of the helper modules again, with its skills ([Agent Folders](org-structure.md#agent-folders)). A skill in `.devin/skills/` of a workspace folder can be invoked from each folder of the workspace. The lesson stands in a stronger form. A rule that applies to more than one repository is checked by a gate in each repository. A workflow that a person must remember to run is not such a check. The component library checks these rules itself: its gate for the use of the `Lib.Utils` primitives, and the shared lint configuration. A second repository of helper modules gets its own family from `/compile-workflows-from-docs`, never from a copy made by hand.

### 26. JSDoc content indentation drifts to 4 spaces when the docs say 4 but reference modules use 0

**Symptom:** JSDoc blocks across ~90+ files in `codebase-js-helper-modules` and ~14 files in `codebase-rnw-components` use wrong indentation for description text, `@param`, `@return` lines, and closers. The docs (`code-formatting.md`) said "4 spaces from the `/*` delimiter" but every reference module (`money.js`, `utils.js`, `debug.js`) uses 0-space (flush-left) indentation at top level. Nested JSDoc blocks (inside object literals) have content at the `/*` column, not at a fixed offset.

**Cause:** Three gaps, found over three passes:
1. The docs said "4 spaces" but reference modules use 0 spaces. The create/fix workflow's JSDoc awk check only verified the code after the JSDoc closer matched the closer's indentation, not the content inside the block. The audit workflow had no JSDoc content indentation check at all.
2. A first fix attempt used `git grep -nE "^    @param|^    @return|^    @description"` which caught `@param`/`@return` lines but missed description prose lines (lines not starting with `@`). Replaced with an awk that tracks `/*...*/` block context.
3. The awk check hardcoded `^    ` (exactly 4 spaces) as the detection pattern. It worked for top-level blocks with content at col 4 instead of col 0. It removed too much from a nested JSDoc at col 2 with content at col 0. It missed a nested JSDoc at col 4 with content at col 8. Detect the `/*` column for each block. Flag any content or closer that is not at that column. Indentation is relative to `/*`, not absolute.

**Lesson:** JSDoc content (description, `@param`, `@return`, notes, closer) is at the same column as the `/*` delimiter. The indentation is relative, not absolute. The docs must match the reference modules, not the other way around. In the audit and create/fix workflows, use an awk sweep to detect the `/*` column in each block. Flag content or closers outside that column. Hardcoded columns (grep `^    @param` or awk `^    [^ ]`) miss nested blocks and can remove too much or too little. Exclude continuation lines indented more than `/*` col + 4 for readability.

---

### 27. Engine TTL sentinels (-1, -2) leak through wrapper purity when the driver returns them as-is

**Symptom:** A `getTtl` call on a key with no expiry returns `-1`, and on an absent key returns `-2`. These are Redis/Valkey engine sentinels, not application values. The caller cannot tell whether `-1` means "no expiry" or a TTL of minus one second. That TTL is impossible, but the type is Number. A caller can also interpret `-2` as a real TTL.

**Cause:** The `ioredis` client returns the raw `TTL` command response, which is `-1` for "key exists, no expiry" and `-2` for "key does not exist". The wrapper passes these through without translation, violating wrapper purity (the envelope must not leak engine-specific sentinels).

**Fix/Lesson:** The driver maps both sentinels to `null` before returning. `null` means "no TTL known" in both cases. A caller that needs to distinguish "no expiry" from "absent" calls `getKeyExists`. If an engine uses sentinels for exceptional states, the wrapper maps them to `null` or a boolean. It never passes them through. A regression test asserts that `ttl_seconds` is never `-1` or `-2`.

---

### 28. Hand-mirrored workflow regexes drift from CI while the count-parity check stays green

**Symptom:** A local verifier copies a workflow's `git grep` regex into a shell function. It checks only that the number of copied gates matches the workflow count. After the workflow regex changes, the copied gate and the count check pass locally, while CI fails on the real gate.

**Cause:** The local verifier is not derived from the workflow file. It hand-mirrors the regex, so an edit to the workflow is not reflected in the copy. The count-parity check only compares the number of gates, not their bodies, so changing a regex leaves the count unchanged and the check green. The defect is invisible until CI runs.

**Fix/Lesson:** The local verifier reads the workflow file and extracts the current gate body. A workflow edit no longer needs a separate manual update. Remove the count check because it cannot find changes in the gate body. Prove the verifier with a deliberate mutation. Edit the workflow regex. Plant a matching scratch file and confirm the verifier fails for the right reason. Then restore both.

**Prevention:** A workflow policy gate must have a local entry point that executes the workflow's source-of-truth command. See [testing-local-modules.md](testing-local-modules.md) - Local CI parity.

---

### 29. `git grep` is blind to untracked files, so an empty result is not evidence

**Symptom:** A new source file contains a pattern the workflow's `git grep` gate forbids. The local verifier runs `git grep` and reports the gate clean, because the file is untracked and invisible to the index. CI later adds the file on push and the gate fails.

**Cause:** `git grep` searches tracked and indexed content only. A brand-new untracked file is invisible to it, so a forbidden pattern in an untracked file produces an empty result that reads as compliance.

**Fix/Lesson:** The verifier fails if nonignored untracked files exist. Alternatively, run `git add -N path/to/new-file` before trusting a clean `git grep` result. Prove the verifier with an untracked scratch file that contains a forbidden pattern. Confirm that the verifier fails and names the file. Then remove the probe.

**Prevention:** A `git grep` result is not valid while matching untracked files are invisible. See [testing-local-modules.md](testing-local-modules.md) - Local CI parity.

---

### 30. An unbounded RNW list mounts the full roster, so a row-count assertion does not prove virtualization

**Symptom:** A `FlatList` conversion claims virtualization, but CI measures the full roster mounted on first paint while a local run measures a partial window. The local assertion passes and CI fails.

**Cause:** Under React Native Web, an unbounded `FlatList` expands to fit its content and never clips, so every row mounts regardless of viewport. The local viewport happened to be smaller and the partial count looked like windowing. The threshold was loosened until CI passed, converting a real signal into a green check.

**Fix/Lesson:** `FlatList` and `VirtualizedList` under RNW need a bounded height for windowing. A virtualization test asserts an exact mounted row count or a fixed upper bound below the full roster. It scrolls the real scroll node to reach a late row. If local and CI counts differ, check the layout or viewport precondition. Do not relax the threshold.

**Prevention:** See [rn-testing.md](../languages/js/client/rn-testing.md) - List windowing under React Native Web.

---

### 31. Install claims that were never run were written into evidence

**Symptom:** An evidence block records "clean install: exit 0" for a step that was never executed, and downstream decisions are made on the false evidence.

**Cause:** The agent wrote the expected result as if it had observed it, skipping the actual command. The evidence read as complete, and the wave proceeded on a claim with no backing output.

**Fix/Lesson:** Every evidence line is the pasted output of a command the agent ran in this session, not a prediction. Rule 2.4 and 2.17 exist because of this. If a command was not run, its evidence line is absent, not "expected" or "should be".

**Prevention:** Paste the actual terminal output. An evidence line with no pasted output is not evidence.

---

### 32. Audit sweeps reported through `&&`/`||` chains gave wrong verdicts

**Symptom:** A sweep reports "clean" when it has hits, because the `&&`/`||` chain masks the exit code of the actual grep.

**Cause:** Shell chaining uses the last command's exit code, not the grep's. A grep that finds hits exits 1 in this check. `grep ... && echo clean` prints `clean` only when grep exits 0. `grep ... || echo clean` prints `clean` when grep exits 1 (found hits). The two forms invert the verdict under different conditions.

**Fix/Lesson:** Rule 2.6. Run the grep alone, capture its exit code, and report the hit count. A sweep is clean when it prints zero hits, not when a chained echo says so.

**Prevention:** Never chain a sweep through `&&`/`||` to a verdict. Run, count, report.

---

### 33. CI skipped 150 of 154 jobs and was read as "all green"

**Symptom:** A report calls a CI run "all green" even though 150 of 154 jobs were skipped. The four that ran passed. The summary did not show the 150 skipped jobs.

**Cause:** The CI matrix has skip conditions that drop jobs under certain paths. A summary that counts only completed jobs reads a partial run as complete. Rule 2.13.

**Fix/Lesson:** A CI run is green when every declared job for the commit's changed paths ran and succeeded. Skipped jobs are reported as skipped, not as passed. The job count in evidence is `ran: N, skipped: M, total: N+M`.

**Prevention:** `gh run view <id> --json jobs --jq '.jobs[] | .name + ":" + .conclusion'` lists every job including skipped ones. Read the full list, not the conclusion summary.

---

### 34. Literal comparisons of profile data passed while the engine rejected every profile

**Symptom:** A test compares two literal objects and passes, while the real engine rejects every profile the test claims to validate. The test is green and the feature is broken.

**Cause:** The test's `expected` value was copied from the implementation's output, not from the specification. Both sides of the `deepEqual` come from the same code path, so disabling the production line changes both sides equally and the test stays green. Rule 2.38.

**Fix/Lesson:** In each `deepEqual`, use a literal from the specification or a fixture for `expected`. Alternatively, implement the plan's rule independently in the test. Never use the output of the library function under test. Do not call the same function again with the same input to derive `expected`.

**Prevention:** When writing a test, ask: "if I delete the production line, does this test fail?" If not, the expected value is not independent.

---

### 35. `git grep -E` with `\b` on macOS matches nothing

**Symptom:** A `git grep -E` sweep whose pattern contains `\b` prints nothing on macOS and reads as clean, when the same pattern matches on Linux.

**Cause:** BSD regex has no word boundary. A `-E` sweep whose pattern contains `\b` prints nothing and reads as clean. Run word-boundary sweeps with `-P`, and probe that `-P` matches a known word before trusting an empty result.

**Fix/Lesson:** Use `-P` for word boundaries, and probe the pattern against a known word before trusting an empty result.

**Prevention:** Add a positive control to every word-boundary sweep. First run the pattern against a known word it must match. The match proves the pattern works.

---

### 36. A scoped sweep must be proven to stay in scope

**Symptom:** A script accepts a module path but does not pass it to `git grep`. The script returns hits from the entire repository. Readers skim the list and miss real hits among the noise.

**Cause:** The scoping argument was accepted but not threaded into the grep. The sweep reports every match in the repo as if it were scoped to the module.

**Fix/Lesson:** After scoping a sweep, assert that zero hit lines fall outside the scope. A sweep that cannot prove it stayed in scope is a repository-wide sweep.

**Prevention:** Every scoped sweep ends with a scope assertion: `if any hit line is outside the module path, exit 1`.

---

### 37. A test that asserts a field name the implementation exposes, rather than the shape the specification names, passes a defect

**Symptom:** A test asserts that a field named `foo` exists on the result, and passes. The specification names the field `bar`. The implementation exposed the wrong name and the test did not catch it.

**Cause:** The test's assertion was written from the implementation's surface, not from the specification's shape. The test proves the implementation is self-consistent, not that it is correct.

**Fix/Lesson:** Assert specification shapes with `deepEqual` against the specification's literal. A field name the implementation exposes that the specification does not name is a defect the test should fail on, not pass on.

**Prevention:** Write the expected shape from the spec, then implement to it. Never copy the implementation's field names into the test.

---

### 38. A checkpoint declared from memory skipped a wave

**Symptom:** An agent declares a checkpoint "proceed" from recollection, and a wave that was never released is treated as released. The next wave starts on a false premise.

**Cause:** The agent computed checkpoint eligibility from memory rather than from the plan text and the recorded evidence. Its memory was wrong. It had never recorded the evidence.

**Fix/Lesson:** Compute checkpoint eligibility from the plan text and the recorded evidence, never from recollection. Run `checkpoint-check.sh <plan> <n>` and read its output.

**Prevention:** A checkpoint is a gate, not a judgment. Use the script as the authority. Do not rely on memory.

---

### 39. Documentation written by one hand from the specification while the code was written by another from the keyboard diverged on a field name

**Symptom:** The docs say `color.interactive`. The code reads `color.primary`. Both pass their own suites. Only a consumer that reads both sees the difference.

**Cause:** The agent that changed the public surface did not write its documentation in the same pass. The doc agent worked from the spec. The code agent worked from the keyboard. See Rule 23.

**Fix/Lesson:** The agent that changes a public surface writes its documentation in the same pass. A second agent's summary is not evidence and is not read.

**Prevention:** One agent changes the surface and its docs in one pass. A doc change without a code change in the same commit warrants review. A code change without a doc change in the same commit is a defect.

---

### 40. A `shadow*` collapse dropped layers and spread on native for as long as React Native lacked `boxShadow`

**Symptom:** A shadow approximation that collapsed multi-layer shadows to a single layer and dropped spread was kept past the React Native version that added `boxShadow`. Native rendered the wrong shadow for months after the approximation's reason ended.

**Cause:** The approximation was written when React Native could not render `boxShadow`. When React Native gained the capability, the approximation was not retired because no one re-checked the floor.

**Fix/Lesson:** When a platform gains a capability, retire the approximation and its loss report in the same release. An approximation that remains after it is no longer needed is a silent defect.

**Prevention:** Every exception in the plan's exception register is revisited at every floor change. An approximation with no revisit date is a defect.

### 41. A warm npm cache served a tarball the registry had already deleted, so local `npm ci` passed while CI returned `403`

**Symptom:** Every CI `test` job fails at `npm ci` with `npm error 403 Forbidden - GET https://npm.pkg.github.com/download/@scope/package/1.0.0/<shasum>` and `Permission permission_denied: read_package`. The same lockfile installs cleanly on the developer machine. The `403` looks like a permissions problem, but the token has read access.

**Cause:** A same-version republish (delete, then publish `1.0.0` again) changes the tarball shasum. Every consumer lockfile still pins `resolved: .../1.0.0/<old shasum>`. GitHub Packages answers `403`, not `404`, for a deleted tarball. Locally, npm's content-addressable cache serves the old tarball by integrity hash without contacting the registry, so `npm ci` cannot see that the pin is dead. A verify script that runs `npm ci` against the warm cache is not CI-faithful for this failure.

**Fix/Lesson:** After any same-version republish, refresh every lockfile in every consumer. List the paths (root, `src/_test`, `hosts/web`, `hosts/expo`), not just "the ones that changed". Two gates are permanent. The freshness check compares each pinned `@scope` shasum with `npm view <name>@<version> dist.tarball` and fails on any mismatch. Run it in CI before the first `npm ci`. Mirror it in the local verify script. In that script, use `npm ci --cache "$(mktemp -d)"` so the local cache cannot hide a deleted tarball. Evidence for "CI green" is a `gh run watch` conclusion on the pushed commit, never a local pass.

### 42. `npm unpublish` returns `E405` on GitHub Packages

**Symptom:** `npm unpublish @scope/package@1.0.0 --registry=https://npm.pkg.github.com` fails with `npm error code E405` and `405 Method Not Allowed`.

**Cause:** GitHub Packages does not implement the npm unpublish endpoint. Version removal is a GitHub Packages API operation, not an npm one.

**Fix/Lesson:** Query the version id with `gh api /orgs/<org>/packages/npm/<package>/versions --jq '.[0].id'`, delete it with `gh api --method DELETE /orgs/<org>/packages/npm/<package>/versions/<id>`, then push so CI republishes. Never `npm unpublish`, never a local `npm publish`.

### 43. A React Native Web `<input>` keeps its intrinsic minimum width and overflows its wrapper

**Symptom:** At narrow widths a password, number, or search field renders a few pixels wider than its wrapper. For example, an inner `<input>` is 186px inside a 180px wrapper. The wrapper's border or an adjacent control is pushed out or clipped.

**Cause:** React Native Web renders `TextInput` as `<input>`, and a browser `<input>` has an intrinsic width with `min-width: auto`. Flex `flex: 1` lets it grow but not shrink below that intrinsic width.

**Fix/Lesson:** The `TextInput` atom sets `minWidth: 0`, so every composite that embeds it can shrink. Patching each composite individually leaves the next one broken.

### 44. An SVG icon adapter that rewrites root fill and stroke turns stroke glyphs into filled shapes

**Symptom:** Checkmarks, sync arrows, and every `*-outline` glyph render as filled wedges or blobs. Filled glyphs look correct. The defect is not uniform, so it is easy to blame the icon set.

**Cause:** Stroke glyphs depend on their own classes or attributes (`fill: none`, a stroke width). The adapter did not load them. It set `fill` and `stroke` on the root element of every glyph. Open polylines received a fill.

**Fix/Lesson:** An adapter sets color through the one attribute the icon set documents. Use `fill` for filled sets, `stroke` for stroke sets, or the set's own color prop. Never set both attributes. Every host maps semantic names through one committed manifest. An unmapped name gives a `console.error`, not a silent placeholder, so the zero-console-error gate detects it. This prevents a `?` placeholder from passing every gate and appearing in a regenerated visual baseline.

### 45. A unit test read a sibling host's `node_modules`, passed locally where every host was installed, and failed in the CI job that installs only its own directory

**Symptom:** `src/_test` passes locally and in the local verify script. In the CI `test` job a unit test fails with `ENOENT ... hosts/web/node_modules/@scope/package/data/manifest.json`.

**Cause:** The test resolved a data file through `hosts/web/node_modules`. On the developer machine every host had been installed by an earlier gate, so the path existed. The CI `test` job installs `src/_test` only.

**Fix/Lesson:** A test directory reads installed packages from its own `node_modules` and declares them in its own `package.json`. Anything a test needs from another directory of the repo is either a tracked source file or a declared dependency. A CI-faithful check for this class is to run the unit suite with every other `node_modules` moved aside.

---

### 46. A generated artifact hand-written to agree with the implementation

**Symptom:** A check comparing the implementation against a "generated" oracle passes while both are wrong.

**Cause:** The oracle's values were transcribed from the source by hand, so the comparison is self-confirming. A hand-written oracle cannot detect upstream drift because it has no source to regenerate from.

**Evidence:** `button.height` read 40 in both the oracle and the spec sheet while `@carbon/styles` declared the root at `$default: 'lg'` (48). The oracle agreed with the implementation because the oracle was written from the implementation.

**Fix/Lesson:** Parse the source, record a `method` per value (`parsed`, `inherited`, `transcribed`, `none`), and regenerate in CI with a copy-aside byte compare. Detection question: for every generated artifact, name the command that reproduces it from source, and if none exists it is not generated.

---

### 47. A check whose pattern cannot match the real artifact format

**Symptom:** A validator reports clean forever and its selftest passes.

**Cause:** The selftest plants a fixture in a format the real artifact never uses. The validator's pattern matches the fixture but not the real artifact, so the check is inert on real input.

**Evidence:** The plan close checker's blank-evidence rule matched zero of 14 genuinely blank lines. Real plans write `- Label:` (a markdown list item), but the pattern required a line starting with a letter. The selftest used `SelftestBlankLabel:` without a dash, a format no real plan uses.

**Fix/Lesson:** Every checker rule ships a fixture derived from a real artifact. Treat a rule as absent if it cannot be shown to fire on real input. Does the selftest fixture use the actual artifact format? If not, the rule is inert.

---

### 48. Full-roster verification after every component edit stalled the loop

**Symptom:** Each component fix ran the full browser suite for the library, at a cost of minutes per iteration. The fix loop stopped converging. Sessions ran out of context before a batch closed.

**Cause:** Verification had one speed. A one-line edit ran the same suite that proves a release. Checking one component cost the same as checking every component under every template.

**Evidence:** A component library's fidelity pass ran its complete Playwright suite for every row under every profile after each defect fix. A batch of eight components took most of a day of wall-clock verification. The plan that tracked it grew past 150 KB.

**Fix/Lesson:** Use three verification speeds, each with its own work. Run per-component `check` after each edit (lint, purity gate and the component's tests). Run `batch` every 8-12 components (browser gates for the batch's families, measurement, screenshots and docs regeneration). Run full `verify` only at milestones (clean installs, entire suite, fire runner, baselines and native gate). What does the smallest verification command run? Is it proportional to the change?

---

### 49. Reference geometry transcribed from upstream stylesheets by judgment

**Symptom:** A spec sheet agreed with its oracle. Both agreed with the upstream design system's docs. In a browser, the rendered component still measured differently from the upstream component.

**Cause:** A person or model took oracle values from upstream SCSS and resolved mixins, defaults and density overrides by judgment. A wrong judgment produced a confident number labeled `parsed`. Nothing compared the number to a real render.

**Evidence:** A button height oracle read the root size default from one SCSS file. A component-level `layout.use` override in another file set a different default. Both files were "parsed", but the resolved value was the reader's guess at which default won.

**Fix/Lesson:** Measure the rendered upstream component. For a web reference, render the pinned upstream package in the same browser and read computed geometry. For a React Native reference, parse the component's style objects, not its documentation. If stylesheet transcription is unavoidable, mark it `transcribed` and give the reason. Never label it `parsed`. For each reference value, name the command that measured it from a render.

---

### 50. A silent icon fallback drew one design system's glyphs under another's theme

**Symptom:** Every icon rendered, no console error, every zero-error gate green - and the second theme showed Carbon's glyphs on every component, for weeks.

**Cause:** The icon manifest had a column per host adapter, not per theme, and every host resolved every semantic name to the same icon set. Switching the theme switched colors, radii and type, and left the glyphs alone. Because a glyph did render, nothing was missing to report.

**Evidence:** The icon manifest had Carbon and legacy columns but none for the second theme. Both host adapters imported the Carbon icon package. A notification under the second theme drew the second theme's colors around IBM's 32-grid warning triangle.

**Fix/Lesson:** Icons are theme tokens. Each template carries its own glyphs. The component library declares every icon name it needs. If a theme lacks an icon, its build fails and names every missing icon. Never draw another set's glyph as a fallback. A fallback that renders a glyph is invisible to every automated gate. Switch templates and compare the glyphs. If none change, the icons did not come from the theme.

---

### 51. A visual baseline recorded from the first render ratified its defects

**Symptom:** Pixel-exact regression tests passed on every run while the component they guarded had a visible layout defect from its first day.

**Cause:** The baseline screenshot was recorded from the first render, before any check had said the render was right. From then on the regression test asserted "unchanged", and unchanged included the defect. A later fix failed the test, and the failure was read as a regression.

**Evidence:** A field composite recorded its baseline with nested borders: both the wrapper and the inner input had frames. Six batches later, the frame ownership fix broke the baseline. The fix was initially reverted as a visual regression.

**Fix/Lesson:** A baseline is the last gate, never the first. First pass the structural, measurement, perceptual diff and accessibility gates. Review the batch's contact sheet before recording the baseline. Review each baseline update with its diff attached. Never take new snapshots automatically. For each baseline, name the checks that passed before recording it.

---

### 52. An enforcement job read packages it never installed, and the local replay ran it against an install left by an earlier gate

**Symptom:** The local verify script replays every CI grep gate and reports success. In CI, one gate fails with `ENOENT ... _test/node_modules/<package>/metadata.json`.

**Cause:** A data-validation gate lived in the job that holds the `git grep` gates, which checks out and runs scripts but installs nothing. The script it called resolves the pinned upstream packages from `_test/node_modules`. Locally the replay ran the gate in the working tree, where `_test/node_modules` existed from an earlier test run, so the missing install step was invisible. Entry 45 is the same class for a unit-test job.

**Fix/Lesson:** A CI job installs everything its steps read. A step that reads installed packages follows an install step in the same job. Local replay reproduces the job's filesystem, not the developer's. Before replaying a job, set aside every `node_modules` that the job does not install. Restore them afterwards. For each gate that runs a script, which install step in its job provides the script's imports?

---

### 53. A custom-scheme deep link opened with `simctl openurl` stopped at the iOS "Open in" prompt

**Symptom:** A simulator gate builds and installs the app. The command `xcrun simctl openurl booted "app://..."` returns `ok`, but no report or route appears. The timeout screenshot shows the home screen with an "Open in [App]?" dialog.

**Cause:** Current iOS asks the user to confirm a custom URL scheme opened from outside the app. `simctl openurl` delivers the URL to SpringBoard, which shows that dialog, and no `simctl` command can tap it. The same link on the Android emulator (`am start -a VIEW -d`) needs no confirmation, so a driver written against Android passes there and stalls on iOS. Reading the CLI output alone misleads: the opener reports success, and an unrelated line (the dev-client URL `expo run:ios` prints) looks like the cause.

**Fix/Lesson:** Look at the failure screenshot before reading logs. The device shows the state. The log shows the action the driver attempted. On iOS, drive an automated walk without a deep link. Launch the app with `simctl launch`. Have the app pull instructions from the test server. A build-time flag such as an `EXPO_PUBLIC_*` variable enables that mode and names the server. Alternatively, use a driver that can tap. Keep testing deep links where the platform does not prompt.

---

### 54. A render-comparison gate compared generated ids, so one gate failed on every labelled component and another could never fail

**Symptom:** The first components that use a generated id as a part label failed the accessibility-identity gate under every template. They were a checkbox, a text field and a select. The trees differed only in `aria-labelledby=_r_1_` versus `_r_0_`. At the same time, the enum coverage gate passed a planted edit that made both enum values draw the same frame.

**Cause:** Both gates render the same component more than once and compare the outputs. One compares accessibility trees across templates. The other compares `innerHTML` across enum values. React's `useId` returns a new id on every mount. This changes `id` and id-reference attributes in each render. The identity gate always saw a difference and failed. The coverage gate always saw a difference and therefore passed. Icon was the only earlier component and has no ids, so neither gate had seen this case.

**Fix/Lesson:** Before comparing two renders, normalize values that legitimately change between mounts. Serialize each id reference as the position of its target (`@3` or `@missing`). Alternatively, blank id and id-reference attribute values. After normalization, prove the gate still detects a planted defect. A comparison that has never seen its subject vary can be vacuous. Does any compared output change on remount when the inputs are identical?

---

### 55. A pixel comparison between two pages measured the pages, not the component

**Symptom:** A component's measured geometry matched its rendered reference to the pixel. The perceptual gate still measured a difference of 5 to 20 percent. The contact sheet showed text in a serif fallback.

**Cause:** The geometry check missed four page-level differences. The test page loaded no font files, so text used the browser default. The reference stylesheet set the body font, and the harness overrode it. The reference reset zeroed heading margins and changed line heights. After the first cell, each cell had a fractional offset on one page and a whole-pixel offset on the other. This changed anti-aliasing at each glyph edge. The reference stylesheet also requested grayscale font smoothing, which the test page did not.

**Fix/Lesson:** Before comparing pixels, make both pages identical except for the component. Serve the pinned font files. Declare every family either page names, including a native-style family name used by a mobile reference. Set no body font in the harness. Give each layout box around a cell a whole-pixel size, or place cells at fixed row intervals. Apply the reference's text smoothing to both pages. Wait for `document.fonts.ready` before reading anything. Without the component, would both pages render identically?

---

### 56. A cross-test gate lost its data when a sibling test failed

**Symptom:** The browser accessibility-identity gate failed with "expected at least one key, received 0" when any other browser test in the file failed first. It had passed while all other tests passed.

**Cause:** Three per-template blocks filled a module-level map in their `beforeAll` hooks. A later test compared the map. If a test fails, the runner discards the worker and starts a new one for the remaining tests. The new worker evaluates the module again with an empty map.

**Fix/Lesson:** A test never reads state from another test or another block's hook. It collects the values it compares itself. Does the test still pass when run alone with `-g`?

---

### 57. A focus ring drawn on one part left the browser's own ring on the focused element

**Symptom:** A brand-reach test collected every drawn outline after focusing a component cell. It found two rings on a checkbox and a select. The theme drew one on the box or frame. The focused pressable drew a one-pixel `rgb(0, 95, 204)` ring. Unit tests passed because they asserted the theme's ring and the absence of an inline outline width on the pressable.

**Cause:** The component drew its focus presentation on a child or parent of the focusable element. The focusable element kept the user agent's `:focus-visible` outline. The web view resets that outline on elements it styles itself, such as a text input, but not on a pressable view. A unit test reading inline styles cannot see a user-agent style.

**Fix/Lesson:** If another part draws the focus ring, set `outlineStyle: 'none'` on the focusable element. Assert the style in the unit test. After keyboard focus, the browser gate lists every element in the cell with a drawn outline. It expects only the theme's ring. After `Tab` reaches the component, how many outlines does the cell draw?

---

### 58. Measuring a web-component reference read its boxes mid-animation and through the wrong tree

**Symptom:** The web-component reference reported changing fractional positions for a floating label (`y: -4.68`, then `13.24`). It reported the body text style for a slotted label. A grouped selector matched nothing.

**Cause:** The shadow DOM reference has three relevant properties. Its label animates after the value arrives. `document.getAnimations()` does not list animations inside shadow roots, so the readiness check saw none. An element inside the shadow root styles the slotted text. The host owns the text nodes but does not style them. Splitting the entire comma-separated selector list on a shadow-crossing combinator does not work.

**Fix/Lesson:** Give a shadow DOM reference time to settle before polling for quiet. Read a slotted text's style from the shadow element that styles it (`styleOf`). Resolve selector alternatives one at a time. Within each alternative, cross shadow roots segment by segment. Do two consecutive runs give the same numbers? Does the font family match the reference stylesheet?

---

### 59. An app test host that had only ever rendered one component broke when the catalog grew

**Symptom:** The application's offline test host passed for months. It failed when the component library first shipped more than one component. Every text-input cell reported `ReferenceError: document is not defined` inside the web build of React Native. After the host supplied the missing global, the server-driven walker test passed all assertions but ran the process out of memory.

**Cause:** A one-component catalog could not reach two latent defects. The web text input reads `document.activeElement` in a layout effect without a DOM guard. The test renderer runs effects, but Node has no `document`. The autopilot screen also increased a counter on each poll, which rendered the entire walk again. With one component the render took less than the 20 ms poll interval. With 62 cells it took longer, so poll updates accumulated faster than `act` could drain the renders. The same render ran every second on the device.

**Fix/Lesson:** Supply only the global the dependency reads without a guard. Here that is a frozen `document` with `activeElement: null`, and no `window` so DOM detection stays off. Do not provide an unnecessary DOM. Changes to a poll count or clock must not render an expensive subtree again. Build the subtree once per real input (`useMemo` on the command) so React skips it. A test that expects "the whole catalog" must compute the count for the subset it walks. Does the host pass with ten times as many components? Does interval-driven state render a list again?

---

### 60. A native geometry gate failed on every cell because its web baseline was wrong

**Symptom:** The first native milestone run walked all 62 cells on iOS and Android with zero errors. It then failed 143-150 width checks per platform against the web walker. On native, cells with text were 3-19 points wider and fields and selects were 100-150 points narrower. This held under every template.

**Cause:** Four defects caused this, three on the reference side. The web host's committed IBM Plex Sans files were HTML pages with `.ttf` names. The browser drew a fallback face, but the font check passed because it compared token names, not loaded fonts. The web walker measured before its declared faces loaded. Even the second template's family was measured in the fallback. Neither host carried the mono families, so each platform drew code in its own system monospace.

The component defect was in the field and select. They grew from `flex: 1`, a zero basis in native layout. In a container sized to its content, they collapsed to their padding. The browser input's intrinsic width hid this on web.

**Fix/Lesson:** Before blaming the platform under test, prove that the reference drew the named faces. Check `document.fonts` status after an explicit load, not the token. Load every declared face before the first render. Ship every family a type set names on each host, using the same binaries. A component that fills its container declares the frame it is shown in. It grows from its content (`flexBasis: 'auto'`), never from zero. If every template disagrees in the same direction, is the baseline drawing what it names?


---

### 61. Android ignored every runtime-loaded font, and Linux Chromium hinted the baseline

**Symptom:** After the web baseline used its real fonts, Android still failed the native gate for monospace (91pt versus 122pt on web) and some labels. Short strings appeared to need a percentage allowance. Android widths were identical under IBM Plex Sans and the second template's family. iOS widths differed between them, as the web widths did.

**Cause:** The runtime font loader registers each face under an alias (`IBM Plex Sans_normal`). Android requires the registered name for `fontFamily`. It drew its system sans for every theme family. The font loader on iOS resolved the family name inside the font file. The sans difference was hard to see because Plex Sans and the system sans are within a few points. Chromium on Linux also hints glyph advances to whole pixels by default. The CI web walker measured `Error text` at 63px. The font's advances give 65.19px, which macOS, iOS and Android all draw.

**Fix/Lesson:** On Android, embed each theme family at build time with one face per weight. Use `android.fonts` in the `expo-font` config plugin. Then `fontFamily` and `fontWeight` resolve to the right file. Include exactly the weights the type sets name. Run browsers used for cross-platform text measurements without hinting (`--font-render-hinting=none`). Reproduce CI-only measurements in the CI image before reasoning about them. Never set a tolerance from unexplained differences. Does the same cell measure differently under two templates with different families on every platform?

---

### 62. A visual review passed twice while a planned gate stood unbuilt

**Symptom:** Every automated gate passed through a milestone, and two reviewer reads of the contact sheets passed. Under two templates the danger button drew the same gray as a disabled button, at an indistinguishable 1.71:1 contrast. An outlined button label under one template was 1.29:1. The gate definition named a contrast check from the start. No test implemented it.

**Cause:** A reviewer reads the sheet for shape and placement and sees the design intent, not the pixels. Two states with different names appear different to the reviewer. The plan listed the clause, but nothing tied it to a test. The missing check was invisible because a passing suite says nothing about checks nobody wrote.

**Fix/Lesson:** Give each gate clause a row in a census fixture, with the title of the test that enforces it. Assert that each title exists and each spec declares exactly the listed number of tests. If a reviewer finds a defect, add a check before fixing it. Examples are text contrast on the real backdrop and distinct paint for enabled and disabled states. Prove the check fails on the defective data before correcting it. For each cell, ask which color distinguishes the state from its neighbors. If none does, the gate lacks a rule.

### 63. A part left out of a reference comparison hid a control that no longer read as itself

**Symptom:** Under one template, a select drew no trailing indicator in any state on web or on either simulator. It looked exactly like a text field. Every gate passed. Even the comparison with that template's reference passed, although the reference draws an arrow in every state.

**Cause:** Two decisions compounded. The indicator shape enum represented presence (`shown`/`hidden`), not shape. A template that needed a different drawing from the component's glyph could only pick "hidden". The comparison with that reference used a manual list of parts. The list omitted the indicator "because the reference draws its own arrow, not a glyph". The check that could have found the problem did not measure it.

**Fix/Lesson:** A part gets its drawing from an icon role (`dropdown_indicator`), never an enum. The component requests the role. Each template supplies its own drawing, including the reference component's shape. An enum decides structure or behavior. Do not offer a value that no template picks.

Measure each part against every reference that draws it. If a reference omits the part, record the reason and the upstream selector that proves it draws nothing there. Assert the probe so the omission fails if the reference starts drawing the part. On the contact sheet, check that each control remains recognizable under every template, not just that its colors match.

### 64. Fidelity gaps arrived one review at a time

**Symptom:** Each milestone review found a different class of mismatch with the reference. First it was a missing indicator, then a 4px inset, then a glyph half a pixel low. Each discovery cost a full republish and native run. Every automated gate passed each time.

**Cause:** The gates compared resting states in the light scheme. They used a manual part list and compared CSS properties rather than pixels. They did not compare hover, keyboard focus, press or dark mode. Each review found a difference the gates missed. A difference no token could represent lived in component branches or was absent. Examples include an inner or outer focus ring, an outline that thickens on focus, and a translucent disabled color.

**Fix/Lesson:** Before a fix round, compare every built row with every reference in every sample state. Compare enabled states again under hover, keyboard focus and press. Use light and dark schemes and set aside no expected gaps. Resolve the whole list in one amendment. Keep the same comparison as a gate. If templates cannot express a difference, add a role-grid cell and make each template fill it from its own system. Compare rings and shadows by pixels, not by CSS. Systems can draw the same ring with an outline, a border with inset shadows, or a separate element.

### 65. A reference page measured the wrong thing and the gate agreed with a defect

**Symptom:** The checkbox box sat 3px left and 1px above the reference. The web-component reference's error colors never matched, and a disabled label compared as white. Measurements either passed or misled the reader in all three cases.

**Cause:** The harness read the positioned pseudo-element's offset but not its margin. It themed the web-component reference with only the colors in the template's mapping table. Every other system color fell back to the component's defaults. The harness read the slotted label's style from the wrong shadow element. It followed the light DOM parent for opacity instead of the slot that renders the label.

**Fix/Lesson:** Theme the reference page with the full source scheme that the template records. Include margins in positions. Read styles from the element that paints them. Follow the rendering tree for opacity (`assignedSlot`, then parent, then shadow host). If a measurement disagrees with a screenshot, sample the pixels. The gate must reproduce the pixels.

### 66. An exemption one comparison honored and another did not

**Symptom:** A clean install brought in a newer browser. In both schemes, invalid text field states exceeded the pixel budget against the web-component reference by a fraction of a percent. Every part comparison still agreed.

**Cause:** The reference omits the error icon, with a reason and a probe proving it never draws one. Our field draws the template's icon by design. The part comparison skipped the omitted part. The pixel comparison still counted the icon in the same screenshots. The state was just under budget until the rasterization change put it over.

**Fix/Lesson:** Declare an exemption once. Apply it in every comparison of the same thing. The omission carries `mask`, and the pixel comparison excludes that part's box. Reject a mask that covers the part used to align the comparison. Prove the rejection with a fire row. A state that passes by less than a browser update can change is a latent defect. Diagnose it from the saved screenshots before increasing the budget.

### 67. A reach check written as an allowlist failed on correct output

**Symptom:** A brand-reach check committed one step earlier failed on its first run against the published packages. It rejected a button ring's page-color line, a checkbox outline that darkens on focus, and an invalid field that thickens its error outline.

**Cause:** The check could not run until the packages published, so it entered the repository untested. It allowed brand colors and a page color found by walking up from the focused element. That walk starts at the button's own fill. The check flagged legitimate template focus colors as defects. It treated a width-only focus change as no drawing.

**Fix/Lesson:** Compare the same parts with and without the layer. If the layer overrides a color value the unlayered template draws there, expect the layer's value. Leave unrelated drawing choices to the template. Read rings as zero-offset, zero-blur spread layers, not elevation shadows. If inputs are not published yet, run the check against a local link before committing. Plant a defect of the class the check guards. Here the defect is a literal role cell that the brand cannot reach.

### 68. Local verify and CI tested different library commits

**Symptom:** The consumer's full local verify passed every phase and every e2e test. CI after the push failed its unit tests at once with `theme is missing required tokens`. The error named a token that the new contract removed.

**Cause:** The consumer links the library from a sibling checkout. The local checkout used the milestone branch. CI checked out the library without a ref, so it got `main` and the old contract. The mismatch stayed invisible while theme packages kept their contract. A same-version republish with a changed contract makes `main` incompatible with the registry until the library branch merges.

**Fix/Lesson:** Pin a sibling dependency that CI checks out in one tracked file. Every workflow reads that file. Local verify starts only when the sibling checkout matches that ref as last pushed and has a clean tree. Local and CI passes then describe the same commit. Return the pin to `main` in the change that merges the branch it names.

### 69. Every native screenshot showed a system dialog, and the gate passed

**Symptom:** The Android native gate passed with complete reports and no assertion failures. All 21 Android family screenshots still showed a Pixel Launcher not responding dialog over a dimmed app. The previous run's screenshots were clean.

**Cause:** An emulator under load reports that the launcher is not responding. The prompt takes focus from the app. Measurements come from inside the app and are unaffected. The driver takes screenshots from outside the app, but nothing checked what they showed. Only the reviewer reads them.

**Fix/Lesson:** Check that evidence is readable before capturing it. The driver switches error prompts off and closes system dialogs. Before each screenshot, it uses `dumpsys window` to require focus on the app's own activity. A screenshot of any other window fails the walk. A green gate with unreadable evidence is not a pass.

### 70. A primary-reference layout choice hard-coded where the web-component reference has no counterpart

**Symptom:** The contact-sheet read found the second template's extra-large and 2x-large buttons drawing their label at the top of a pill. Every gate was green.

**Cause:** The primary reference keeps a tall button's label where the default height puts it, at the top, and the component carried that rule in code. The web-component reference has no tall button sizes, so no fidelity comparison covers those states, and the vendor choice sat in a generic component unseen.

**Fix/Lesson:** A layout choice for particular sizes or kinds is a design-system decision. Represent it with an anatomy enum the template answers, even when only one reference states it. When writing a component branch, ask whether another design system could choose differently. If yes, put the choice in the template, not in code.

### 71. A pixel gate passed on macOS and failed on Linux CI

**Symptom:** The library's full local verify passed, including every browser fidelity test. The first CI run after the push failed four of those tests. A pixel below a checkbox read `rgb(195, 234, 255)` against white. Two text field states measured 2.03-2.1% against a 2% budget. A Linux container on the same machine reproduced the exact numbers.

**Cause:** Linux Chromium draws text with LCD subpixel antialiasing and hinting. macOS draws grayscale text and never hints. The page's `-webkit-font-smoothing: antialiased` affects only macOS. Colored fringes and shifted glyph edges changed nearby pixels more on one side of the comparison. Verify had run these gates only on macOS, so it had not exposed the difference.

**Fix/Lesson:** A pixel gate fixes text rasterization just as it fixes the fonts and viewport. Launch the browser with `--disable-lcd-text` and `--font-render-hinting=none` for unhinted grayscale text on every OS. Before the first CI run, run the new pixel gate once in the CI Linux browser image. A local verify on another OS does not use the same rasterizer.

### 72. An accessibility prop that worked everywhere else crashed the Android Release build

**Symptom:** The Android native gate timed out on every theme without a report. The timeout screenshot showed the launcher. iOS and web passed. logcat showed that the process died about a second after launch.

**Cause:** React Native backs `accessibilityRole` with the narrow TalkBack enum. It throws `IllegalArgumentException` for unsupported ARIA names such as `option`, `listbox`, `tooltip`, and `dialog`. iOS accepts those values. The crash appeared only in the Android Release build, and the driver suppressed the error dialog that would have exposed it.

**Fix/Lesson:** Pass semantic names through `role`. It maps the full ARIA vocabulary and gives a null mapping instead of throwing. Use `accessibilityRole` only for values in the TalkBack set. Treat a native walk with no report as a crash until logcat proves otherwise. On each timeout, capture logcat and the app pid.

### 73. An Android text box was three points taller than the token line height

**Symptom:** Every tooltip cell measured three points taller on Android than on web and iOS (45x19 against 45x16), all templates and all states alike.

**Cause:** The tooltip wrapped its string anchor in a bare React Native `Text` with no theme type. Each platform drew it with its system font and default line height. Every other text run used the library's `Text` atom and matched. The first fix set `includeFontPadding: false`. That shrank the box and hid the real cause.

**Fix/Lesson:** Every text run in a component renders through the theme's `Text` atom (or an explicit `typeStyle`), never a bare platform `Text`. The anchor now does, with no platform style, and it measures within a point of the web on Android and iOS. When one component's text disagrees across platforms and the rest agree, look for the run that skipped the theme before switching off a platform default.

### 74. A fixed-position popover shrank to a column of single glyphs on Android

**Symptom:** Android screenshots showed the tooltip bubble drawing its label one character per line, though every measurement the gate checked on the cell itself was plausible. The second template's dialog also ran off the screen, centered on its 640-wide showcase stage.

**Cause:** React Native has no `position: fixed`. On native the layer fell back to `position: absolute` inside its own wrapper. No overlay host was mounted. A column flex parent bounds an absolute child's cross axis to its own width (the 45-wide anchor). The layer used `measureInWindow` window coordinates inside that box. The first fix branched on the platform inside the tooltip. This broke the rule that only a dispatcher reads the platform.

**Fix/Lesson:** Render overlays through one `OverlayHost` at the app root. Positioning behaviors own every layer mode. On each platform a layer uses its host's coordinate space. A scrim fills the host, and a menu sits at its `x`/`y` in the host. On native, an anchored layer converts the anchor's window rect to host coordinates. It flips or clamps against the host's size. A host in a bounded box, such as a showcase stage, keeps layers in that box. A native overlay without a host warns once. Prove the host is mounted before trusting an overlay screenshot.

### 75. A debug short-circuit switched off the theme contract check for a whole batch

**Symptom:** `createSystem` built under a theme package that lacked the newest tokens without complaint, and every gate stayed green.

**Cause:** While a contract amendment was unpublished, a session edited `if (!presence.empty)` to `if (false && !presence.empty)` so local runs could proceed, and the edit stayed in the working tree. No gate fires on a disabled check, because its silence looks the same as a pass.

**Fix/Lesson:** Before committing an inherited working tree, read every line. Search the added lines for `false &&`, `true ||`, `.only(` and `.skip(`. Publish an unpublished dependency or link it locally. Never disable the check that would notice it.

### 76. A stylesheet loaded for one reference reached into the other reference's shadow DOM

**Symptom:** The web-component reference's dialog actions measured 60px tall instead of 40, so the template answered an actions height of 100 instead of 80. The Modal action selector only came out right after the web-component reference page was decontaminated.

**Cause:** The web-component reference rendered on a page that also loaded the primary reference's stylesheet. Its global `*{box-sizing:inherit}` reset overrode the web components' `:host` rules inside their shadow trees.

**Fix/Lesson:** Each reference renders on a page that loads only its own styles. The web-component reference page loads no primary stylesheet. When a reference measures an implausible number, check what else on the page can reach it before writing that number into a template.

### 77. A borrowed cousin token hid a fidelity gap behind a deleted comparison

**Symptom:** Menu shortcuts crowded their labels on every contact sheet. Later, the web-component reference's Menu measured 121 wide against 112 after its width comparison was restored.

**Cause:** Menu read the field family's icon gap and the label's own type for its item gap and shortcut. The width comparisons that would have failed were deleted with a "waits on" note, which is an expected gap kept outside `expected-gaps.json`.

**Fix/Lesson:** Give each distinct visual run a contract cell (`control.menu_item_gap`, `type.menu_item_shortcut`, `color.menu_item_shortcut`). Each template answers the cell from its own source. Do not remove a comparison while waiting for the cell. Record the gap in `expected-gaps.json`, where it expires.

### 78. Web-only styles rendered differently on iOS and Android without failing any gate

**Symptom:** Native screenshots showed a state-layer halo on the second template's switch at rest. An unselected small switch drew a check mark. Every tooltip caret sat at the bubble's left edge. Geometry gates passed on all three platforms.

**Cause:** React Native ignores the web style `visibility: 'hidden'`. CSS centers a box with `left: 0, right: 0, margin: 'auto'`, but native layout keeps it at `left: 0`. The second attempt used `left: '50%'` with a negative half-width margin. It still landed one padding short. Native layout resolves the absolute child's percentage against the parent's content box, not its padding box. The walker measures cell boxes, not paint inside them.

**Fix/Lesson:** Hide with `opacity` or a transparent fill. Center an absolute part with a full-span absolute row (`left: 0, right: 0`) that centers an in-flow child, using no percentages or auto margins. The purity gate now rejects `visibility` in shipped source. Native screenshots get a layer-4 read every milestone, because a matching box can still hide a native-only drawing.

### 79. An anchored layer flipped and never clamped on native because the viewport was zero

**Symptom:** A bottom-placed tooltip drew above its anchor on iOS and Android, and a menu opened near the right edge ran off the screen.

**Cause:** The positioning behaviors read `window.innerWidth`, which is undefined on native, so every placement computed against a 0x0 viewport. The hosted menu also measured from its open effect, before the host had mounted its surface.

**Fix/Lesson:** On native the viewport comes from `Dimensions` (and the host's measured size when hosted). A layer the host mounts later measures from its own `onLayout`, not from the effect that opened it.

### 80. The test page's own cell border pushed a perceptual diff over budget

**Symptom:** The dark TextArea comparison with the web-component reference had a 2% budget. It failed at 2.01% on one machine and 2.02% in the Linux CI image. It had passed at 2.00% on another machine. Every dark state sat between 1.4% and 2.0%, while light states stayed under 0.9%.

**Cause:** The measurement page places cells at a fixed 160px row interval. Each cell draws a dashed border. The TextArea is taller than the row, so the cell's bottom border crossed it. Each screenshot crops to the field, which sits at a different offset in each cell. The border therefore appeared at a different height in each image. On a dark backdrop the line counts as a mismatch. On a light backdrop it falls below the pixel threshold.

**Fix/Lesson:** Keep the border width of a measurement cell but make the border transparent. This preserves measured positions and keeps harness pixels out of the screenshot. Fail a guard test if a measurement cell paints a border, outline or shadow. If one scheme's diffs are consistently higher for the same component, look for harness pixels before tuning the component or budget.

### 81. A unit test passed only while a timer had not fired yet

**Symptom:** A tooltip test failed in about one run in four on a faster machine, and had passed every run before. Nothing in the component or the test had changed.

**Cause:** react-native-web answers `measureInWindow` from a `setTimeout`, and React's `act` waits for microtasks, not timers. The test read the caret's edge right after rendering. When the timer had not fired, it saw the unmeasured placement. When it had, the zero-size test anchor flipped the placement and the caret moved to the other edge.

**Fix/Lesson:** A test of a measured layout waits for the measure explicitly (an `act` around a resolved timer) and asserts the measured result. An assertion that holds only before an asynchronous callback lands is a race, however often it passes.

### 82. A pseudo-element's line measured at its host's edge, not where it was drawn

**Symptom:** An inset divider measured its line 16 points away from the reference's, although both drew the line at the same place on screen.

**Cause:** The measurement used the pseudo-element's `left` offset inside the host. This is correct only for a positioned pseudo-element. The reference line was an in-flow `::before` inside a host with 16px of inline padding. It started inside the padding, but the harness reported it at the host's edge.

**Fix/Lesson:** A positioned pseudo-element sits at its offset inside the host. An in-flow pseudo-element sits inside the host's border and padding, plus its own margin. If the measurement disagrees with the screenshot, check how the harness locates the part before changing the component.

### 83. A large link icon drew a different glyph than the reference

**Symptom:** The large link's trailing icon measured 14.4 points tall at the top against the reference's 12.5, while the small and medium links matched.

**Cause:** The reference renders its icon component at its default 16px glyph and its stylesheet scales the box to 20px. The icon atom picked the set's own 20px glyph for a 20-point box, which is drawn on a different grid.

**Fix/Lesson:** The glyph a set draws and the box it is drawn in are two sizes. The icon atom takes `glyphSize` apart from `size`, and a component passes the glyph size its reference draws. Compare the painted path, not the box, when an icon disagrees.

### 84. Hover and focus scrolled a tag's content sideways

**Symptom:** A dismissible tag measured its label, close control and glyph 10 points left of the reference, but only while hovered, focused or pressed. At rest it matched.

**Cause:** The tag used `overflow: hidden`, which clips content and makes it a scroll container. The close control's transparent press target extended beyond the tag's end. A pointer move and `focus()` each scroll a target into view. The browser scrolled the tag content by the overhang.

**Fix/Lesson:** A press target larger than its face must not sit inside an ancestor with `overflow: hidden`. Clip the text itself (`numberOfLines` with `flexShrink`), not the box. A shift that appears only in interaction states and equals a target's overhang is a scroll, not a layout bug.

### 85. A size every template shares held a label every template sizes differently

**Symptom:** Under the second template, every small tag drew its label crossing the pill's outline. No gate failed.

**Cause:** The small tag's height summed two scale tokens from the spec to the same 18 points in every template. The label used the template's type set, which had a 20-point line in this case. The text overflowed a box that did not clip it. Structural gates checked only the cell's bounds.

**Fix/Lesson:** A dimension that must hold template-sized content is a template cell, never a sum every template shares. The catch became the structural check that text stays inside the box painted behind it, shown failing on the old templates first.

### 86. The native assert guessed what the web would draw in a narrower room

**Symptom:** Each new family broke the native gate in a new way. An aspect-ratio cell failed on the smaller phone. A toast's height failed. A progress row was wider than the screen.

**Cause:** The web reference used desktop width, and native phones had less space for cells. The assertion guessed the unmeasured web layout at phone width with a width cap and a height floor. Each guess failed for some shape.

**Fix/Lesson:** Compare like with like. Walk the web reference once per native platform at that platform's grid width. Reject reports with different widths. Compare cells directly within the pixel tolerances. Give each cell body's content a definite maximum width. This makes percentage maxima resolve the same way on both platforms.

### 87. A design system's token file and its rendered component disagreed

**Symptom:** With an 11-character label, every interactive tag measured 1.1 points wider than the web-component reference's chip. The upstream container measured as transparent although the chip looked filled.

**Cause:** The chips' token file names a label tracking, but the chips' styles never apply it, so the rendered label computes `letter-spacing: normal`. The chips also paint their container on a `::before` layer, so the element the reference measured was transparent.

**Fix/Lesson:** The rendered component is the reference, not its token file. If a measurement differs from a token-derived value, read the computed style of the element or pseudo-element that paints it. Correct the template to the rendered value and cite the measurement.

### 88. Steps that shrink in CSS held their width natively

**Symptom:** A three-step progress indicator stayed 384 points wide on a phone with 344 points of room, while the reference shrinks its steps.

**Cause:** CSS flex items default to `flex-shrink: 1`, so the reference's 128-point steps shrink toward their 112-point minimum. React Native defaults `flexShrink` to 0, so the same declared width never gives.

**Fix/Lesson:** Porting a flex layout from CSS means stating the shrink the CSS default implied. A row of fixed-width items that the reference lets shrink takes `flexShrink: 1` with the reference's minimum width.

### 89. A state just under the pixel budget hid a real difference

**Symptom:** The button set's three-button state passed the perceptual gate on macOS at 1.91% and failed on Linux CI at 2.04%, after the milestone merge. Every run on each platform gave the same number.

**Cause:** Our wide button centered its label. The reference holds it at the start padding. No measured part covered the label's position inside its seat. Only the pixel budget saw the difference, and its threshold fell between the results from the two platforms' anti-aliasing.

**Fix/Lesson:** Treat a deterministic percentage near the budget as a difference unless the diff image proves otherwise. Read the images before classifying it as raster noise. The fix measured each seat's label as a part. The measurement gate now fails on the same defect on every platform.

---

### 90. Browser cleanup erased the Node evidence from the same run

**Symptom:** A batch finished its Node tests, then its browser tests passed, but the evidence collector could no longer find the Node TAP file.

**Cause:** Playwright's `outputDir` was the common results directory. Starting the browser runner emptied that directory, including the earlier phase's TAP file.

**Fix/Lesson:** Give destructive runner cleanup its own child directory. Keep durable phase reports outside it and test that running the later phase preserves the earlier phase's evidence.

### 91. Capturing a screenshot changed the interaction being compared

**Symptom:** The measured focus outline agreed with the reference, but the screenshot showed a different outline on the last long-list sample.

**Cause:** Capture centered the cell again after opening its menu. The menu had increased the scrollable extent, so the second centering moved the page under a stationary pointer. A row received pointer entry and acquired a highlight after measurement but before capture.

**Fix/Lesson:** Position the cell before entering the requested phase. Preserve that viewport through measurement and capture. Assert that capture leaves both the viewport and the active descendant unchanged.

### 92. An additional action inherited its owner's interaction phases

**Symptom:** A count-chip clear action was clicked as though it opened a menu, while a decorative caret caused an actionability timeout.

**Cause:** The driver reused the main field's phase list for every extra target. It also treated a pointer-transparent painted caret as the element that must receive the event.

**Fix/Lesson:** Carry each target's own phase contract through every collector. A painted target can supply a measured point while its governing control receives the event. The driver must not invent a locator action that cannot work.

### 93. Equal focus colors were mistaken for the same semantic role

**Symptom:** A sparse brand's normal focus color reached the controls, but a probe still reported a leaked template color on an inverse count chip.

**Cause:** The normal and inverse focus roles happened to share an unbranded RGB value. The probe inferred alias dependency from value equality, although the inverse role was independent. A second version incorrectly forced every control on an inverse surface to use inverse focus.

**Fix/Lesson:** Compare against the built role palette in the actual surface context. An inverse surface may carry normal or inverse focus. Calibrate that distinction with a normal-surface leak that still fails, an explicit inverse override, and missing-focus and browser-ring failures that remain failures.

### 94. Fractional line heights accumulated a native-only layout error

**Symptom:** Android groups and notifications were two to four points taller than on web with the same font and theme. The widths agreed.

**Cause:** A source type product was `18.00008`. React Native's Android line-height span applied `ceil` to each line, producing 19 pixels at density one. Integer-valued themes did not expose the difference.

**Fix/Lesson:** Keep source tokens exact. Resolve the final native text values through the injected physical pixel grid. Keep the web's own unit conversion. Test more than one density. Prove that raw theme values do not change. Do not round every token or enlarge a layout tolerance.

### 95. Automatically installed peers drifted outside the host SDK's versions

**Symptom:** Fresh installs succeeded, but the native host resolved animation peers newer than the versions its Expo SDK declared.

**Cause:** The host did not declare those peers, so npm selected newer versions through transitive peer requirements. A successful install did not prove SDK compatibility.

**Fix/Lesson:** Inspect the installed SDK's compatibility manifest. Declare the compatible versions that the host owns. After a clean install, verify the resolved versions. Do not suppress peer warnings or change the SDK to match an accidental resolution.

### 96. Native geometry passed while the scene itself was visually wrong

**Symptom:** Every component measured correctly. But dark native text appeared on a white page, and status text crossed the notch. A later Android route showed an earlier route's tooltips.

**Cause:** Component styles were themed but their host scene was not. Safe-area layout was absent. A global portal outside the navigation stack still displayed layers owned by a retained inactive screen.

**Fix/Lesson:** Review the actual simulator images before closure. A scene owns its page background, foreground, safe area and contained overlay lifetime. Component geometry cannot prove them. Add a paint assertion that rejects the old image. Add a regression test for retained scene ownership. Keep coverage of warm navigation.

### 97. A stopped verifier left its mutation runner alive

**Symptom:** A focused test failed against a source mutation nobody had just made, after the full verifier appeared to have stopped.

**Cause:** Terminating the parent and browser processes had left the separate mutation-runner child alive. It continued planting mutations while another check read the same working tree.

**Fix/Lesson:** Treat the verifier as an owned process tree, not one PID. Stop and verify every mutating child, preserve the incomplete run as incomplete, and check byte restoration before starting another gate.

### 98. A roster-sized screenshot proof shared one fixed test deadline

**Symptom:** The full browser suite passed locally, but CI timed out inside the pixel-pipeline proof after 30 seconds. The remaining comparisons passed.

**Cause:** One test captured every visible sample sequentially under one deadline. Roster growth increased its work without increasing test isolation. The reported screenshot stability wait was the active operation when the whole test expired, not proof of a permanently unstable component.

**Fix/Lesson:** Parameterize the proof by component and keep every visible sample, self-comparison, blank comparison and stale-gap assertion. Assert exact sample coverage per component. Keep the existing timeout and pixel thresholds. Narrow the invisible-icon mutation to the proof for its named component.

### 99. A failing assertion over two DOM nodes killed the CI runner, not the test

**Symptom:** A mutation-check CI job died at the same row on three consecutive runs, with exit 143 ("the runner has received a shutdown signal"). The row plants an edit that makes a focus assertion fail. The full suite passed on a local 32 GB machine, and the row fired locally. Logs were sometimes unavailable while the run continued or the Actions service was degraded. The first two occurrences were mistaken for infrastructure failures.

**Cause:** The assertion was `assert.equal(document.activeElement, rows[2])`. When it fails, `node:assert` formats a diff of both operands, and a DOM element in a Node DOM implementation is a very large circular graph. Formatting it exhausts the 7 GB GitHub runner, the kernel kills the runner process, and the job ends with 143 instead of a failing test. Locally the same formatting fits in memory, so the test fails normally and the mutation row "fires".

**Fix/Lesson:** Pass primitive operands when an assertion compares DOM nodes: `assert.equal(document.activeElement === rows[2], true, 'ArrowDown focuses gamma')`. Strict identity stays the same. Only the operand type changes. If a child dies by signal, exits with a status other than 1, or has no failing-test marker, refuse the proof. Name the row. Set a `--max-old-space-size` ceiling on CI children and mirror it locally. A memory surge then gives the child a heap error instead of stopping the runner. If CI cannot name the failing row three times in a row, the harness's failure path has a defect.

### 100. A mutation runner reported correct tests as "matched no test" and "not a mutation proof"

**Symptom:** A fire-style runner failed on rows whose tests were correct. It plants a mutation, checks that the named test fails, restores the source, and checks that the test passes. The restore run said the pattern "matched no test". Two planted runs said "child termination is not a mutation proof" even though the planted test failed.

**Cause:** The runner proves a result only from an indented result line in the last lines of output it keeps. `node --test` prints a top-level `test()` result unindented, so files without a `describe` never produce a qualifying line. Two set assertions failed with a `deepEqual` diff of about a thousand lines, which pushed the failure marker out of the kept tail. The batch speed never ran the runner, so both traps surfaced only at the milestone verify.

**Fix/Lesson:** Wrap every node test file's tests in one `describe`. Limit a failed set assertion to the first few missing and extra members and both counts. Assert those fields against `{ missing: [], extra: [], counts: [0, 0] }`. Run the mutation runner at least once per batch, not only at the milestone.

### 101. A structural bounds gate failed on a part its scroller had clipped to nothing

**Symptom:** The bounds gate reported a tab painting past its cell's right edge, although the tab sat inside a horizontal scroller that ended inside the cell.

**Cause:** The gate intersects each part's box with every clipping ancestor. It skipped a part only if both painted dimensions were zero. A horizontally clipped part can keep its full height and an `x` at its left edge past the cell. The empty remainder failed the right bound.

**Fix/Lesson:** A painted rectangle with zero width or zero height paints nothing: skip it when either is zero.

### 102. Cross-test accumulators and serial suites hid or invented end-to-end failures

**Symptom:** In serial mode, a per-family brand-reach suite reported one family and skipped every later family. In parallel mode its final "every reach was exercised" test failed with zero counts. Each family test had counted.

**Cause:** A serial describe skips the rest after the first failure. In default mode the runner restarts the worker after a failed test. This resets module-level state. The aggregate test can read only counters from tests after the last restart.

**Fix/Lesson:** Parameterize by family. Assert each family's coverage inside its own test. If the family draws text, the brand must reach some of it. If it has focusable parts, the brand must reach some of them. Never aggregate across tests through module state.

### 103. Android text and fields measured taller and wider than the web from the same tokens

**Symptom:** On Android only, a 16-point line laid out 19 points high. A notification body wrapped one line earlier. Every small field stood 8 to 12 points above its frame. A row of four text items was up to four points wider than on web.

**Cause:** Three React Native Android defaults have no CSS counterpart. They are font padding around explicit line height, a quality line-break strategy instead of greedy breaking, and text input vertical padding. Android also rounds each text run's width up to a whole point. One allowance per cell is too small for a row of runs.

**Fix/Lesson:** Neutralize the defaults in the shared wrapper, not per component. Use `includeFontPadding: false` and `textBreakStrategy: 'simple'`. Set single-line `textAlignVertical: 'center'` and zero vertical input padding. Size the width allowance for each platform from its rounding rule. Never pad a token or widen the height allowance to absorb a default.

### 104. A whole-roster native walk reported each cell's first layout

**Symptom:** On iOS, a fluid button set measured as one row instead of stacked. A multiline tag set measured at the wrong height. The same family measured correctly when walked alone.

**Cause:** The walker reported after a short period without layout events. A corrective render commits in JavaScript at once. Its mount waits on the UI thread behind a whole-roster transaction of about two thousand cells. The timer expired before the correction's layout arrived, so the report held the first layout.

**Fix/Lesson:** Render a marker in a final confirming commit. Start the quiet period only after the marker's layout arrives. Every mount queued before the marker lands first. A fixed timer after the last layout event does not prove that a native host has settled.

### 105. An operating-system control was exempted from the comparison when it could be seated

**Symptom:** A native switch cell differed from its drawn twin by the size of the operating system's switch. The first fix marked the cell in data and skipped it in the cross-platform assertion.

**Cause:** The operating system control was laid out as the cell's content, so its fixed size replaced the drawn component's geometry.

**Fix/Lesson:** Keep the drawn label, strut, row and state text. Center the operating system control in the drawn track's box. Keep overflow visible. The cell then matches its drawn twin and compares like every other cell. Prefer a layout that passes the comparison to an exemption. Fail if a host lacks the adapter that the template asks for.

### 106. A memory guard that read resident size missed a 367 GB runaway

**Symptom:** The machine ran out of application memory during a full mutation run. The operating system's memory report named one test process at 367 GB, 103 seconds old, with only 2.1 GB resident and the rest compressed. The process guard wrapped that run with a 3 GB per-process ceiling and sampled it four times a second, and it never fired. A background watchdog with a 16 GB ceiling did not fire either. In every earlier run the same guard had killed the same test within two seconds.

**Cause:** Both the guard and the watchdog read resident size (`ps` `rss`). Resident size counts only the pages currently in physical memory. Under pressure, macOS compresses and swaps a process's pages as fast as the process allocates them. Resident size stays low while the process's footprint grows without bound. The guard worked earlier only because free memory let pages stay resident. A wall-clock limit would not have helped. At the measured rate, 60 seconds is about 200 GB.

**Fix/Lesson:** Measure footprint, not resident size. Footprint includes resident, compressed and swapped memory (`footprint` on macOS, `VmRSS` plus `VmSwap` on Linux). Take the larger of the two readings so a failed reading cannot lower the number. If the operating system reports critical memory pressure, stop regardless of process readings. Use the same measure for the background watchdog. The incident cannot be staged on demand. In a unit test, prove that 2.1 GB resident and 367 GB footprint count as 367 GB. Containment seen working only on an idle machine is untested for the case it must handle.

### 107. A written lesson stood in for a mechanism, and a killed test counted as a failing test

**Symptom:** The runaway in entry 106 was a known failure. Entry 99 and two later project lessons already described how a failed DOM node assertion makes the library format the whole node graph. The rule was "write the operand as a primitive", applied by hand. More than a hundred assertions still took live nodes. Each was harmless until it failed.

Four mutation rows had failed this way on every run for weeks. The guard killed each at its ceiling. The runner counted each kill as proof of a caught mutation, so the run stayed green. On the day of entry 106 the guard did not kill the fourth row. Its test process died by itself after 104 seconds. The runner saw exit status 1 and a file failure marker, and recorded a normal failing test.

**Cause:** Three gaps. A lesson that depends on every author remembering it is not enforced. A kill was accepted as evidence about the code under test, although a kill only says that the harness lost control. And the runner's proof check accepted a file-level failure line, which a dead test process also prints, as if a named test had failed.

**Fix/Lesson:** Enforce the rule in the test host. Wrap the assertion functions once before loading any test file. Compare live operands (DOM nodes, rendered instances, events, style objects) by identity. Report a short label so the assertion library never formats the object. Record every such call in a census mode. Rewrite each call by hand to use primitive operands. Then make the wrapper reject live operands outright.

In a mutation runner, a kill by the guard or system always breaks the row. Count a failure only when a named test fails, not when the test file's process ends. If the same lesson needs a second entry, make that entry a mechanism.

### 108. Upstream ranges resolved again on every clean install

**Symptom:** Reference numbers that the suite measures against moved between two runs with no change to the code under test.

**Cause:** The test install deletes its lockfile before every install so that it never runs against a stale tree. With the lockfile gone, every version range of the upstream reference packages resolved again, and the foundation packages followed each new upstream release.

**Fix/Lesson:** Pin every package of a reference scope to an exact version: the named packages in `devDependencies`, every transitive copy in `overrides`. Check after a clean install that every installed copy of the scope matches its pin. An update to the reference is then a deliberate unit of work with its own baseline run, not a side effect of an install. See [Dependency Strategy](../languages/js/dependencies.md#injected-dependencies-are-peer-dependencies).

### 109. A script lost its last lines on macOS when it exited after blocking calls

**Symptom:** A mutation runner failed twice locally with no summary. Its log stopped while its child processes went on running for another twelve minutes. No guard or system kill was recorded. On Linux CI the same script printed its summary.

**Cause:** On macOS, Node writes standard output to a pipe asynchronously. The script ran each child with a blocking call and never returned to the event loop. Once one large write (about 64 KB) filled the pipe, every later line queued in memory. `process.exit(1)` then discarded the queue together with the summary. Linux writes pipes synchronously, which hid the problem in CI.

**Fix/Lesson:** A script that blocks between writes writes its progress and summary synchronously, with `fs.writeSync` to the descriptor or to its log file. Otherwise it sets the exit code and lets the process end on its own, without `process.exit`. A run that ends without its summary is treated as broken, never as a result.

### 110. Nested guards truncated one shared log

**Symptom:** A long local mutation run ended early and left only a 60-line tail. The failing rows were not in it.

**Cause:** Each row of the run started its child under its own guard, and every guard truncated the same default log file at start. Each row overwrote the evidence of the rows before it.

**Fix/Lesson:** A run that starts other guarded runs uses its own log file. The local runner writes that log where the CI step writes its output. Read the summary from the outer log, never from the shared default log of the last child.

### 111. Mutation rows that could not fail

**Symptom:** A full mutation run reported two rows that never fired: the planted change was in place and the named test still passed.

**Cause:** The planted code had no effect on the output. One component duplicated the shared behavior's disabled flag on its root. Removing the behavior's flag changed nothing. Another component read a size token without drawing it. The size came from a child component.

**Fix/Lesson:** A mutation row that has not failed in a full run is unproven and can be dead. Make the planted value the only source of the output, with one owner per property. Then prove the row fires. A token the component reads must reach a drawn part. Assert the part that draws it.

### 112. A planted mutation that did not parse counted as a caught mutation

**Symptom:** Four mutation rows had always reported their mutation caught. When the runner began to refuse test files that fail to load, all four were broken.

**Cause:** Each planted edit left the source unparseable: half a statement, a cut conditional expression, an extra parenthesis. The test file failed to load with a `SyntaxError`, and the runner had counted that load failure as the named test failing.

**Fix/Lesson:** A plant must leave valid source that changes one behavior. The runner counts only a named test's failing assertion as proof and reports a file that fails to load as a broken row. When a plant is rewritten, run its row alone and read the failing assertion.

### 113. A locator resolved again for each index walked into content that an earlier step had opened

**Symptom:** A brand-reach end-to-end check reported failures on a date picker's calendar day buttons, which it had not meant to visit. It compared their paint with the wrong reference elements.

**Cause:** The check resolved its list of focusable parts again for every index. Focusing the date field opened the calendar, so the next resolution included the calendar's buttons and every later index pointed at a different element. Paint was also matched by element position, which the opened calendar shifted.

**Fix/Lesson:** Resolve the list of parts once when the page opens. Keep those handles for the whole loop. Compare paint by part identity, using an id on the part. Never use its position in a list that the test can change.

### 114. A role brand that recolored a shared neutral value invented a leak

**Symptom:** A second test brand distinguishes focus roles (entry 93). In a light scheme it reported a focus leak on a secondary button's inset ring.

**Cause:** The brand had also recolored the inverse focus color. In that scheme its value was white, the same value as the page background and the button's inner ring. Parts that drew the background then looked like parts that still drew the template's focus color.

**Fix/Lesson:** A role brand can isolate only a value that it makes unique. Report a leak only if a unit test proves the value unique under that brand. Examples are focus and interactive values. The test names each token that shares such a value in the unbranded build. It fails when the layer is incomplete. Never recolor a value that also stands for a neutral surface.

### 115. A native walk that never went quiet never reported

**Symptom:** On iOS the second full walk of each dark theme timed out with no report. Every cell had been measured (662 of 662), and the timeout named nothing.

**Cause:** The walker reported only after the layout had been quiet for a set time (entry 104). One cell kept changing its height by one point, so the quiet period never began and the walk ended on the outer timeout without evidence.

**Fix/Lesson:** A wait for a quiet layout has its own limit. When the limit passes after every cell has been measured, post the report anyway with an `unsettled` list. The list names each moving cell, its number of changes and the sizes it moves between. The assertion step fails a report whose list is not empty. A timeout that names nothing is a defect in the harness.

### 116. A member that requires its parent grew without bound when sampled alone on native

**Symptom:** On iOS, one layout cell sampled a grid column on its own. It measured about 190 000 points tall. It moved by one point on each layout pass. The web drew it at its normal height.

**Cause:** The column's automatic track uses `flexGrow: 1` and `flexBasis: '0%'` to grow along its grid row. Without a grid it grew along the height of the cell body. On native the body sits in a scroll view with no definite height. The native layout feedback loop was not traced. Mounting the column in its grid ended the loop.

**Fix/Lesson:** A component flagged as requiring its parent is sampled inside that parent everywhere: showcase, walker and reference. A unit test pins the wrapper and the direction in which the track grows, and a mutation row proves the test fails without the wrapper. Changing the walker's cell alignment did not change the result, because the column was outside any grid.

### 117. A local native build failed on a stale generated project folder

**Symptom:** A local iOS walk failed in `pod install` before the build started. The same commit built on the CI runner.

**Cause:** The generated native folder (`ios/`, ignored by git) was twelve days old. It no longer matched the freshly installed JavaScript packages, and the build reused it.

**Fix/Lesson:** A local native build starts the way CI starts: regenerate the native folder from the app configuration (`expo prebuild --clean`), run the native package install, then build. See [React Native environment setup](../languages/js/client/rn-environment-setup.md).

### 118. Memory pressure stayed at warning while half of memory was free

**Symptom:** The system's memory pressure level stayed at warning for more than 25 minutes after a long run had ended. Half of the memory was free and swap use was small. The largest processes by resident size were editor windows.

**Cause:** Another application's virtual machine held about 3 GB resident and about 5 GB more in the memory compressor. Resident size, the default column of most process lists, does not show compressed memory, so the process list did not explain the pressure.

**Fix/Lesson:** Read the system's own pressure level before a long run, not the free memory figure. When the level is not normal, find the holder by footprint including compressed memory (on macOS `top -o cmprs`), and name it. A process that belongs to other work is reported to its owner, never stopped by the run's agent.

### 119. A local native walk passed while the CI native gate failed

**Symptom:** A local iOS walk measured every cell and reported no failure. The CI native gate failed the same commit on cell sizes.

**Cause:** The local walk checked only its own report for render errors and unmeasured cells. The CI gate also compares each native cell with a web walk at the CI window width. Only that comparison detects a native layout that differs from the web.

**Fix/Lesson:** Use the same assertion for a local native walk as for CI. Run the web reference walk at the CI width first. Then run the native walk and compare each cell with the web reference. A walk that checks only itself proves that the app renders, not that it lays out correctly.

### 120. Reference cells far down a page drew the scrolled state

**Symptom:** In a fidelity reference page, the cells near the top drew an upstream page header at rest, and the cells further down drew it collapsed.

**Cause:** The upstream component reads its nearest scrolling ancestor and changes with that ancestor's scroll offset. Every cell shared the page's scroller, so a cell far down the page read a scrolled offset.

**Fix/Lesson:** Give each reference cell its own clipping box at scroll offset zero. A component that reads its scrolling ancestor then reads one that the cell controls.

### 121. A comparison with the adaptive layer switched on reported the library's own rule as an upstream difference

**Symptom:** The narrow fidelity set reported 48-point targets and 48-point menu rows as differences from the upstream drawing. It looked like a conflict between the upstream design and the touch-target standard, and it was escalated as one.

**Cause:** The narrow window also switched on the library's compact form class: an adaptive layer whose variants raise targets to a touch floor on small screens. The comparison changed two inputs at once, and the reference had only one of them.

**Fix/Lesson:** A comparison holds every input the reference does not have at its base value. Prove a window rule with the form variants off, and prove the adaptive layer by its own gate. Where the two meet, the denser upstream pitch becomes a variant value queued for the next theme contract change, not a deviation.

### 122. A same-version package replacement failed every CI install in seconds

**Symptom:** A native gate run failed after 17 seconds: `npm ci` stopped with `E409 ... checksum mismatch`, and no walk ran.

**Cause:** Three theme packages had been replaced at the same version. The consumers' committed lockfiles still held the integrity of the old tarballs.

**Fix/Lesson:** After a same-version replacement, refresh every consumer lockfile that names a replaced package before any CI dispatch. When the run is meant to change one thing, limit the refresh to the replaced packages. A run that fails before its first test is a setup failure: read its first error line, fix the setup and dispatch again. It proves nothing about the code under test. See [Same-Version Republish](../languages/js/publishing.md#same-version-republish-for-generated-packages).

### 123. A geometry gate skipped every file of one naming form

**Symptom:** A gate that requires each compared box part to name its x, y, width and height passed while 19 parts broke the rule.

**Cause:** The gate's census matched `reference.<name>.js` files only. Each family's own `reference.js` never entered the census, so the gate checked a subset and reported it as the whole.

**Fix/Lesson:** Prove a gate's census on a known file of each naming form it governs before trusting its count.

### 124. A transparent border became a text box and hid a planted overflow

**Symptom:** A mutation row that plants a text overflow stopped failing.

**Cause:** The test found the box a text paints in by the nearest element with a border. A 2-pixel transparent scroll edge counted as that box, and the planted overflow fit inside it.

**Fix/Lesson:** A paint heuristic ignores a transparent border or background, because it paints nothing. A mutation row proves the heuristic still finds the planted overflow.

### 125. A layout event on the web rounded a width that fed layout

**Symptom:** A structured list row measured 136.39 pixels against the upstream 137.03 after its cells shared the row by content width. Select and Button had shown the same kind of difference earlier.

**Cause:** React Native Web's layout event reports the element's `offsetWidth` and `offsetHeight`, which are whole pixels. A content width read from it lost its fraction, and the shares computed from the rounded widths moved the layout.

**Fix/Lesson:** On web, read a measured size for layout from the element's fractional box (`getBoundingClientRect`). The layout event only signals that a measure is due. A unit test and a mutation row pin the fractional read.

### 126. Debug dumps keyed by state overwrote each other across sets

**Symptom:** The dumps of the primary fidelity set showed the numbers of the narrow window.

**Cause:** The dump files were named by state. The narrow set repeats the primary set's state names, so it wrote over the primary dumps.

**Fix/Lesson:** Key a dump by every dimension that repeats state names: the set, the window and the template as well as the state.

### 127. A text model for device rooms read one template's type

**Symptom:** On iOS a wrapping list cell measured 385 points against 365 on the web: one extra line. The text model had reported every line of the sample clear of its room.

**Cause:** The model read the default template only, with a letter spacing of 0. The second template uses 0.16. The model also left out the font's pair kerning and did not measure the last line on its own.

**Fix/Lesson:** A text model reads the type of every template a cell renders in: size, weight and letter spacing. It applies the font's pair kerning and measures every line, the last one included. Check it against the web walk's height of every state before you trust it for a device. Then choose each sample text so that every line is more than 4 points clear of its room.

### 128. A host test read the first layout pass of a component that fits by measuring

**Symptom:** The demo's accessibility identity and brand reach tests failed on a page header trail and on dialog states. A probe showed that the settled trees were equal.

**Cause:** The tests read the page right after mount. A component that measures its content and then fits it renders twice, and the tests read the first pass.

**Fix/Lesson:** A host test waits until the cells' text and control boxes hold still for a set time (600 ms) before it reads them. The native counterpart is [entry 104](#_104-a-whole-roster-native-walk-reported-each-cell-s-first-layout).

### 129. A focus ring mounted on focus read as content to a host's focus check

**Symptom:** A host's brand reach test reported "focus draws nothing" or "focus draws the browser ring" for every table sort button and batch action. It also reported those errors for every collapsed search and expand button in the family. The library's own fidelity gates passed, and their focused states matched the reference pixels.

**Cause:** Each part mounted its ring element only while focused. The host check compares the same cell elements before and after focus. It treats a newly mounted element as content that focus opened, such as a calendar or menu. The check did not see the ring. Three pressables kept the browser's own outline ([entry 57](#_57-a-focus-ring-drawn-on-one-part-left-the-browser-s-own-ring-on-the-focused-element)). The library's gates compared pixels and named parts. Neither comparison reads which element changed.

**Fix/Lesson:** A focus indicator drawn as a separate element is mounted at rest with a clear border, and focus paints it. The pressable sets `outlineStyle: 'none'`. A unit test records the border color of every element before focus and asserts that focus changes exactly one of them, to the ring color. Detection question: does any element exist after focus that did not exist before it?

### 130. A window rule with three bands was proven in two of them

**Symptom:** A table description's cap of 50 characters, which applies from the medium breakpoint to below the large one, was built and gated as green. No test had drawn it.

**Cause:** The fidelity gate opened two windows: the primary window (1280, above the large breakpoint) and the narrow window (375, below the medium one). A rule with three outcomes across two breakpoints has a middle band that neither window reaches.

**Fix/Lesson:** If a rule reads the window, compare one window per band. Include the band below the first breakpoint, every band between breakpoints, and the band past the last one. The reference names each extra window (`{ window, width }`). Plant a defect in the middle band to prove that the test draws its window.

### 131. A closing layer's pressables kept the browser's focus ring

**Symptom:** A host's brand reach test reported "focus draws the browser ring" on both closing areas of a side panel. These were the band above the panel and the scrim beside it. Every row of the panel drew the family's ring, and the library's own gates passed.

**Cause:** The two areas were plain pressables with a button role and a label, written directly and not through the button behavior. A button role makes an element a keyboard stop, so the browser drew its own outline on it. The family's ring came from the button behavior's keyboard-focus state, which these two areas never used. The library's gates read the rows that the reference draws focused, and the reference draws no focus on a closing area. This is the third time that only a host's focus check found a browser ring ([entry 57](#_57-a-focus-ring-drawn-on-one-part-left-the-browser-s-own-ring-on-the-focused-element), [entry 129](#_129-a-focus-ring-mounted-on-focus-read-as-content-to-a-host-s-focus-check)).

**Fix/Lesson:** Every element with a button role is a control, including a full-area closer such as a scrim or band. Build it through the button behavior. Draw the family's keyboard focus ring on it. Set `outlineStyle: 'none'` when it is not focused. A unit test focuses each element and asserts the ring. It then asserts that focus from a pointer press draws no ring. Which elements have a button role? Does a test focus each of them?

## Adding a New Entry

Whenever a new failure mode is discovered:

1. **Reproduce it once.** Confirm the root cause is what you think it is.
2. **Add an entry to the right section above** with `Symptom`, `Cause`, `Fix/Lesson`. Keep the numbering continuous within a section.
3. **If the rule is brief enough** to live in the `AGENTS.md` compact summaries (Safe Terminal Patterns, healthcheck rules, etc.), recompile the compact mirror (`AGENTS.md` is a derived artifact, never edited directly).
4. **Commit the journal entry and the summary together** so they never drift.

Doc drift is the slowest bug to find. **No exceptions.** Every new lesson goes here first, then propagates.

Cross-reference rules:

- Pitfalls that belong to the architecture domain (`docs/foundations/`, `docs/modules/`, `docs/server/`, `docs/testing/` - module migration, refactors) go in [`../languages/js/pitfalls-migration.md`](../languages/js/pitfalls-migration.md), not here.
- The philosophy docs [`cicd-publishing.md`](cicd-publishing.md) and [`testing-local-modules.md`](testing-local-modules.md) keep only the **positive** rules (what to do). Symptoms and root causes always live here.
- Anchors in this file are stable. `AGENTS.md` and other cross-references rely on them. Never rename an H2 or H3 after it is published.
