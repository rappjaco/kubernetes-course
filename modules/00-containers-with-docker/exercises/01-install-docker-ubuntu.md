# Exercise 01 — Install Docker Engine on Ubuntu

**Demo break:** 01 · **Time:** 10 minutes

## Goal

Install Docker Engine from Docker's official repository inside Ubuntu on WSL 2,
start the daemon, and verify the install with `hello-world`. Then confirm the
Compose plugin is available.

## Prerequisites

You completed [exercise 00](00-set-up-wsl-ubuntu.md): Ubuntu 24.04 or 26.04 runs
on WSL 2, and PID 1 is `systemd`. Run every command in the **Ubuntu** terminal
unless the step says PowerShell.

> **Read before you run:** these commands use `sudo`. Read each line before
> pasting it. Do not pipe an unknown script from the internet into a root
> shell. Docker's official repository is the recommended path.

## Step 0 — Check for an existing Docker

```bash
echo "--- DOCKER PATHS ---"; type -a docker
echo "--- DOCKER FILE ---"; ls -l /usr/bin/docker
```

| Result | Meaning | What to do |
| --- | --- | --- |
| Both commands report that nothing was found | Docker is not installed | Continue to step 1 |
| A path under `/mnt/c/` or `/mnt/wsl/` | Docker Desktop for Windows | Read the next section |
| `/usr/bin/docker` is a regular file | Docker is installed in Ubuntu | Run the check below |

If Docker is already installed in Ubuntu:

```bash
echo "--- DOCKER OS ---"; docker info --format '{{.OperatingSystem}}'
echo "--- COMPOSE ---"; docker compose version
echo "--- HELLO WORLD ---"; docker run --rm hello-world
```

If the first command prints your Ubuntu release and the others succeed, skip to
exercise 02. If it prints `Docker Desktop`, read the next section.

### If you have Docker Desktop

This course runs Docker Engine **inside Ubuntu**. Docker Desktop runs its daemon
in a separate environment, so exercise 02 cannot show you the container's
processes from Ubuntu. Docker also advises against using both in one
distribution.

You do not have to uninstall Docker Desktop. Disconnect it from Ubuntu:

1. In Docker Desktop, open **Settings > WSL Integration**.
2. Turn off integration for your Ubuntu distribution. If it is your default
   distribution, also turn off integration with the default distribution.
3. Select **Apply**, then quit Docker Desktop while you do the labs.
4. Close Ubuntu, run `wsl --terminate Ubuntu-26.04` in PowerShell (use your
   distribution's name), and reopen Ubuntu.

A `docker` path under `/mnt/c/` may still be listed, because Ubuntu can see
Windows programs. That is fine: after step 2, `/usr/bin/docker` comes first.

## Step 1 — Add Docker's repository

```bash
# Remove Ubuntu packages that conflict with Docker CE.
for pkg in docker.io docker-compose docker-compose-v2 docker-doc \
           docker-buildx podman-docker containerd runc; do
    sudo apt remove -y "$pkg" 2>/dev/null || true
done

sudo apt update
sudo apt install -y ca-certificates curl

# Add Docker's official GPG key.
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg \
    -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc

# Add Docker's apt repository for this Ubuntu release.
. /etc/os-release
sudo tee /etc/apt/sources.list.d/docker.sources > /dev/null <<EOF
Types: deb
URIs: https://download.docker.com/linux/ubuntu
Suites: ${UBUNTU_CODENAME:-$VERSION_CODENAME}
Components: stable
Architectures: $(dpkg --print-architecture)
Signed-By: /etc/apt/keyrings/docker.asc
EOF

echo "--- APT SOURCE ---"; cat /etc/apt/sources.list.d/docker.sources
```

`Suites` should be `resolute` on Ubuntu 26.04 or `noble` on Ubuntu 24.04.

## Step 2 — Install and start Docker Engine

```bash
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io \
    docker-buildx-plugin docker-compose-plugin

sudo systemctl enable --now docker
hash -r
echo "--- DOCKER PATH ---"; type docker
```

`type docker` should print `/usr/bin/docker`. `hash -r` makes the shell forget
any older location.

`enable` starts Docker whenever Ubuntu starts. It does not start Ubuntu when
Windows boots: open an Ubuntu terminal first.

## Step 3 — Verify the installation

Use `sudo` until you finish step 4:

```bash
echo "--- VERSION ---"; sudo docker version
echo "--- INFO ---"; sudo docker info
echo "--- HELLO WORLD ---"; sudo docker run --rm hello-world
echo "--- COMPOSE ---"; sudo docker compose version
```

You should see:

- `docker version` prints both a **Client** and a **Server** section.
- `docker info` shows your Ubuntu release as the operating system and a
  `microsoft-standard-WSL2` kernel.
- `hello-world` prints `Hello from Docker!` and exits 0.
- `docker compose version` prints a version.

## Step 4 — Run Docker without sudo

The remaining labs, including kind in Module 1, run `docker` without `sudo`.
Docker's daemon listens on a root-owned Unix socket. Adding your user to the
`docker` group lets you use it.

> **Security warning:** members of the `docker` group can start a container
> that mounts the host filesystem, which is effectively root access to Ubuntu.
> Only add accounts you trust with `sudo`. For a stricter setup, use rootless
> Docker.

Run these three blocks one at a time, and wait for each to finish.

Install `util-linux-extra`, which provides `newgrp` (some Ubuntu installs do not
include it), and add your user to the group:

```bash
sudo apt install -y util-linux-extra
sudo usermod -aG docker "$USER"
```

Start a shell that has the new group:

```bash
newgrp docker
```

Check that Docker works without `sudo`:

```bash
echo "--- HELLO WORLD ---"; docker run --rm hello-world
```

`newgrp` changes only the current shell. To apply the group everywhere, close
your Ubuntu terminals, run this in **PowerShell**, and reopen Ubuntu:

```powershell
wsl --terminate Ubuntu-26.04
```

## Troubleshooting

**`permission denied while trying to connect to the Docker daemon socket`**

Your shell does not have the new group membership yet. Run `newgrp docker`, or
restart Ubuntu as shown in step 4.

**`Cannot connect to the Docker daemon`**

```bash
echo "--- SERVICE STATUS ---"; sudo systemctl status docker
sudo systemctl start docker
echo "--- SERVICE LOGS ---"; sudo journalctl -u docker -b
```

**`System has not been booted with systemd as init system`**

systemd is off in this distribution. Follow the systemd fix in
[exercise 00](00-set-up-wsl-ubuntu.md#troubleshooting).

**`docker` still runs the Docker Desktop version**

Run `hash -r`, then `type -a docker`. `/usr/bin/docker` must come first and must
not be a link into `/mnt/wsl/`. If it is a link, turn off WSL integration as
described in step 0. Then check which daemon you are using:

```bash
echo "--- DOCKER CONTEXTS ---"; docker context ls
echo "--- DOCKER HOST OS ---"; docker info --format '{{.OperatingSystem}}'
```

**`error getting credentials`, mentioning `docker-credential-desktop.exe`**

Docker Desktop left a setting in Ubuntu's Docker config. Open
`~/.docker/config.json` with `nano` and remove the `credsStore` entry.

## Checkpoint

- [ ] `docker version` shows a Client and a Server.
- [ ] `docker info` reports Ubuntu, not Docker Desktop.
- [ ] `docker run --rm hello-world` works without `sudo`.
- [ ] `docker compose version` works.

Keep Docker installed. You need it for the rest of the course.
