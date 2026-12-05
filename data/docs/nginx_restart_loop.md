# Nginx container restarting in a loop

## Symptoms
- `docker ps` shows the nginx container with status "Restarting" or a very short uptime.
- The site is unreachable or flickers on and off.

## Common causes
1. Syntax error in `nginx.conf` or a file in `conf.d/`.
2. Port 80 or 443 already used by another process.
3. A mounted file or certificate is missing or has the wrong path.
4. The container was killed for lack of memory (exit code 137).

## How to diagnose
1. Read the last log lines: `docker logs --tail 50 <container>`. Nginx usually prints the exact config error and line number.
2. Check the exit code: `docker inspect --format '{{.State.ExitCode}}' <container>`.
3. Check for a memory kill: `docker inspect --format '{{.State.OOMKilled}}' <container>`. `true` means out of memory.
4. Test the config without starting the service: `docker run --rm -v "$(pwd)/nginx.conf:/etc/nginx/nginx.conf:ro" nginx nginx -t`.
5. Check if the port is taken on the host (Linux): `ss -tulpn | grep :80`.

## Fix
- **Config error**: correct the line shown in the logs, re-run the `nginx -t` test, then `docker restart <container>`.
- **Port conflict**: stop the other process, or map another host port, for example `-p 8080:80`.
- **Missing file**: fix the volume path in `docker run` or `docker-compose.yml` and check that the file exists on the host.
- **Out of memory**: raise the memory limit (see the "Docker container killed for lack of memory" runbook).
