# Exercise 02 — See the isolation

**Demo break:** 02 · **Time:** 8 minutes

## Goal

Observe Linux namespaces, cgroups, and the container's private root filesystem
from both inside and outside a running container.

We use `alpine` because its BusyBox userland includes the tools we need
(`ps`, `ip`, `hostname`, `mount`) in a very small image.

## Prerequisites

Docker Engine is installed inside Ubuntu on WSL 2 and the daemon is running. If
you have not done exercises 00 and 01, do those first.

In this lab, **the host** means your Ubuntu environment, not Windows. The
container is a process on the WSL 2 Linux kernel, so it does not appear as its
own process in Windows Task Manager.

Docker Desktop does not work for step 3: its containers run outside your Ubuntu
distribution.

## Step 1 — Start a container that stays alive

```bash
docker run -d --name iso alpine:3.20 sleep 3600
echo "--- CONTAINERS ---"; docker ps
```

`sleep 3600` keeps the container running for an hour. Without a long-running
process, the container would exit immediately.

## Step 2 — Look from the inside

```bash
docker exec -it iso sh
```

Inside the container, run:

```sh
echo "--- PROCESSES ---"; ps aux
echo "--- HOSTNAME ---"; hostname
echo "--- NETWORK ---"; ip addr
echo "--- MOUNTS ---"; mount | head
echo "--- FILESYSTEM ---"; ls /
echo "--- CGROUP ---"; cat /proc/1/cgroup
exit
```

What to notice:

- `ps aux` shows a very short process list. Your `sleep` process is **PID 1**
  inside this container.
- `hostname` is the container's own hostname, not the host's.
- `ip addr` shows the container's network interface and IP (Internet Protocol), not the host's
  interfaces.
- `mount` and `ls /` show the Alpine root filesystem from the image, not your
  host's root filesystem.
- The process sees only its own process tree, network, mounts, hostname, and
  IPC (inter-process communication) namespace.

## Step 3 — Look from the outside

Back in Ubuntu, the host:

```bash
echo "--- CONTAINER PROCESSES ---"; docker top iso
echo "--- HOST PID ---"; docker inspect -f '{{.State.Pid}}' iso
echo "--- HOST VIEW ---"; ps -ef | grep "sleep 3600"
echo "--- NAMESPACES ---"; sudo lsns -p "$(docker inspect -f '{{.State.Pid}}' iso)"
echo "--- CGROUP ---"; cat "/proc/$(docker inspect -f '{{.State.Pid}}' iso)/cgroup"
echo "--- USAGE ---"; docker stats --no-stream iso
```

What to notice:

- The host sees the same `sleep 3600` process with a **different PID**. PID 1
  inside the namespace is not PID 1 on the host.
- `lsns` lists the namespaces attached to that process: mount, PID, network,
  UTS (UNIX Time-sharing System), IPC, and usually user and cgroup.
- `/proc/<pid>/cgroup` shows the cgroup that contains the process. `docker
  stats` reads the same kernel accounting.
- The container is not a virtual machine: it is a process on the host, with a
  different view of the system.

> `lsns` comes from Ubuntu's `util-linux` package, which is installed by
> default. It needs `sudo` here because the container process belongs to root.

## Optional — add a limit

Start a second container with a memory and CPU limit, then watch the same
kernel accounting:

```bash
docker run -d --name limited --memory 128m --cpus 0.5 alpine:3.20 sleep 3600
echo "--- LIMITED USAGE ---"; docker stats --no-stream limited
```

The `MEM USAGE / LIMIT` column should show roughly 128 MiB.

## Cleanup

```bash
docker rm -f iso limited
```

## Checkpoint

- [ ] You found PID 1 inside the container and a different host PID outside.
- [ ] `lsns` showed multiple namespaces for the container process.
- [ ] The container's root filesystem was Alpine's, not the host's.
- [ ] `docker stats` showed the container's resource accounting.

## Why this matters for Kubernetes

Kubernetes does not replace these primitives. A Pod is a group of containers
that share some namespaces (network and IPC by default) while keeping others
separate (PID, mount, and user, depending on configuration). The kernel
features you just inspected are the same ones every Pod uses.
