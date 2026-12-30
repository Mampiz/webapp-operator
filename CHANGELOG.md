# Changelog

All notable changes to this project are documented here.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.1.5] - 2026-12-30

### Fixed
- The error ratio panel of the Grafana dashboard says 0% instead of "No data"
  until the first failed reconcile.

### Security
- Go 1.26.12 and `golang.org/x/net` v0.64.0 to pick up CVE fixes, including
  CVE-2026-97044 and CVE-2026-97047 (denial of service).

## [1.1.4] - 2026-12-08

### Fixed
- The operator sent an `Update` for the `Deployment` on every reconcile, which
  showed up as repeated `DeploymentReconciled` events and conflict warnings.

### Changed
- Fields of the pod template that the operator does not set (for example extra
  annotations or environment variables) are now left as they are. Image, ports,
  resources, probe, security context and the container list are still enforced.

## [1.1.3] - 2026-12-07

### Fixed
- The operator had no permission on `events`, so its log filled with `forbidden`
  errors and `kubectl describe webapp` showed no events.

## [1.1.2] - 2026-12-07

### Fixed
- The Helm chart crashed about two minutes after install: it lacked permission
  on `PodDisruptionBudget`. This affected every earlier chart.
- The chart's CRD was out of date and rejected `readinessPath`, `resources`,
  `security` and `podDisruptionBudget`.
- `webhook.enable=true` did not install the webhooks, their certificate or the
  `v1alpha1` conversion, and the manager could not start.
- In `install-with-webhooks.yaml`, version conversion pointed at a Service that
  does not exist and had no CA, so `v1alpha1` requests failed.
- The chart's `ServiceMonitor` referenced a certificate that nothing issued.
- The `v1alpha1` sample had an empty `spec` and was always rejected.

## [1.1.1] - 2026-12-07

### Fixed
- The Helm chart deployed the `1.0.0` image regardless of the chart version.
  `manager.image.tag` now defaults to the chart's `appVersion`.
- Install instructions pointed at `v1.0.0`.

### Security
- Go 1.26.11 and updated `golang.org/x/net`, gRPC and OpenTelemetry modules to
  pick up CVE fixes, including CVE-2026-78661.
- OpenTelemetry modules updated to 1.47.0 (GO-2026-6974).

## [1.1.0] - 2026-09-08

### Changed
- The image is built with Go 1.27.
- Updated Go dependencies, including `prometheus/client_golang` 1.24.1.
- Updated the GitHub Actions used by CI and releases, with Dependabot watching
  dependencies.

## [1.0.0] - 2026-08-25

### Added
- `WebApp` custom resource reconciling a Deployment, a Service and an optional
  HorizontalPodAutoscaler, with owner references for cascade deletion and
  self-healing.
- `Available` status condition and Kubernetes events on meaningful changes.
- Defaulting and validating admission webhooks: a managed-by label, and
  rejection of mutable image tags.
- Custom controller metrics and a Grafana dashboard.
- Helm chart, single-file installer, and CI covering tests, lint, e2e,
  chart install, image release and security scanning.
- **`v1alpha1` API version and a conversion webhook.** `v1` is now the storage
  version; `v1alpha1` remains served (and marked deprecated) so existing
  manifests keep working, with its flat `minReplicas`/`maxReplicas`/`cpuThreshold`
  fields converted to and from the grouped `autoscaling` block. Conversion
  completes partial or inconsistent old data rather than rejecting it, so stored
  objects stay readable. `dist/install.yaml`, which ships without webhooks,
  serves only `v1`.
- `spec.resources` for the application container, and an automatic CPU request
  when autoscaling is enabled without one — CPU target utilization is a
  percentage of the request, so previously the HPA could never scale.
- `spec.readinessPath`, plus a default TCP readiness probe on `spec.port`, so
  `readyReplicas` and the `Available` condition reflect pods that can serve.
- `spec.security` (`runAsNonRoot`, `runAsUser`, `readOnlyRootFilesystem`) on top
  of always-on hardening: all capabilities dropped, no privilege escalation and
  the `RuntimeDefault` seccomp profile.
- `spec.podDisruptionBudget` to protect availability during node drains.
- `Progressing` and `Degraded` status conditions alongside `Available`, all
  carrying `observedGeneration`, and `status.readyReplicas`.
- Printer columns: `kubectl get webapp` now shows Image, Ready, Available, Age.
- Operand metrics `webapp_ready_replicas` and `webapp_info`, and a
  `PrometheusRule` with alerts for sustained reconcile errors, unavailable
  WebApps and a backing-up work queue.
- `make demo` for a scripted end-to-end walkthrough on a kind cluster.
- `docs/design.md` documenting the design decisions and their trade-offs.
- An invalid sample (`config/samples/platform_v1_webapp_invalid.yaml`) that
  demonstrates the validating webhook rejecting a mutable tag.

### Changed
- `spec.replicas` is now optional and defaults to 1; it was required even when
  autoscaling made it meaningless.
- Schema validation now matches the documented contract: `port` is bounded to
  1–65535, `replicas` must be non-negative, and `image` must be a plausible
  image reference.
- Status is written with a merge patch and only when it actually changed,
  instead of an unconditional update.
- The HorizontalPodAutoscaler and PodDisruptionBudget are deleted when their
  spec block is removed; owner references only clean up on parent deletion.
- The release workflow no longer publishes a `latest` tag: the operator rejects
  mutable tags for the workloads it manages and holds itself to the same rule.
- Samples and documentation pin an explicit image tag, so they satisfy the
  operator's own admission policy.
