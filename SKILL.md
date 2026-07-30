---
name: manage-research
description: Organize and evolve computational research projects with Git history, worktrees, reproducible environments, experiment records, and searchable naming. Use when Codex needs to register or audit research code, preserve an original implementation, reproduce a paper, start/compare/find/archive an experiment, isolate or snapshot Conda/pip dependencies, untangle copied project folders, track datasets or checkpoints, or improve this research-management workflow after real use.
---

# Manage Research

Keep research code explainable, reproducible, and easy to resume. Treat Git commits,
configuration, environment records, and data identities as the durable memory; use this
skill to apply them consistently.

## Choose the operation

Classify the request before changing anything:

- **Audit**: identify repositories, copies, environments, provenance, and risks.
- **Register**: turn downloaded or existing code into a traceable research project.
- **Reproduce**: preserve the source state, fixes, environment, command, and result.
- **Start experiment**: create an isolated branch, worktree, environment, and record.
- **Record run**: capture the exact code/config/data/environment identity and outcome.
- **Search or compare**: recover prior work by metadata and Git history.
- **Archive**: retain reconstruction information before removing disposable state.
- **Improve workflow**: incorporate a durable lesson into this skill.

For ambiguous or messy projects, audit first. Use `scripts/audit_project.py` for a
read-only local inspection.

## Preserve these invariants

1. Preserve user work. Inspect `git status`, repository boundaries, remotes, and existing
   conventions before editing. Never overwrite, delete, move, reset, clean, or retag
   ambiguous state.
2. Preserve provenance. Record paper/project title, source URL, upstream commit or archive
   identity, acquisition date, license when known, datasets, checkpoints, and local fixes.
3. Separate reference and experimental state. Do not install experimental dependencies
   into a frozen reference environment or modify the preserved source worktree.
4. Prefer configuration over copied source files. Prefer a new config and small commit over
   `model_new.py`, `model_final.py`, or another copied repository.
5. Keep large mutable artifacts outside ordinary Git. Track manifests, source URLs,
   checksums, schemas, and relative locations instead.
6. Never claim reproducibility from code alone. Require the code commit, config, command,
   environment/toolchain, dataset/checkpoint identity, seed, and result.
7. Use safe names that describe intent. Avoid generic names such as `motion`, `new`,
   `fusion`, `final`, or numbered copies without context.

## Audit a project

Resolve the candidate path and run:

```bash
python <skill-dir>/scripts/audit_project.py <project-path>
```

Then inspect relevant files rather than trusting directory names:

```bash
git -C <project-path> status --short --branch
git -C <project-path> remote -v
git -C <project-path> log --oneline --decorate -n 15
```

Before reorganizing copied directories, compare remotes, commits, tracked-file hashes,
environment files, and meaningful diffs. Produce an inventory and proposed mapping first.
Do not consolidate or delete copies without explicit user approval.

Read [references/git-workflow.md](references/git-workflow.md) when registering source,
creating worktrees, comparing histories, or archiving branches.

## Register and reproduce a project

1. Reuse upstream Git history when available. Do not initialize a nested repository inside
   an existing repository accidentally.
2. Add a project record based on `assets/PROJECT.md.template`; adapt it to existing project
   conventions instead of creating duplicate documentation.
3. Preserve the acquired state with an annotated tag such as `source/original-YYYYMMDD`.
   If the source is already tagged upstream, record that tag and commit instead of creating
   a misleading replacement.
4. Make reproduction-only fixes on a named branch with small commits. Distinguish code fixes,
   local paths, dependency changes, and evaluation changes.
5. After successful reproduction, save the command, config, environment, data/checkpoint
   identities, seed, metrics, and deviations from the paper. Create an annotated tag such as
   `reproduced/YYYYMMDD` only after the evidence exists.
6. Keep tags immutable. Create a new tag for later reproductions rather than moving an old one.

## Start an experiment

Derive a short semantic slug from the research question, for example:

```text
exp/t5-text-encoder
exp/cross-attention-fusion
exp/loss-weight-ablation
study/cfg-scale
fix/humanml3d-preprocess
```

Create the branch from an explicitly recorded commit or reproduction tag. When the reference
implementation must remain runnable at the same time, create a Git worktree:

```bash
git -C <repo> worktree add -b exp/<slug> <worktree-path> <start-point>
```

Use `<project>-<slug>` for the directory and environment name unless the repository defines
a stronger convention. Create an experiment record from
`assets/EXPERIMENT.md.template`, state the hypothesis and success criterion before changing
code, and commit in reviewable units.

Read [references/environment-reproducibility.md](references/environment-reproducibility.md)
before changing dependencies or choosing a new environment strategy.

## Capture environments

Freeze a known-working reference environment before adding experimental packages. Use:

```bash
python <skill-dir>/scripts/capture_environment.py --output <project>/environments/<name>
```

Inspect generated files before committing because dependency tools can reveal local editable
paths or private package indexes. Keep one human-maintained direct-dependency specification
and one platform-specific exact snapshot when practical. Record Python, framework, CUDA,
driver, compiler, and critical system-library versions.

Prefer a separate environment per incompatible experiment family. Conda package caches reuse
downloaded packages, so isolation does not necessarily duplicate every package. Archive the
environment records before deleting a disposable environment.

## Record runs

Use config files as the primary parameter record. Generate a run record with:

```bash
python <skill-dir>/scripts/record_run.py \
  --project-root <repo> \
  --name <semantic-name> \
  --config <config-path> \
  --command "<exact command>" \
  --seed <seed>
```

Complete the generated notes and metrics after the run. A useful run identity includes:

- timestamp and semantic name;
- Git commit, branch, and dirty status;
- exact command and config snapshot/hash;
- environment snapshot name;
- dataset split/version and checkpoint checksum;
- seeds, metrics, artifact locations, status, and conclusion.

Use `assets/EXPERIMENT_INDEX.csv.template` when the project has no tracker. Do not add a
second index if MLflow, Weights & Biases, or another established tracker already provides
the necessary search fields. Read [references/experiment-records.md](references/experiment-records.md)
when designing or repairing records.

## Search, compare, and resume

Search structured records before guessing from folder names:

```bash
git -C <repo> log --all --oneline --decorate --grep='<term>'
git -C <repo> branch --all --list '*<term>*'
git -C <repo> tag --list '*<term>*'
git -C <repo> diff <reference>...<experiment>
```

Correlate Git history with experiment records and artifact manifests. Report uncertainty
when an environment, data version, checkpoint, or dirty working-tree state was not captured.

Before archiving, record the final commit, environment snapshot, artifact/checkpoint manifest,
result, and conclusion. Remove environments, worktrees, branches, data, or checkpoints only
when the user explicitly requests the exact removal and reconstruction information has been
verified.

## Improve this skill during use

Treat this skill as a maintained research tool:

1. Notice repeated friction, missing safeguards, naming ambiguity, or reconstruction failure.
2. Decide whether the lesson is reusable across research projects. Keep project-specific facts
   in that project's records, not in this skill.
3. Finish or safely pause the user's research task before editing the skill.
4. Make the smallest durable update to `SKILL.md`, a reference, template, or tested script.
5. Run the relevant script test and `quick_validate.py` from `skill-creator`.
6. Review the diff, commit with a semantic message such as `improve: capture dataset checksums`,
   and report the improvement. Do not create a changelog; Git history is the changelog.
7. Push only when the user explicitly requests synchronization or a standing instruction
   authorizes it. Never commit credentials, machine secrets, private research data, or
   project-specific absolute paths.

Keep the main file concise. Put detailed Git, environment, or recording guidance in the
existing reference files and keep references one level deep.
