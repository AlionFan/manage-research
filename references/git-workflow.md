# Git workflow for research

## Preserve source identity

- Prefer cloning the upstream repository so its commit history remains available.
- For a source archive without Git metadata, record the URL, acquisition date, release,
  archive checksum, and paper before making the first source commit.
- Use annotated, immutable tags for acquired and reproduced states.
- Keep local reproduction fixes distinct from experimental changes.

Suggested names:

```text
source/original-YYYYMMDD
reproduced/YYYYMMDD
fix/<specific-reproduction-problem>
exp/<research-question>
study/<parameter-or-behavior>
```

## Use worktrees

Use worktrees when the preserved implementation and active experiment must run side by side:

```bash
git -C <repo> worktree add -b exp/<slug> <sibling-path> <start-point>
git -C <repo> worktree list
```

Create worktrees outside the main repository directory. Never copy `.git` directories by hand.
Before removing a worktree, verify its status from inside that worktree and confirm that all
needed commits and artifacts are preserved.

## Commit research changes

Make one explainable change per commit. Prefer messages such as:

```text
repro: fix HumanML3D path resolution
env: pin PyTorch and CUDA versions
exp: replace CLIP encoder with T5
eval: add guidance-scale sweep
record: capture cross-attention run results
```

Avoid `update`, `final`, `new version`, or `AI changes`. Record why a change exists, not which
editor produced it.

## Compare and recover

Use:

```bash
git log --all --oneline --decorate --grep='<term>'
git branch --all --list '*<term>*'
git tag --list '*<term>*'
git diff <reference>...<experiment>
git show <commit>
```

Do not infer equivalence from folder names. Compare repository roots, remotes, commits, dirty
changes, and tracked content.

## Archive safely

Before removing an inactive environment or worktree, preserve:

- final Git commit and branch/tag;
- experiment record and conclusion;
- exact environment snapshot;
- data/checkpoint manifest and checksums;
- artifact locations and retention decision.

Deleting a branch, worktree, environment, dataset, checkpoint, or artifact remains an explicit
user decision.
