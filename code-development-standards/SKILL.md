---
name: code-development-standards
description: Use for code development, feature implementation, defect fixes, refactoring, or standalone code review. Applies development quality standards and mandatory pre-delivery review, with findings, verification results, logic and performance impact, remaining risks, and a 0-100 quality score.
---

# 代码开发与审查

## Overview

Use this skill to keep development work modular, reviewable, maintainable, and verifiable. Apply it during design and implementation, then again before declaring code complete.

## Development Guidelines

- Design for high cohesion: keep each module, class, function, and component focused on one clear responsibility.
- Design for low coupling: depend on stable interfaces, pass dependencies explicitly when practical, and avoid hidden cross-module knowledge.
- Develop modularly: split behavior by domain responsibility, reuse existing local abstractions, and avoid large mixed-purpose files or functions.
- Keep public interfaces narrow: expose only the behavior other modules need, and keep implementation details private.
- Keep configuration, rules, state, copy, schemas, constants, and business decisions in one authoritative source; reference that source instead of duplicating it.
- Prefer small, named units of behavior over broad conditional blocks when extraction improves clarity.
- Preserve existing project conventions unless there is a concrete maintainability or correctness reason to change them.

## Reuse Before Building

- Before implementing a substantial feature or module, research whether mature external components, libraries, or services already provide the capability.
- Evaluate candidates for maturity, maintenance activity, license, security posture, dependency and bundle cost, and integration effort.
- Prefer adopting a suitable solution over building the same capability from scratch; do not start a new implementation without research.
- When no suitable solution exists or self-development is clearly justified, state the research conclusion and the tradeoff rationale in the change or review summary.

## Comments and Logging

- Add detailed comments where intent, constraints, edge cases, or non-obvious tradeoffs are not clear from the code.
- Do not comment obvious assignments or syntax; comment the reason behind important choices.
- Add logs at key runtime points: important state transitions, external calls, retries, fallbacks, validation failures, and caught exceptions.
- Keep logs actionable: include useful context without leaking secrets, credentials, personal data, or excessive payloads.
- Use the project's existing logging framework, severity levels, and structured logging style.

## Cleanup and Documentation

- Remove code that is confirmed unused, unreachable, duplicated, or replaced, together with obsolete imports, configuration, comments, and tests.
- Before removing code, verify references, compatibility obligations, and runtime impact; do not keep old implementations commented out as a fallback.
- When code, APIs, configuration, architecture, or workflows change, update the authoritative documentation and indexes in the same change.
- Persist stable, reusable decisions, constraints, and troubleshooting knowledge in the appropriate principle or topic document instead of leaving them only in chats, verbal explanations, or temporary notes.

## Git File Management

- By default, do not add or update any binary files in Git, including images, fonts, audio, video, archives, compiled artifacts, and binary documents.
- Allow exceptions only for specific files explicitly authorized by the user. General instructions such as "add to Git" or "commit all changes" do not authorize binary-file exceptions.
- Before committing, inspect the staging area and unstage any unauthorized binary changes while preserving the local files.
- Do not retroactively delete already tracked binary files; subsequent updates to them still require explicit authorization.

## Performance and Required Verification

- During design, implementation, and review, assess algorithmic complexity, repeated work, unnecessary I/O, blocking calls, memory use, and scalability.
- Define measurable performance targets for critical paths and validate them with benchmarks or load tests. Base optimizations on evidence, prevent regressions, and avoid unsupported premature optimization.
- After changing code, run the applicable compilation, type check, or build and the relevant unit tests.
- If required verification cannot run, report the reason, affected scope, and remaining risk explicitly.

## Completion Review

After feature development, defect fixes, or refactoring, perform a complete review before delivery. Do not declare a code task complete until the review has been performed and a review summary produced. For standalone code review requests, apply the same review coverage and summary requirements to the requested scope.

- When a review finds issues that affect delivery, fix them within the authorized task scope and run the necessary verification first, then re-review the affected parts. For review-only requests, report required fixes without modifying code unless authorized.
- When a review or verification step cannot be completed, explain the reason, affected scope, and remaining risk in the summary.

Review at least:

- Performance: target compliance, regressions, repeated work, avoidable I/O, inefficient data structures, blocking calls, excessive memory use, and scalability limits.
- Logic: incorrect branches, edge cases, null or empty values, concurrency hazards, error handling, and contract mismatches.
- Impact: compatibility risks, data migration effects, API or schema changes, user-visible behavior changes, documentation updates, and operational risks.
- Reuse: for substantial features, whether external components were researched and evaluated before custom implementation, and whether the adopted dependency was justified.
- Verification: applicable compilation, type checks, builds, unit tests, and critical-path performance checks.
- Git staging: no unauthorized binary additions or updates; unstage unauthorized binary changes while preserving local files before committing.
- Maintainability: cohesion, coupling, modularity, naming, authoritative sources, dead code, duplication, comments, logs, documentation, and fit with existing project patterns.

## Review Summary

Every review must end with a summary that includes at least:

- **Key findings**: issues, conclusions, and required fixes in order of importance.
- **Verification results**: compilation, type checks, builds, unit tests, or performance verification performed and their outcomes.
- **Logic impact**: effects on business behavior, branch conditions, edge cases, error handling, concurrency, or contract changes.
- **Performance impact**: changes or risks in algorithmic complexity, computation and I/O, blocking calls, memory usage, and scalability.
- **Remaining risks**: unresolved issues, uncovered scenarios, and verification that could not be run.
- **Quality score**: an overall 0-100 score using the scale below, with the main reasons for deductions.

## Quality Score

End the review with a code quality score from 0 to 100.

Use this scale:

| Score | Meaning |
| --- | --- |
| 90-100 | Production-ready with only minor or no issues. |
| 75-89 | Solid, with limited issues that should be addressed soon. |
| 60-74 | Usable but has meaningful maintainability, logic, or risk concerns. |
| 0-59 | Not ready; significant correctness, quality, or operational risks remain. |

Base the score on the actual review and state the main reasons for deductions. Do not invent a score when code was not reviewed.

## Common Mistakes

- Treating modularity as creating many tiny files without clear ownership.
- Adding comments that repeat the code instead of explaining intent.
- Logging only success paths while missing failures and fallbacks.
- Duplicating configuration or business rules instead of maintaining one authoritative source.
- Building a substantial feature from scratch without researching existing external components.
- Keeping dead or commented-out code just in case.
- Changing behavior without updating its authoritative documentation or preserving reusable knowledge.
- Optimizing without measurements, or allowing critical-path performance to regress without detection.
- Claiming completion without running required build and unit-test verification or reporting why it could not run.
- Reporting a quality score without explaining the concrete risks behind it.
- Reviewing style while skipping performance, logic, and impact analysis.
