# Exercise 00 — Set up kind and kubectl

**Exercise break:** 00 · **Time:** 10 minutes

## Goal

Install `kubectl` and kind inside Ubuntu, and confirm that both work alongside
Docker Engine.

## Prerequisites

You completed Module 0, [exercise 00](../../00-containers-with-docker/exercises/00-set-up-wsl-ubuntu.md)
and [exercise 01](../../00-containers-with-docker/exercises/01-install-docker-ubuntu.md):
Ubuntu runs on WSL 2, and `docker` works without `sudo`.

Install the Linux versions inside Ubuntu. Windows versions of these tools use a
different kubeconfig and will not see the cluster by default.

## Step 1 — Pick your build

Pick the right build for your processor (`amd64` for most PCs, `arm64`
for Windows on Arm):

```bash
ARCH="$(dpkg --print-architecture)"
echo "$ARCH"
cd /tmp
```

## Step 2 — Install kubectl

Install `kubectl` from the official Kubernetes release:

```bash
KUBECTL_VERSION="$(curl -fsSL https://dl.k8s.io/release/stable.txt)"
curl -fLO "https://dl.k8s.io/release/${KUBECTL_VERSION}/bin/linux/${ARCH}/kubectl"
curl -fLO "https://dl.k8s.io/release/${KUBECTL_VERSION}/bin/linux/${ARCH}/kubectl.sha256"
echo "$(cat kubectl.sha256)  kubectl" | sha256sum --check
sudo install -m 0755 kubectl /usr/local/bin/kubectl
```

The checksum line must print `kubectl: OK`. If it does not, stop and download
the file again.

## Step 3 — Install kind

Install kind from its release binary. This course uses kind **v0.33.0**:

```bash
KIND_VERSION="v0.33.0"
curl -fLo kind \
    "https://kind.sigs.k8s.io/dl/${KIND_VERSION}/kind-linux-${ARCH}"
sudo install -m 0755 kind /usr/local/bin/kind
rm -f kubectl kubectl.sha256 kind
```

## Step 4 — Verify everything

```bash
hash -r
type kubectl kind
docker info --format '{{.OperatingSystem}}'
kind version
kubectl version --client
```

All of these must succeed, and `docker info` must print your Ubuntu release. No
tool path should start with `/mnt/c/`.

## Checkpoint

- [ ] `kubectl: OK` appeared when you checked the download.
- [ ] `kind version` and `kubectl version --client` work.
- [ ] `docker info` reports your Ubuntu release.
- [ ] No tool path starts with `/mnt/c/`.

Next: [exercise 01](01-build-a-kind-cluster.md) builds the cluster.
