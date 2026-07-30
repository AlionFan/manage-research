# Environment reproducibility

## Use two layers

Keep both:

1. A human-maintained direct-dependency specification, such as `environment.yml`,
   `pyproject.toml`, or a short requirements input file.
2. An exact platform snapshot, such as `conda list --explicit`, `conda-lock`, `uv.lock`,
   or a resolver-generated requirements lock.

An exact snapshot alone can be difficult to update; a loose specification alone can resolve
to different packages later.

## Keep the reference environment stable

Once a reference result is reproduced:

- capture the environment;
- stop installing experimental packages into it;
- clone it or create a separate environment for incompatible experimental work;
- update the experiment's dependency files in the same commit as dependency-dependent code.

Conda environments normally share packages through the package cache. Separate environments
therefore provide valuable isolation without necessarily duplicating every downloaded file.

## Record non-Python dependencies

Record versions that affect numerical or build behavior:

- operating system and architecture;
- Python and package manager;
- PyTorch/JAX/TensorFlow;
- CUDA toolkit, GPU driver, cuDNN, and GPU model;
- compiler and critical system libraries;
- custom CUDA extensions and their build commands.

Containers improve portability but do not replace Git commits, configs, dataset versions,
seeds, or GPU/driver compatibility records.

## Handle pip and Conda together

When a Conda environment also contains pip packages:

- export Conda direct history;
- capture the exact Conda package list;
- capture pip packages separately;
- inspect editable installs, local paths, credentials, and private indexes before committing.

Never commit access tokens, authenticated index URLs, `.env` files, or credentials embedded
in configuration.

## Archive and reconstruct

Treat environments as rebuildable cache, not the permanent record. Before deleting one,
verify that the specification, exact snapshot, platform metadata, and any custom build steps
are stored with the relevant project or experiment.
