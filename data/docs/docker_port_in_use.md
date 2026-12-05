# Docker "port is already allocated" error

## Symptoms
- `docker run` or `docker compose up` fails with `Bind for 0.0.0.0:8080 failed: port is already allocated`.
- Or the error says `address already in use`.
- The container never starts.

## Common causes
1. Another container already publishes the same host port.
2. A non-Docker process on the host is using that port.
3. An old stopped or crashed container still holds the port mapping.

## How to diagnose
1. List containers and their ports: `docker ps --format "table {{.Names}}\t{{.Ports}}"`.
2. Find the container that publishes the port: `docker ps --filter "publish=8080"`.
3. Find the process on the host (Linux or macOS): `sudo lsof -i :8080` or `ss -tulpn | grep :8080`.
4. On Windows: `netstat -ano | findstr :8080`, then identify the process with `tasklist /FI "PID eq <pid>"`.

## Fix
- **Another container**: stop it with `docker stop <container>`, or remove it with `docker rm -f <container>`.
- **Host process**: stop that process, or choose a different host port.
- **Change the mapping**: use another host port, for example `-p 8081:80`, or edit `ports:` in `docker-compose.yml`. The format is `HOST_PORT:CONTAINER_PORT`, and only the host port needs to change.
- After the fix, run `docker compose up -d` or `docker run` again.
