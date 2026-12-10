# Exercise 01 — Install Docker Engine on Linux

**Demo break:** 01 · **Time:** 10 minutes

## Goal

Install Docker Engine from Docker's official repository, start the daemon, and
verify the install with `hello-world`. Then confirm the Compose plugin is
available.

Choose the section for your distribution. You only need one.

> **Read before you run:** these commands use `sudo`. Read each line before
> pasting it. Do not pipe an unknown script from the internet into a root
> shell. Docker's official repository is the recommended path.

## Step 0 — Is Docker already installed?

```bash
docker version
docker compose version
docker run --rm hello-world
```

If the client and server both report versions, the Compose plugin works, and
`hello-world` succeeds, skip to exercise 02.

## Ubuntu / Debian

Docker's docs use the newer deb822 `.sources` format. The variables below read
your distribution ID (`ubuntu` or `debian`) and release codename from
`/etc/os-release`.

```bash
# Optional: remove distro packages that conflict with Docker CE.
for pkg in docker.io docker-compose docker-compose-v2 docker-doc \
           docker-buildx podman-docker containerd runc; do
    sudo apt remove -y "$pkg" 2>/dev/null || true
done

sudo apt update
sudo apt install -y ca-certificates curl

# Add Docker's official GPG key.
sudo install -m 0755 -d /etc/apt/keyrings
. /etc/os-release
distro="$ID"
codename="${UBUNTU_CODENAME:-$VERSION_CODENAME}"
sudo curl -fsSL "https://download.docker.com/linux/${distro}/gpg" \
    -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc

# Add Docker's apt repository.
sudo tee /etc/apt/sources.list.d/docker.sources > /dev/null <<EOF
Types: deb
URIs: https://download.docker.com/linux/${distro}
Suites: ${codename}
Components: stable
Architectures: $(dpkg --print-architecture)
Signed-By: /etc/apt/keyrings/docker.asc
EOF

sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io \
    docker-buildx-plugin docker-compose-plugin

sudo systemctl enable --now docker
```

**Notes**

- On a derivative such as Linux Mint, use the instructions for the Ubuntu or
  Debian release it is based on. Docker does not publish a repository for every
  derivative.
- On Debian testing or a derivative such as Kali, set `codename` to the base
  Debian release codename (for example `trixie`) instead of relying on
  `$VERSION_CODENAME`.

## Fedora

Fedora 41 and later use DNF5. The repository command is
`dnf config-manager addrepo --from-repofile=...`; older `--add-repo` examples
fail on DNF5.

```bash
# Optional: remove conflicting packages.
sudo dnf remove -y docker docker-client docker-client-latest docker-common \
    docker-latest docker-latest-logrotate docker-logrotate docker-selinux \
    docker-engine-selinux docker-engine moby-engine podman-docker

# On Fedora 41+ DNF5, config-manager comes from dnf5-plugins.
sudo dnf install -y dnf5-plugins
sudo dnf config-manager addrepo \
    --from-repofile=https://download.docker.com/linux/fedora/docker-ce.repo

sudo dnf install -y docker-ce docker-ce-cli containerd.io \
    docker-buildx-plugin docker-compose-plugin

sudo systemctl enable --now docker
```

If you are on a Fedora release that still uses DNF4, skip the `dnf5-plugins`
and `addrepo` lines above and use:

```bash
sudo dnf install -y dnf-plugins-core
sudo dnf config-manager --add-repo \
    https://download.docker.com/linux/fedora/docker-ce.repo
```

Accept Docker's GPG key only if the fingerprint matches:

```text
060A 61C5 1B55 8A7F 742B 77AA C52F EB6B 621E 9F35
```

## RHEL / CentOS / Rocky / AlmaLinux

Docker publishes the RHEL-family packages through its CentOS repository.
`dnf-plugins-core` provides `config-manager` on RHEL 8 and 9.

```bash
sudo dnf install -y dnf-plugins-core
sudo dnf config-manager --add-repo \
    https://download.docker.com/linux/centos/docker-ce.repo

# podman-docker can conflict with Docker's `docker` command.
sudo dnf remove -y podman-docker 2>/dev/null || true

sudo dnf install -y docker-ce docker-ce-cli containerd.io \
    docker-buildx-plugin docker-compose-plugin

sudo systemctl enable --now docker
```

## Arch Linux

Docker is in Arch's official repositories. Do not add Docker's Ubuntu or Fedora
repository on Arch.

```bash
sudo pacman -Syu
sudo pacman -S --needed docker docker-compose docker-buildx
sudo systemctl enable --now docker.service
```

On Arch, the `docker-compose` package provides the Compose v2 plugin, so the
command is still `docker compose`.

## Verify the installation

Use `sudo` until you configure non-root access:

```bash
sudo docker version
sudo docker info
sudo docker run --rm hello-world
sudo docker compose version
```

You should see:

- `docker version` prints both a **Client** and a **Server** section.
- `docker info` includes the storage driver and cgroup version.
- `hello-world` prints `Hello from Docker!` and exits 0.
- `docker compose version` prints a Compose v2 version.

## Optional — run Docker without sudo

Docker's daemon listens on a root-owned Unix socket. Adding your user to the
`docker` group lets you talk to it without `sudo`.

```bash
sudo usermod -aG docker "$USER"
newgrp docker
docker run --rm hello-world
```

Log out and back in for the group change to apply in every shell, or use
`newgrp docker` for the current one.

> **Security warning:** members of the `docker` group can start a container
> that mounts the host filesystem, which is effectively root access. Only add
> accounts you trust with `sudo`. For a stricter setup, use rootless Docker.

## Troubleshooting

**`permission denied while trying to connect to the Docker daemon socket`**

Your shell does not have the new group membership yet. Run `newgrp docker`,
log out and back in, or keep using `sudo`.

**`Cannot connect to the Docker daemon`**

```bash
sudo systemctl status docker
sudo systemctl start docker
sudo journalctl -u docker -b
```

**Fedora: `failed to find iptables`**

```bash
sudo alternatives --set iptables /usr/bin/iptables-nft
sudo systemctl restart docker
```

**Ports are reachable from outside the machine**

Docker publishes ports through its own forwarding rules, which can bypass
`ufw` or `firewalld`. For local-only demos, bind to localhost explicitly:
`-p 127.0.0.1:8080:80`. Do not expose services you did not intend to expose.

## Checkpoint

- [ ] `docker version` shows a Client and a Server.
- [ ] `docker info` succeeds.
- [ ] `docker run --rm hello-world` prints the success message.
- [ ] `docker compose version` works.

Keep Docker installed. You need it for the rest of the module.
