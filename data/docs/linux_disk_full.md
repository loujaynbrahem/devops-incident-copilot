# Linux disk full ("No space left on device")

## Symptoms
- Errors such as `No space left on device`.
- Services fail to write logs or files, databases stop, and deployments fail.

## Common causes
1. Large or unrotated log files, often in `/var/log`.
2. Docker images, volumes, and build cache piling up in `/var/lib/docker`.
3. Inodes exhausted, caused by millions of tiny files, even if space looks free.
4. A deleted file still held open by a running process.
5. Old backups, core dumps, or temporary files.

## How to diagnose
1. Check space per filesystem: `df -h`.
2. Check inodes: `df -i`. A value of 100% in `IUse%` means inode exhaustion.
3. Find the biggest directories: `sudo du -xh / --max-depth=1 2>/dev/null | sort -h | tail`. Repeat inside the largest folder.
4. Find big files: `sudo find /var/log -type f -size +100M`.
5. Check Docker usage: `docker system df`.
6. Find deleted files still open: `sudo lsof +L1`.

## Fix
- **Logs**: truncate a big log with `sudo truncate -s 0 <file>`, and set up `logrotate`. For systemd logs: `sudo journalctl --vacuum-size=200M`.
- **Docker**: remove unused data with `docker system prune` (review what it lists first, and use `docker system prune -a --volumes` only when you are sure).
- **Package cache** (Debian or Ubuntu): `sudo apt clean`.
- **Deleted but open files**: restart the process that holds them, shown by `lsof +L1`.
- **Inodes**: find and delete directories with huge numbers of small files.
- Prevent it: add disk usage monitoring and an alert at 80%.
