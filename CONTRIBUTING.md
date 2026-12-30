# Contributing

1. Create a branch.
2. Run `make lint test`. The tests start a real API server through envtest and need no cluster.
3. Open a pull request. CI repeats them, installs the Helm chart and runs the end-to-end suite on kind, on the oldest and the newest supported Kubernetes.

Things that are easy to miss:

- After editing `api/`, run `make manifests generate` and commit the result.
- A new field in `v1` needs a decision about `v1alpha1`: convert it, or say in [API versioning](docs/api-versioning.md) that the old version cannot show it.
- A controller must not assume that admission ran. A default that matters is applied in the reconciler too: see [where defaults live](docs/design.md#where-defaults-live).
- `make scale-test` removes the admission webhooks of the cluster while it runs. Use a cluster of its own.

Commits follow [Conventional Commits](https://www.conventionalcommits.org), one line, in the imperative.
