# Kubernetes pod in ImagePullBackOff or ErrImagePull

## Symptoms
- `kubectl get pods` shows `ImagePullBackOff` or `ErrImagePull`.
- The pod stays in `Pending` or never reaches `Running`.

## Common causes
1. A typo in the image name or tag, or the tag does not exist.
2. A private registry and no credentials (missing `imagePullSecrets`).
3. Wrong or expired registry credentials.
4. Registry rate limits (for example Docker Hub for anonymous pulls).
5. The node has no network access to the registry.

## How to diagnose
1. Read the events at the bottom of: `kubectl describe pod <pod>`. The message states the exact reason, such as "not found", "unauthorized", or "toomanyrequests".
2. Check the image in the spec: `kubectl get pod <pod> -o jsonpath='{.spec.containers[*].image}'`.
3. Try pulling it yourself: `docker pull <image:tag>`.
4. Check that the secret exists: `kubectl get secrets`.

## Fix
- **Typo or missing tag**: correct the image, for example `kubectl set image deployment/<name> <container>=<image:tag>`.
- **Private registry**: create a pull secret:
  `kubectl create secret docker-registry regcred --docker-server=<server> --docker-username=<user> --docker-password=<password>`
  then add it to the pod spec under `imagePullSecrets` (`- name: regcred`).
- **Rate limit**: authenticate to the registry, or use a mirror.
- **Network issue**: check DNS and outbound access from the node to the registry.
- Verify afterwards with `kubectl get pods`.
