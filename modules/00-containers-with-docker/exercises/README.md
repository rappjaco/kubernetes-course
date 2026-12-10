# Module 0 Exercises: Containers with Docker

Hands-on labs for **Module 0 — Containers with Docker**. Each exercise matches a
demo break in the deck. Run them in class with the instructor, or work through
them on your own.

These labs target **Linux**. They assume a machine or VM with `sudo`, internet
access, and about 2 GB of free disk space. Docker Desktop on macOS or Windows
works for the later exercises, but the installation lab is Linux-specific.

## Before you start

- Open a terminal.
- You will use `sudo` for installation and for Docker commands until you add
  your user to the `docker` group.
- **Security note:** membership in the `docker` group is effectively
  root-equivalent on the host, because a member can start a container that
  mounts the host filesystem. Only add trusted accounts. For a stricter setup,
  look at rootless Docker.
- Commands in this module are safe to run on a personal machine or disposable
  VM. Do not run the cleanup commands on a shared host without reading them
  first.

## Exercise index

| Exercise | Demo break | Time | What you do |
| --- | --- | --- | --- |
| [01 — Install Docker Engine](01-install-docker-linux.md) | 01 | 10 min | Install Docker from the official repository on Ubuntu/Debian, Fedora, or Arch; verify with `hello-world`. |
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

Run:

```bash
docker version
docker compose version
docker run --rm hello-world
```

If all three succeed, skip exercise 01 and start at exercise 02.

## After the module

You should be able to:

- explain what a container is in terms of Linux namespaces, cgroups, and a root
  filesystem;
- pull, run, inspect, build, and remove containers and images;
- publish a port, read logs, enter a container, and persist data in a volume;
- read a Compose file and bring a small stack up and down.

Module 1 — *Kubernetes, From the Ground Up* — starts from there.
