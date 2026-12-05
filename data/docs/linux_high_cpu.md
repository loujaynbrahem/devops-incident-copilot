# Linux high CPU usage

## Symptoms
- The server is slow or unresponsive.
- Monitoring shows CPU near 100%, or a high load average.
- Requests time out.

## Common causes
1. A runaway or busy-looping process.
2. Too much traffic or too many worker processes for the available cores.
3. High I/O wait: the CPU is idle but waiting for a slow disk.
4. A container or service without CPU limits starving others.
5. Malware or an unexpected process such as a crypto miner.

## How to diagnose
1. Check load and core count: `uptime` and `nproc`. A load average above the number of cores means saturation.
2. See the top consumers: `top` (press `P` to sort by CPU) or `ps aux --sort=-%cpu | head`.
3. Check the CPU split in `top`: high `us` is user code, high `sy` is the kernel, and high `wa` points to disk I/O.
4. Watch trends: `vmstat 1 5`.
5. For containers: `docker stats --no-stream`.
6. Look at the logs of the suspicious service: `journalctl -u <service> --since "30 min ago"`.

## Fix
- **Runaway process**: ask it to stop with `kill <pid>` (SIGTERM). Use `kill -9 <pid>` only as a last resort.
- **Service problem**: fix the cause shown in its logs, then `sudo systemctl restart <service>`.
- **Too much load**: scale out, add cores, or tune the number of workers.
- **I/O wait**: investigate the disk, its usage, and slow queries.
- **Containers**: set limits, for example `docker run --cpus 1.5 ...`.
- **Unknown process**: check its path and owner, and treat it as a security incident if it is not yours.
