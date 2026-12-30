<h1 align="center">webapp-operator</h1>

<p align="center">
  You describe a web service in one small resource.<br>
  The operator creates everything it needs on Kubernetes, and keeps it that way.
</p>

<p align="center">
  <a href="https://github.com/Mampiz/webapp-operator/actions/workflows/test.yml"><img alt="Tests" src="https://github.com/Mampiz/webapp-operator/actions/workflows/test.yml/badge.svg"></a>
  <a href="https://github.com/Mampiz/webapp-operator/actions/workflows/lint.yml"><img alt="Lint" src="https://github.com/Mampiz/webapp-operator/actions/workflows/lint.yml/badge.svg"></a>
  <a href="https://github.com/Mampiz/webapp-operator/actions/workflows/security.yml"><img alt="Security" src="https://github.com/Mampiz/webapp-operator/actions/workflows/security.yml/badge.svg"></a>
  <a href="https://github.com/Mampiz/webapp-operator/releases/latest"><img alt="Release" src="https://img.shields.io/github/v/release/Mampiz/webapp-operator"></a>
  <img alt="Go 1.26" src="https://img.shields.io/badge/Go-1.26-00ADD8?logo=go&logoColor=white">
  <img alt="Kubernetes 1.29 to 1.36" src="https://img.shields.io/badge/Kubernetes-1.29%20to%201.36-326CE5?logo=kubernetes&logoColor=white">
  <a href="LICENSE"><img alt="License: Apache 2.0" src="https://img.shields.io/badge/license-Apache%202.0-blue"></a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/architecture-dark.svg">
    <img src="docs/assets/architecture-light.svg" width="100%" alt="A WebApp goes through admission to the operator, which creates a Deployment, a Service, an autoscaler and a disruption budget, puts back whatever somebody changes, and reports the status">
  </picture>
</p>

## Why

A simple service on Kubernetes needs three or four manifests that have to agree with each other. Nothing checks that they do, and nothing notices when somebody edits one by hand. Here it is one resource:

```yaml
apiVersion: platform.miportfolio.com/v1
kind: WebApp
metadata:
  name: my-api
spec:
  image: my-api:v1.2.3        # explicit tag: "latest" is rejected
  port: 8080
  autoscaling:
    minReplicas: 2
    maxReplicas: 10
    cpuThresholdPercent: 70
```

It is not always the right tool. [Prior art](docs/prior-art.md) compares it with Helm, kro and Knative, and says when a chart is enough.

## Results

| Question | Measured |
|---|---|
| Somebody deletes the Deployment. When is it back? | [Within a second](docs/showcase.md#4-self-healing-delete-what-the-operator-owns) |
| Does it slow down with more services? | No. Reconcile p95 stays at 50 ms with 100 and with 250 WebApps |
| How much memory does it need? | 55 MB with 250 WebApps |
| Does CPU autoscaling work with no resources set? | Yes. The operator adds the CPU request that the autoscaler needs |
| Do manifests of the old API version still work? | Yes. `v1alpha1` is [converted](docs/api-versioning.md) to `v1`, with round-trip tests |

The scale figures come from a single-node kind cluster. [Scale](docs/scale.md) has the method, and what was not measured.

<p align="center">
  <img src="docs/assets/demo.gif" width="820" alt="One WebApp becomes a running service, survives the deletion of its Deployment, and an image with a mutable tag is refused">
</p>

## Try it

It needs Docker, `kind`, `kubectl` and Go. This creates a cluster, installs the operator and walks through what it does:

```bash
make demo
```

## Install

On a cluster of your own, from a tagged release:

```bash
kubectl apply -f https://github.com/Mampiz/webapp-operator/releases/download/v1.1.4/install.yaml
```

Or with Helm:

```bash
helm install webapp-operator \
  oci://ghcr.io/mampiz/charts/webapp-operator --version 1.1.4 \
  --namespace webapp-operator-system --create-namespace
```

Both work without cert-manager. The admission webhooks need it, and they are what refuses mutable image tags: see [Installation](docs/installation.md).

## How it behaves

- **It compares, it does not react.** Every pass works out what should exist from the spec, so a change made while the operator was down is corrected too. [Design notes](docs/design.md)
- **One writer per field.** With autoscaling on, the autoscaler owns the replica count and the operator leaves it alone.
- **It says what is really happening.** `Available`, `Progressing` and `Degraded` tell a broken image from a broken operator.

  ```console
  $ kubectl get webapp
  NAME            IMAGE                                     READY   AVAILABLE   AGE
  webapp-sample   nginxinc/nginx-unprivileged:1.27-alpine   2       True        3m40s
  ```

- **Bad input is refused early.** Ranges and rules between fields are checked by the API server, before any code of the operator runs. [Admission](docs/webhooks.md)
- **Pods are hardened by default.** No capabilities, no privilege escalation, the `RuntimeDefault` seccomp profile.

## Observability

Metrics of the operator and of what it manages, alerts for the failures that matter, and a [Grafana dashboard](docs/observability.md) ready to import:

<p align="center">
  <img src="docs/assets/grafana.png" width="820" alt="Grafana dashboard: reconciles per second, error ratio, latency and objects created">
</p>

## Documentation

| | |
|---|---|
| [Getting started](docs/getting-started.md) | From an empty cluster to a running `WebApp`, step by step |
| [Showcase](docs/showcase.md) | Seven behaviours that plain manifests do not have, with real output |
| [Installation](docs/installation.md) | Manifest or Helm, webhooks, upgrades, supported versions |
| [API reference](docs/api-reference.md) and [versioning](docs/api-versioning.md) | Every field, and how old manifests keep working |
| [Design notes](docs/design.md) | Why it behaves this way, and what was given up |
| [Scale](docs/scale.md) and [capability levels](docs/capability-levels.md) | What was measured, and how it compares with the Operator Framework levels |
| [Observability](docs/observability.md) and [troubleshooting](docs/troubleshooting.md) | For whoever runs it |

It runs as part of a larger platform in [platform-infra](https://github.com/Mampiz/platform-infra), and creates the services of [idp-backstage](https://github.com/Mampiz/idp-backstage).

## Development

```bash
make test                 # integration tests against a real API server (envtest)
make manifests generate   # after editing api/
make run                  # run the operator locally against the current cluster
make scale-test           # reproduce the scale figures. Only on a cluster of its own
```

`make scale-test` removes the admission webhooks of the cluster while it runs. The logic is in [`webapp_controller.go`](internal/controller/webapp_controller.go) and the API in [`webapp_types.go`](api/v1/webapp_types.go).

## License

[Apache 2.0](LICENSE)
