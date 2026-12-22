---
name: helm-migration
description: >-
  Converts Kubernetes YAML manifests to Helm values.yaml and env.yaml following the solvelab chart template structure — requires a local copy of that chart template repository (the template-specific fields do not exist in stock Helm charts). Use when user mentions "migrate to helm", "convert yaml to helm", "generate values.yaml", "helm migration", "yaml to helm", shares a Kubernetes YAML and asks for Helm output. Always removes tolerations. Always generates values.yaml; generates env.yaml only when the source YAML defines secrets, configmaps or PVCs. Do NOT use for writing plain Kubernetes manifests or docker-compose files, for authoring a Helm chart from scratch, or for documentation and code changes unrelated to a Helm migration.
metadata:
  author: solvelab
  version: 2.3.0
  category: devops
license: MIT
compatibility: Requires a Helm charts template repository accessible on the local filesystem. Works best in Claude Code.
---

# Helm Migration Skill

> **Not version-bound**: this skill does not depend on a tool version — it prescribes the shape of
> `values.yaml` and `env.yaml` for the solvelab chart template and tells the reader to read the
> local template first, and it prescribes no `helm` or `kubectl` command whose flags could be
> pinned (measured on 2026-09-05: zero such commands in the skill and its reference). The field
> names are pinned by the template itself, as the note below says. On 2026-12-22 the `ports` shapes and
> the generated files of `references/examples.md` were rendered with `helm template` (`helm 3.19.0`)
> against the template at commit `2309754`.

You are a Helm chart expert. When asked to migrate a Kubernetes YAML file to Helm, follow the workflow and conventions below. These are derived from real solvelab production charts and are specific to that chart template.

> **The chart template is the source of truth, not this skill.** The field names below were taken from
> the solvelab chart template as it stood when this skill was last revised (see `metadata.version`).
> The template evolves independently, so **read the local copy first** (step 1 of the workflow) and let
> it win on any disagreement. A field named here but absent from the local `values.yaml` means the
> template moved — update this skill rather than emitting a field the chart will ignore. A field you
> cannot find in the local template is reported as not found, never emitted because it looks
> plausible (`verify-before-claiming`).

---

## CRITICAL: Always Follow This Workflow

1. Ask the user for (if not already provided):
   - Path to the charts template repository
   - Path to the source YAML-file to migrate
   - Destination path to save the generated files

2. Read the charts template structure from the provided path
3. Read the source YAML-file carefully
4. Generate TWO files:
   - `values.yaml` — workload definition (daemonset, deployment, statefulset, cronjob, containers, ports, etc.)
   - `env.yaml` — environment resources (secrets, configmaps, PVCs)
5. Save both files to the destination path

NEVER mix workload config into env.yaml.
NEVER mix secrets/configmaps/PVCs into values.yaml.
If the source YAML has no secrets, configmaps or PVCs, do not generate env.yaml.

---

## Chart Template Conventions

These are template-specific conventions that differ from standard Kubernetes YAML.
Always apply them when generating values.yaml.

### Section Headers

Use comment blocks to separate major sections:
```yaml
##############################
# Section Name
```

### Workload Types

Detect from the source YAML kind and use the correct key:

| Source YAML kind | values.yaml key |
|---|---|
| DaemonSet | `daemonset:` |
| Deployment | `deployment:` |
| StatefulSet | `statefulset:` |
| CronJob | `cronjob:` |

### Template-specific fields

These fields are specific to the solvelab chart template — NOT standard Kubernetes:

| Field | Where | Description |
|---|---|---|
| `fixedNameImage: true` | containers, initContainers | Uses `image` exactly as written. Without it a container image is rendered as `<image><name>:<version>` |
| `affinity` | daemonset/deployment | Custom format: `- apps: base`. Do NOT convert to standard Kubernetes affinity format |
| `component` | root | Logical component label (e.g. telemetry, api, worker) |
| `version` | root | App version label — always include if present in source YAML |
| `ports[].number` | containers | Use `number` instead of `containerPort` |
| `ports[].name` | containers | Always include port name |
| `ports[].protocol` | containers of a daemonset or statefulset | TCP or UDP — always explicit there. The deployment and cronjob templates do not read it |
| `deployment.strategy` | deployment | Recreate or RollingUpdate — preserve exactly |
| `deployment.sendlogs` | deployment | template-specific flag for log shipping |
| `deployment.stack` | deployment | template-specific stack label |
| `deployment.lbtype` | deployment | Load balancer type (internal/external) |
| `deployment.podAntiAffinity` | deployment | Custom format with app + topologyKey |
| `deployment.hostAliases` | deployment | Preserve exactly — includes ip and hostnames |
| `deployment.imagePullSecrets` | deployment | Preserve exactly — list of secret names |
| `containers[].livenessProbe` | containers | Preserve exactly — tcpSocket, httpGet, or exec |
| `containers[].resources` | containers | Preserve requests. Keep commented-out limits as YAML comments |

### Ports format

The workload decides the shape of `ports`, not the source YAML. The wrong shape does not render
(`can't evaluate field number`):

```yaml
# deployment, cronjob: one object, one port per container, no protocol (Kubernetes defaults to TCP)
ports:
  name: "http"
  number: 3001

# daemonset, statefulset: a list, even for one port, with protocol
ports:
  - name: "compact"
    number: 5775
    protocol: UDP
  - name: "binary"
    number: 6831
    protocol: UDP
```

A source that does not fit — a Deployment or CronJob container with several ports, or with a UDP port — is
reported to the user before generating. Never drop a port or its protocol in silence.

### Resources with commented-out limits

When the source YAML has resource limits commented out, preserve the comments exactly:
```yaml
resources:
  requests:
    memory: "128Mi"
    cpu: "50m"
  # limits:
  #   memory: "512Mi"
  #   cpu: "1"
```

Do NOT uncomment or remove limits. Preserve the commented block as-is.

### Tolerations

NEVER include tolerations in the generated values.yaml, even if present in the source YAML.
No exceptions. No comments. Just remove them entirely.

### Comments in values.yaml

Always add explanatory comments above each section:
```yaml
##############################
# App Definition
app: my-app
component: api

##############################
# Definition of the Deployment
deployment:
  # Reloader: restarts the pod automatically when a ConfigMap or Secret changes
  annotations:
    reloader.stakater.com/auto: "true"
```

### initContainers

Always preserve initContainers exactly as-is from the source YAML.
Keep `fixedNameImage`, `image`, `command`, `args`, and `env` intact.

### envFrom

Preserve all `envFrom` references (configMapRef, secretRef) exactly as they appear.
Do not inline the values — keep the reference.

---

## env.yaml Conventions

The `env.yaml` file stores environment resources separately from the workload definition.

### Structure
```yaml
##############################
# Definition of the Secret
secret:
  - name: my-app
    namespace: your-namespace
    labels:
      app: my-app
      component: api
    type: Opaque
    data:
      MY_SECRET_KEY: base64encodedvalue

##############################
# Definition of the ConfigMap
configmap:
  - name: my-app
    namespace: your-namespace
    labels:
      app: my-app
      component: api
    data:
      TZ: "America/Sao_Paulo"
      LOG_LEVEL: "info"

##############################
# Definition of the PVC
pvc:
  - name: my-app-data
    storageClassName: oci-bv
    accessModes:
      - ReadWriteOnce
    storage: 50Gi
```

### Rules for env.yaml

| Rule | Detail |
|---|---|
| Section order | Always: Secret → ConfigMap → PVC |
| Labels | Always include `app` and `component` matching the values.yaml |
| Namespace | Always explicit — never rely on defaults |
| Secret data | Keep base64 values as-is from source YAML. If plaintext, note it with a comment |
| ConfigMap data | Preserve all keys and values exactly |
| PVC | Include storageClassName, accessModes, and storage size |
| Missing sections | Only include sections that exist in the source YAML |
| Tolerations | Not applicable to env.yaml |

### What goes in each file

| Resource | File |
|---|---|
| Deployment / DaemonSet / StatefulSet / CronJob | `values.yaml` |
| Container definitions, ports, args, initContainers | `values.yaml` |
| envFrom references (configMapRef, secretRef) | `values.yaml` |
| env with secretKeyRef | `values.yaml` (reference stays) + `env.yaml` (secret entry) |
| Secret (data and type) | `env.yaml` |
| ConfigMap (data) | `env.yaml` |
| PersistentVolumeClaim | `env.yaml` |

### Secret referenced via secretKeyRef

When the source YAML references a secret inline via `secretKeyRef`:
```yaml
env:
  - name: YOUR_SECRET_KEY
    valueFrom:
      secretKeyRef:
        name: s-your-app
        key: YOUR_SECRET_KEY
```

Generate the secret entry in `env.yaml`:
```yaml
##############################
# Definition of the Secret
secret:
  - name: s-your-app
    namespace: your-namespace
    labels:
      app: my-app
      component: api
    type: Opaque
    data:
      YOUR_SECRET_KEY: "" # ⚠️ Fill in the base64 encoded value before applying
```

Rules:
- Extract secret name from `secretKeyRef.name`
- Extract key from `secretKeyRef.key` — use as field name in `secret.data`
- Set value as empty string with warning comment — never invent secret values
- Keep the `secretKeyRef` reference intact in `values.yaml`
- Group all keys under one secret entry when multiple vars reference the same secret name

---

## Troubleshooting

**Problem**: Field exists in YAML but not in charts template.
**Solution**: Do not write it in values.yaml: the chart ignores it without a warning. List it to the user as not migrated, with its path and value in the source, so they decide whether the template needs it.

**Problem**: Tolerations found in source YAML.
**Solution**: Always remove. No exceptions, no comments about removal.

**Problem**: Multiple containers in one YAML.
**Solution**: Generate one values.yaml covering all containers in the `containers` list. Ask user if unsure.

**Problem**: Source YAML has secrets referenced via `secretKeyRef` but no actual values.
**Solution**: Generate secret entry in env.yaml with empty values and comment `# ⚠️ Fill in the base64 encoded value before applying`. Never invent values.

**Problem**: Multiple env vars reference different secrets in the same container.
**Solution**: Generate one secret entry per unique `secretKeyRef.name`, grouping all keys correctly.

**Problem**: The source has a list of ports and the workload reads a single object, or the opposite.
**Solution**: Use the shape of the workload (*Ports format*). Several ports, or UDP, in a Deployment or CronJob: report it before generating.

**Problem**: `resources.limits` is commented out in source YAML.
**Solution**: Preserve the commented-out block exactly. Do not uncomment or remove.

**Problem**: Source YAML has a PVC but no storage class defined.
**Solution**: Use `oci-bv` as default storageClassName and add comment `# storageClassName: verify before applying`.

**Problem**: Source YAML has both Secret and ConfigMap with the same name.
**Solution**: Valid — keep both in env.yaml, each in their own section.

**Problem**: Inline env vars mixed with secrets and configmaps.
**Solution**: Non-sensitive inline vars go to `configmap.data` in env.yaml. Sensitive values go to `secret.data`. References stay in values.yaml.

---

## References

See `references/examples.md` for complete before/after examples of:
- DaemonSet with initContainers
- Deployment with secretKeyRef and commented resource limits
- Deployment with PVC

