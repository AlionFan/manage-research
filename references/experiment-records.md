# Experiment records

## Minimum identity

Record enough information to answer:

- What question was tested?
- Which exact code and config ran?
- Which environment, dataset, and checkpoints were used?
- Which command, seeds, and machine/toolchain ran it?
- Where are the outputs?
- What happened and what decision followed?

Minimum fields:

```text
run ID
semantic name
status
timestamps
Git commit / branch / dirty state
command
config snapshot and checksum
environment snapshot
dataset version / split / preprocessing
checkpoint source and checksum
seeds
metrics
artifact locations
observations
conclusion
```

## Naming

Use sortable timestamp plus intent:

```text
20260730T083000Z-cross-attention-fusion
20260731T141500Z-t5-encoder-ablation
```

Do not encode every parameter in a directory name. Store parameters in the config and record.

## Dirty working trees

Prefer committing before a run. If a run must use dirty code, mark it explicitly and capture
the diff as an artifact. A commit hash without dirty-state information is not an exact code
identity.

## Trackers

Reuse an established tracker when it provides searchable code/config/environment/data
identities. Do not maintain duplicate truth manually. Keep a small project-level index only
when no tracker exists or when long-term links and conclusions are otherwise missing.

## Large artifacts

Store large models, videos, logs, and datasets outside ordinary Git. Record stable locations,
checksums, retention state, and access constraints. Use DVC, Git LFS, object storage, or an
experiment tracker when their operational cost is justified.
