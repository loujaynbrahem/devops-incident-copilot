# Docker containers cannot reach each other

## Symptoms
- One container fails to connect to another: "connection refused", "could not resolve host" or timeouts.
- The app works from the host but not between containers.

## Common causes
1. The containers are on different Docker networks.
2. The app uses `localhost` to reach another container. Inside a container, `localhost` means the container itself.
3. The default `bridge` network does not provide name resolution. User-defined networks do.
4. The wrong port is used. Between containers, use the container port, not the published host port.
5. The target service is not listening or not ready yet.

## How to diagnose
1. List networks: `docker network ls`.
2. See which containers are on a network: `docker network inspect <network>`.
3. See the networks of one container: `docker inspect --format '{{json .NetworkSettings.Networks}}' <container>`.
4. Test name resolution from inside the container: `docker exec <container> getent hosts <other-container-or-service>`.
5. Test the connection: `docker exec <container> curl -sv http://<service>:<port>` (install curl if it is missing).

## Fix
- **Different networks**: attach the container, for example `docker network connect <network> <container>`.
- **Name resolution**: create a user-defined network with `docker network create mynet` and run both containers with `--network mynet`. With Docker Compose, services in the same file share a network automatically, so use the service name as the hostname.
- **localhost**: replace it with the service or container name.
- **Wrong port**: use the container port, for example `http://db:5432`, not the host mapping.
- **Not ready**: check the target container logs with `docker logs <container>` and add a healthcheck or `depends_on` condition.
