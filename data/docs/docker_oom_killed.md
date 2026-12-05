# Docker container killed for lack of memory (exit code 137)

## Symptoms
- The container stops or restarts without a clear error in the application logs.
- `docker ps -a` shows `Exited (137)`.
- The app works for a while, then dies under load.

## Common causes
1. The container hit its memory limit (`--memory` or `mem_limit`) and was OOM killed.
2. The host itself ran out of memory.
3. A memory leak in the application.
4. Exit code 137 can also mean someone ran `docker kill` (SIGKILL), so always check the OOMKilled flag.

## How to diagnose
1. Check the flag: `docker inspect --format '{{.State.OOMKilled}}' <container>`. `true` confirms an OOM kill.
2. Check the configured limit (in bytes, 0 means no limit): `docker inspect --format '{{.HostConfig.Memory}}' <container>`.
3. Watch live usage: `docker stats --no-stream`.
4. Look for kernel OOM messages on the host: `sudo dmesg -T | grep -i -e "out of memory" -e "killed process"`.
5. Check host memory: `free -h`.

## Fix
- **Limit too low**: raise it, for example `docker run -m 1g ...`, or for a running container `docker update --memory 1g --memory-swap 1g <container>`.
- **Docker Compose**: set `mem_limit: 1g` on the service (or `deploy.resources.limits.memory` in swarm mode), then `docker compose up -d`.
- **Memory leak**: profile the application, fix the leak, and set a sensible limit with a restart policy.
- **Host out of memory**: add RAM or swap, or move heavy containers to another host.
