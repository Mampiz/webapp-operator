# Security

Report a vulnerability through [private reporting on GitHub](https://github.com/Mampiz/webapp-operator/security/advisories/new), not in a public issue. Fixes go into the latest release only.

## What the operator can do in a cluster

It creates, changes and deletes Deployments, Services, HorizontalPodAutoscalers and PodDisruptionBudgets **in every namespace**. It cannot read Secrets, and it has no rights over pods or nodes. The full list is in [`config/rbac/role.yaml`](config/rbac/role.yaml).

Whoever can create a `WebApp` in a namespace can therefore run an image there. Give that right as carefully as the right to create a Deployment.

## Known limits

- **Mutable image tags are refused only when the webhooks are installed.** The default install does not include them, because they need cert-manager. See [what you give up](docs/installation.md#what-you-give-up-without-the-webhooks).
- **The operator checks the tag of an image, not who built it.** [provenance-gate](https://github.com/Mampiz/provenance-gate) does that.
- **A read-only root filesystem and a non-root user are not forced**, because many images break with them. They are options in `spec.security`.

CI looks for known vulnerabilities in the code (`govulncheck`) and in the image (Trivy).
