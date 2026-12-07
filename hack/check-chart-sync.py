#!/usr/bin/env python3
"""Fail when the Helm chart drifts from the kustomize manifests.

Compares CRD specs, RBAC rules and webhook definitions of the rendered chart
against dist/install-with-webhooks.yaml (run `make build-installer` first).
"""

import subprocess
import sys

import yaml

FIELDS = {
    "CustomResourceDefinition": "spec",
    "ClusterRole": "rules",
    "Role": "rules",
    "MutatingWebhookConfiguration": "webhooks",
    "ValidatingWebhookConfiguration": "webhooks",
}


def load(text):
    return {
        (doc["kind"], doc["metadata"]["name"]): doc.get(FIELDS[doc["kind"]])
        for doc in yaml.safe_load_all(text)
        if doc and doc["kind"] in FIELDS
    }


chart = load(subprocess.check_output([
    "helm", "template", "webapp-operator", "dist/chart",
    "--namespace", "webapp-operator-system",
    "--set", "webhook.enable=true",
    "--set", "certManager.enabled=true",
    "--set", "rbac.helpers.enabled=true",
], text=True))
with open("dist/install-with-webhooks.yaml") as f:
    manifests = load(f.read())

failed = False
for key in sorted(set(chart) | set(manifests)):
    name = "/".join(key)
    if key not in chart:
        print(f"missing from the chart: {name}")
    elif key not in manifests:
        print(f"only in the chart: {name}")
    elif chart[key] != manifests[key]:
        print(f"differs: {name} ({FIELDS[key[0]]})")
    else:
        continue
    failed = True

if failed:
    sys.exit("the Helm chart is out of sync with the kustomize manifests")
print(f"chart in sync with the manifests ({len(chart)} objects)")
