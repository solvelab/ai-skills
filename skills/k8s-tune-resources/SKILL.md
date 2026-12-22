---
name: k8s-tune-resources
description: >-
  Bulk-edit Kubernetes resource requests/limits across many git repos discovered from the pods running
  on nodes with a given label. For each pod it derives the repo name from the image, clones it, checks
  out a target branch, patches the chart values files with a sed pair, then commits and pushes. Use
  when the user asks to "tune", "reduce", "scale down" or "ajustar resources" of pods on nodes selected
  by a label across multiple repos. This skill pushes to many repositories at once — it runs dry by
  default and requires an explicit opt-in to push. Do NOT use for editing a single repo (edit it
  directly) or for live `kubectl patch` changes that bypass GitOps.
metadata:
  author: solvelab
  version: 2.1.0
  category: devops
license: MIT
compatibility: Requires kubectl with a context on the target cluster, git, and push access to the repos.
---

# k8s-tune-resources

Skill for repeating the cluster-wide resources tuning routine across different Kubernetes clusters and label selectors.

> **Verified against**: `kubectl v1.36.1` · `git 2.47.3`. Every flag the workflow uses — `-l`,
> `-A`, `--field-selector`, `-o jsonpath` — was probed against that client. The clone URL template
> assumes Bitbucket over SSH; adapt the host for any other forge. Probed on 2026-08-06 (change
> `onboard-k8s-tune-resources`, commit `d1e22a4`). Probed on 2026-12-22: the Step 2 loop and the rollback
> ran in five throwaway repositories with local bare remotes, never against a real cluster or forge. The
> repository the run did not change kept its last commit, and a commit pushed after the run was kept.
>
> **This skill pushes to many repositories.** The Step 2 loop runs with `DRY_RUN=1` by default and
> never pushes until you set it to `0`. Read the dry-run report first — see *Safety notes*.

## Required inputs (ask the user if missing)

1. **Node label selector** — e.g. `apps=<group>`
2. **Image-name prefix filter(s)** — substrings to grep on image names to pick which repos to
   touch (e.g. `myapp`, `ma-`)
3. **Git host workspace/org** — the org the repos live under (the clone URL template is
   `git@bitbucket.org:<ORG>/<REPO>.git`; adapt the host if you are not on Bitbucket)
4. **Target branch** — default `deploy`
5. **values.yaml relative paths** — default `deploy/dev/values.yaml` and `deploy/hml/values.yaml`
6. **Patches (sed pairs)** — default:
   - `memory: "128Mi"` → `memory: "64Mi"`
   - `cpu: "50m"` → `cpu: "25m"`
7. **Commit message** — default `chore: reduce resources requests to 64Mi/25m in dev and hml`
8. **kubeconfig context** — confirm `kubectl config current-context` matches the cluster the user wants

## Workflow

### Step 1 — Discover repos

```bash
kubectl get nodes -l <LABEL>
```

For each node, list pods + container images and filter by the prefix(es):

```bash
for NODE in <node1> <node2> ...; do
  kubectl get pods -A --field-selector spec.nodeName=$NODE \
    -o jsonpath='{range .items[*]}{.metadata.namespace}{" "}{.metadata.name}{" "}{.spec.containers[*].image}{"\n"}{end}' \
    | grep -E '<PREFIX_REGEX>'
done
```

Extract repo name from image: segment after the last `/`, before `:` (strip tag). Dedupe.
Save list to `/tmp/<scope>-repos.txt` (one repo per line).

Show the list to the user and confirm scope before proceeding.

### Step 2 — Mass clone / edit / commit / push

Use `/tmp/<scope>-work/` as workdir.

```bash
LIST=/tmp/<scope>-repos.txt
WORK=/tmp/<scope>-work
ORG=<bitbucket-org>
BRANCH=<branch>
COMMIT_MSG="<commit-message>"
DRY_RUN=${DRY_RUN:-1}          # 1 = clone, patch and report; never push. Flip to 0 only after review.
mkdir -p "$WORK"
LOG=$WORK/run.log
: > "$LOG"
PUSHED=$WORK/pushed-$(date +%Y%m%dT%H%M%S).tsv   # one per run: what a rollback may revert

status() { printf '%-60s %s\n' "$1" "$2" | tee -a "$LOG"; }

while IFS= read -r repo; do
  [ -z "$repo" ] && continue
  cd "$WORK" || exit 1

  if [ ! -d "$repo" ]; then
    if ! git clone --quiet "git@bitbucket.org:${ORG}/${repo}.git" 2>>"$LOG"; then
      status "$repo" "CLONE_FAIL"; continue
    fi
  fi

  cd "$WORK/$repo" || { status "$repo" "CD_FAIL"; continue; }
  git fetch --quiet origin 2>>"$LOG" || { status "$repo" "FETCH_FAIL"; continue; }

  if ! git ls-remote --exit-code --heads origin "$BRANCH" >/dev/null 2>&1; then
    status "$repo" "NO_${BRANCH}_BRANCH"; continue
  fi

  git checkout --quiet "$BRANCH" 2>>"$LOG" || git checkout --quiet -b "$BRANCH" "origin/$BRANCH" 2>>"$LOG"
  git reset --quiet --hard "origin/$BRANCH" 2>>"$LOG"

  changed=0
  for f in deploy/dev/values.yaml deploy/hml/values.yaml; do
    if [ ! -f "$f" ]; then
      status "$repo:$f" "NO_VALUES_YAML"; continue
    fi
    sed -i \
      -e 's/memory: "128Mi"/memory: "64Mi"/' \
      -e 's/cpu: "50m"/cpu: "25m"/' \
      "$f"
    if ! git diff --quiet -- "$f"; then
      changed=1
      git add "$f"
    fi
  done

  if [ "$changed" -eq 0 ]; then
    status "$repo" "NO_CHANGE"; continue
  fi

  if [ "$DRY_RUN" != "0" ]; then            # unset or mistyped is dry too
    status "$repo" "WOULD_CHANGE"; git --no-pager diff --cached --stat >>"$LOG"; continue
  fi

  if ! git commit --quiet -m "$COMMIT_MSG" 2>>"$LOG"; then
    status "$repo" "COMMIT_FAIL"; continue
  fi
  # Recorded before the push: a push can land and still report a failure.
  printf '%s\t%s\n' "$repo" "$(git rev-parse HEAD)" >>"$PUSHED" || { status "$repo" "RECORD_FAIL"; continue; }
  if git push --quiet origin "$BRANCH" 2>>"$LOG"; then
    status "$repo" "PUSHED"
  else
    status "$repo" "PUSH_FAIL"
  fi
done < "$LIST"
echo "---DONE---" | tee -a "$LOG"
```

### Step 3 — Report

Summarize per-repo status from the log: WOULD_CHANGE (dry run) / PUSHED / NO_CHANGE / CLONE_FAIL / FETCH_FAIL / NO_<BRANCH>_BRANCH / NO_VALUES_YAML / COMMIT_FAIL / RECORD_FAIL / PUSH_FAIL. After a real run, also give the path of its `pushed-<run-id>.tsv`.

## Safety notes

- **Dry run first, always.** The loop above honours `DRY_RUN`; leave it at `1` for the first pass,
  read the report, and only then re-run with `DRY_RUN=0`. A prose instruction to "confirm scope" is
  not a safety mechanism — the flag is.
- **Rollback plan before the push, not after.** The run records each commit it makes in
  `$WORK/pushed-<run-id>.tsv`, and the rollback reverts those commits, by id, and nothing else. Never
  revert `HEAD` across the list: where the run changed nothing, `HEAD` is somebody else's commit. The
  rollback pushes too, so it runs dry first, and the person approves its report before `DRY_RUN=0`:

  ```bash
  WORK=/tmp/<scope>-work
  BRANCH=<branch>
  PUSHED=$WORK/pushed-<run-id>.tsv         # the run to undo
  # Not taken from the shell, where the run may have left it at 0. Edit it after the approval.
  DRY_RUN=1

  while read -r repo sha; do
    cd "$WORK/$repo" && git fetch --quiet origin "$BRANCH" || { echo "$repo FETCH_FAIL"; continue; }
    git merge-base --is-ancestor "$sha" FETCH_HEAD || { echo "$repo NOT_ON_REMOTE"; continue; }
    [ "$DRY_RUN" != "0" ] && { echo "$repo WOULD_REVERT $sha"; continue; }
    # From the current tip, so commits pushed after the run stay.
    if git checkout --quiet --force -B "$BRANCH" FETCH_HEAD && git revert --no-edit "$sha" >/dev/null; then
      git push --quiet origin "$BRANCH" && echo "$repo REVERTED" || echo "$repo PUSH_FAIL"
    else
      git revert --abort 2>/dev/null
      echo "$repo REVERT_FAIL"             # a conflict, or already reverted: look by hand
    fi
  done < "$PUSHED"
  ```

  Never `push --force` across a fleet. Keep the `pushed-*.tsv` files until the change is accepted:
  `$WORK` is disposable, and they are the only record of what to revert.
- `git reset --hard "origin/$BRANCH"` discards anything already in a reused workdir. That is
  deliberate (it guarantees a clean base) but it means the workdir is disposable — never point
  `$WORK` at a directory you are also working in.
- This pushes to many repos. Always confirm scope (cluster context, label, image filter, list of repos) **before** running Step 2.
- Per global rule (`~/.claude/CLAUDE.md`): commit messages must **not** include any `Co-Authored-By: Claude` line.
- The sed patterns only match the literal strings `memory: "128Mi"` and `cpu: "50m"`. If a repo already uses other values (e.g. `256Mi`), it falls through as `NO_CHANGE`. Limits (`512Mi`, `1`) are preserved because they don't collide.
- If `deploy/dev/values.yaml` or `deploy/hml/values.yaml` is missing, the script skips that file but still commits/pushes the env that did change.
- Some repos store values at the repo root (`dev/values.yaml`) instead of under `deploy/`. Verify path on a sample repo first; adapt the `for f in ...` list if needed.

## Blast radius — what this has actually done

A real run touched **51 repositories** from a single label selector (2 nodes, two image-name
prefixes). That is the scale to plan for: a wrong sed pair is 51 bad commits pushed to a shared
branch, and there is no undo button.

Sizing the run before you make it:

```bash
wc -l "$LIST"                      # how many repos will be pushed to
head -20 "$LIST"                   # do these names look like what you expect?
```

Do not record cluster addresses, customer names or org slugs in this skill. They belong to the run,
not to the doctrine — the run asks for them as inputs (see *Required inputs*), and this file is
published.
