# Exercise 00 — Set up kubectl, kind, and k9s

**Exercise break:** 00 · **Time:** 10 minutes

## Goal

Install `kubectl`, kind, and k9s inside Ubuntu, and confirm that they work
alongside Docker Engine.

## Prerequisites

You completed Module 0, [exercise 00](../../00-containers-with-docker/exercises/00-set-up-wsl-ubuntu.md)
and [exercise 01](../../00-containers-with-docker/exercises/01-install-docker-ubuntu.md):
Ubuntu runs on WSL 2, and `docker` works without `sudo`.

Install the Linux versions inside Ubuntu. Windows versions of these tools use a
different kubeconfig and will not see the cluster by default.

## Step 1 — Pick your build

Pick the right build for your processor (`amd64` for most PCs (personal computers), `arm64`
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

## Step 4 — Install k9s

k9s is a terminal interface for browsing and managing a cluster. This course
uses k9s **v0.60.0**:

```bash
K9S_VERSION="v0.60.0"
K9S_URL="https://github.com/derailed/k9s/releases/download/${K9S_VERSION}"
curl -fLO "${K9S_URL}/k9s_Linux_${ARCH}.tar.gz"
curl -fLO "${K9S_URL}/checksums.sha256"
grep " k9s_Linux_${ARCH}.tar.gz$" checksums.sha256 | sha256sum --check
tar -xzf "k9s_Linux_${ARCH}.tar.gz" k9s
sudo install -m 0755 k9s /usr/local/bin/k9s
rm -f k9s "k9s_Linux_${ARCH}.tar.gz" checksums.sha256
```

The checksum line must end in `OK`. If it does not, stop and download the files
again.

## Step 5 — Verify everything

```bash
hash -r
echo "--- TOOL PATHS ---"; type kubectl kind k9s
echo "--- DOCKER ---"; docker info --format '{{.OperatingSystem}}'
echo "--- KIND ---"; kind version
echo "--- KUBECTL ---"; kubectl version --client
echo "--- K9S ---"; k9s version
```

All of these must succeed, and `docker info` must print your Ubuntu release. No
tool path should start with `/mnt/c/`.

## Checkpoint

- [ ] `kubectl: OK` appeared when you checked the download.
- [ ] `kind version`, `kubectl version --client`, and `k9s version` work.
- [ ] `docker info` reports your Ubuntu release.
- [ ] No tool path starts with `/mnt/c/`.

Next: [exercise 01](01-build-a-kind-cluster.md) builds the cluster. After that,
run `k9s --context kind-course` to browse it. Type `:q` and press `Enter` to
quit.
