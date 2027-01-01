# Module 0 Exercises: Containers with Docker

Hands-on labs for **Module 0 — Containers with Docker**. Each exercise matches a
demo break in the deck. Run them in class with the instructor, or work through
them on your own.

Every lab runs in **Ubuntu on WSL 2 (Windows Subsystem for Linux)**, on a Windows 11 or Windows 10 (version
2004 or later) machine. Exercise 00 installs it. You need administrator rights
on Windows, internet access, and about 10 GB (gigabytes) of free disk space. The labs use
Docker Engine inside Ubuntu, not Docker Desktop.

## Before you start

- Open an **Ubuntu** terminal. Only exercise 00 and a few WSL management steps
  use PowerShell, and those blocks say so.
- Work in your Linux home directory (`/home/you`), not under `/mnt/c`.
- Keep an Ubuntu terminal open while containers run. WSL can stop an idle
  distribution, which stops Docker too.
- You will use `sudo` for installation and for Docker commands until you add
  your user to the `docker` group.
- **Security note:** membership in the `docker` group is effectively
  root-equivalent on the host, because a member can start a container that
  mounts the host filesystem. Only add trusted accounts. For a stricter setup,
  look at rootless Docker.
- Commands in this module are safe to run on a personal machine. Do not run the cleanup commands on a shared host without reading them
  first.

## Exercise index

| Exercise | Demo break | Time | What you do |
| --- | --- | --- | --- |
| [00 — Set up WSL 2 and Ubuntu](00-set-up-wsl-ubuntu.md) | 00 | 15 min | Install Ubuntu on WSL 2, verify systemd, and learn how files and `localhost` cross between Windows and Linux. |
| [01 — Install Docker Engine](01-install-docker-ubuntu.md) | 01 | 10 min | Install Docker from the official repository in Ubuntu; verify with `hello-world`. |
| [02 — See the isolation](02-see-isolation.md) | 02 | 8 min | Inspect namespaces, cgroups, and the root filesystem from inside and outside a container. |
| [03 — Build an image](03-build-an-image.md) | 03 | 8 min | Write a Dockerfile, build a static-site image, run it, and inspect its layers. |
| [04 — Ports, logs, volumes](04-ports-logs-volumes.md) | 04 | 8 min | Publish a port, read logs, enter a container, and persist data in a volume. |
| [05 — Compose and cleanup](05-compose-and-cleanup.md) | 05 | 8 min | Run a two-service Compose stack, then clean up safely. |

## How to use an exercise

1. Read the goal and prerequisites.
2. Run each command in order. Do not copy blindly: read what it does.
3. Stop at the **Checkpoint** and confirm the expected output.
4. Run the **Cleanup** section before moving on.
5. If something fails, check the troubleshooting section in the exercise.

## If Docker is already installed

In Ubuntu, run:

```bash
echo "--- DOCKER OS ---"; docker info --format '{{.OperatingSystem}}'
echo "--- COMPOSE ---"; docker compose version
echo "--- HELLO WORLD ---"; docker run --rm hello-world
```

If the first command prints your Ubuntu release and the others succeed, skip
exercise 01 and start at exercise 02. If it prints `Docker Desktop`, follow
step 0 of exercise 01.

## After the module

You should be able to:

- explain how WSL 2 provides the Linux kernel that containers need on Windows;
- explain what a container is in terms of Linux namespaces, cgroups, and a root
  filesystem;
- pull, run, inspect, build, and remove containers and images;
- publish a port, read logs, enter a container, and persist data in a volume;
- read a Compose file and bring a small stack up and down.

Module 1 — *Kubernetes, From the Ground Up* — starts from there.
