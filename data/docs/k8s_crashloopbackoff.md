# Kubernetes pod in CrashLoopBackOff

## Symptoms
- `kubectl get pods` shows `CrashLoopBackOff` and a growing number of restarts.
- The pod starts, crashes, and Kubernetes waits longer before each new try.

## Common causes
1. The application crashes at startup (bug, bad configuration, missing dependency).
2. A wrong `command` or `args` in the pod spec.
3. A missing environment variable, ConfigMap, or Secret.
4. A failing liveness probe that keeps killing a healthy but slow app.
5. The container runs out of memory (exit code 137, reason `OOMKilled`).

## How to diagnose
1. List pods: `kubectl get pods`.
2. Read details and events: `kubectl describe pod <pod>`. Look at `Last State`, `Reason`, and `Exit Code`.
3. Read the logs of the crashed run: `kubectl logs <pod> --previous`. Add `-c <container>` for multi-container pods.
4. Check recent cluster events: `kubectl get events --sort-by=.metadata.creationTimestamp`.
5. Check resource limits and usage: `kubectl top pod <pod>` (needs metrics-server).

## Fix
- **Application error**: fix the bug or the configuration shown in the logs, then redeploy.
- **Wrong command or args**: correct them in the Deployment manifest and apply it with `kubectl apply -f <file>`.
- **Missing ConfigMap or Secret**: create it, or fix its name in the manifest.
- **Probe too strict**: raise `initialDelaySeconds` or `timeoutSeconds`, or add a `startupProbe`.
- **OOMKilled**: raise `resources.limits.memory`.
- Restart the workload after the fix: `kubectl rollout restart deployment/<name>`.
