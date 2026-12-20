# Checks on generated fixtures, no AI in CI

Status: accepted (2026-12-20)

## Decision
Tests generate tiny media with FFmpeg (testsrc, sine) with known flaws and assert the checks catch them.

## Rejected
Agent evals in CI: costs money per run (budget rule: we never pay for AI).

## Consequences
Agent-run evals are done locally by the owner and logged, not in CI.
