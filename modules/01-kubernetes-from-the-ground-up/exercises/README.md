# Module 1 Exercises: Build a kind Cluster and Use It

Hands-on labs for **Module 1 — Kubernetes, From the Ground Up**. The labs build a
real three-node Kubernetes cluster with **kind** (Kubernetes IN Docker), then use
it for the rest of the module.

Each exercise matches an **exercise break** in the deck. Run them in class with
the instructor, or work through them on your own.

## Prerequisites

- Ubuntu 24.04 or 26.04 on WSL 2, with systemd. See
  [Module 0, exercise 00](../../00-containers-with-docker/exercises/00-set-up-wsl-ubuntu.md).
- Docker Engine installed inside Ubuntu, usable without `sudo`. See
  [Module 0, exercise 01](../../00-containers-with-docker/exercises/01-install-docker-ubuntu.md).
- About 4 GB of RAM available to WSL and 10 GB of free disk. Check with
  `free -h` and `df -h ~`.
- Internet access for the kind node image and application images.
- The course repository in your Linux home directory, not under `/mnt/c`.

Run every command in the **Ubuntu** terminal unless a step says PowerShell. Keep
an Ubuntu terminal open while the cluster exists: WSL can stop an idle
distribution, which stops the cluster.

## Install kind and kubectl

Install the Linux versions inside Ubuntu. Windows versions of these tools use a
different kubeconfig and will not see the cluster by default.

First, pick the right build for your processor (`amd64` for most PCs, `arm64`
for Windows on Arm):

```bash
ARCH="$(dpkg --print-architecture)"
echo "$ARCH"
cd /tmp
```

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

Install kind from its release binary. This course uses kind **v0.33.0**:

```bash
KIND_VERSION="v0.33.0"
curl -fLo kind \
    "https://kind.sigs.k8s.io/dl/${KIND_VERSION}/kind-linux-${ARCH}"
sudo install -m 0755 kind /usr/local/bin/kind
rm -f kubectl kubectl.sha256 kind
```

### Verify everything

```bash
hash -r
type kubectl kind
docker info --format '{{.OperatingSystem}}'
kind version
kubectl version --client
```

All of these must succeed, and `docker info` must print your Ubuntu release. No
tool path should start with `/mnt/c/`.

## Exercise index

| Exercise | Break | Time | What you do |
| --- | --- | --- | --- |
| [01 — Build a kind cluster](01-build-a-kind-cluster.md) | 01 | 15 min | Create a three-node cluster, verify nodes, and keep it for the rest of the module. |
| [02 — Tour the API](02-tour-the-api.md) | 02 | 12 min | Discover API resources, apply a Pod manifest, and inspect the result. |
| [03 — Inspect the cluster](03-inspect-the-cluster.md) | 03 | 12 min | See kind nodes as Docker containers and control-plane Pods through `kubectl` and `crictl`. |
| [04 — Deploy and expose](04-deploy-and-expose.md) | 04 | 15 min | Apply a ConfigMap, Deployment, and Service; scale, roll out, and roll back. |
| [05 — Break and fix](05-break-and-fix.md) | 05 | 15 min | Debug Pending, ImagePullBackOff, and CrashLoopBackOff Pods. |

## Files in this folder

```text
exercises/
├── kind-config.yaml          # one control plane + two workers
├── manifests/
│   ├── pod.yaml              # namespace + simple Pod
│   ├── app.yaml              # ConfigMap + Deployment + Service
│   ├── pending-pod.yaml      # requests that no node can satisfy
│   ├── broken-pod.yaml       # image that does not exist
│   └── crash-pod.yaml        # container that exits immediately
└── ...
```

## How to use an exercise

1. Read the goal and prerequisites.
2. Run each command in order. Read what it does before running it.
3. Stop at the **Checkpoint** and confirm the expected result.
4. Keep the kind cluster running until exercise 05 is finished.
5. At the end, delete the cluster:

```bash
kind delete cluster --name course
```

## Troubleshooting basics

**`Cannot connect to the Docker daemon`** — start Docker with
`sudo systemctl start docker` and retry. kind creates Docker containers, so
Docker must be running.

**The cluster disappeared after closing Ubuntu or restarting Windows** — see
[exercise 01](01-build-a-kind-cluster.md#troubleshooting).

**`kind: command not found`** — the binary is not on `PATH`. Move it to
`/usr/local/bin` or add its directory to `PATH`.

**Nodes stay `NotReady` right after creation** — this is normal for the first
few seconds while the CNI starts. Wait and run `kubectl get nodes` again.

**`kubectl` talks to the wrong cluster** — check the context:

```bash
kubectl config current-context
# kind-course
```

Switch back with:

```bash
kubectl config use-context kind-course
```
