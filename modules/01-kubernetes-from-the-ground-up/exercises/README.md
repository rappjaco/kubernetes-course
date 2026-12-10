# Module 1 Exercises: Build a kind Cluster and Use It

Hands-on labs for **Module 1 — Kubernetes, From the Ground Up**. The labs build a
real three-node Kubernetes cluster with **kind** (Kubernetes IN Docker), then use
it for the rest of the module.

Each exercise matches an **exercise break** in the deck. Run them in class with
the instructor, or work through them on your own.

## Prerequisites

- Docker Engine or Docker Desktop, installed and running. Module 0, exercise 01
  covers the Linux install.
- `kubectl` and `kind` on your `PATH`.
- About 4 GB of RAM available to Docker and 10 GB of free disk.
- Internet access for the kind node image and application images.

These labs run on Linux, macOS, or Windows with WSL2. On macOS and Windows,
Docker Desktop must be running before `kind create cluster`.

## Install kind and kubectl

Use the section for your platform. You only need one.

### Arch Linux

Both tools are in the official repositories:

```bash
sudo pacman -Syu
sudo pacman -S kind kubectl
```

### Ubuntu / Debian / Fedora (binary install)

Install `kubectl` from the official Kubernetes release:

```bash
KUBECTL_VERSION="$(curl -L -s https://dl.k8s.io/release/stable.txt)"
curl -LO "https://dl.k8s.io/release/${KUBECTL_VERSION}/bin/linux/amd64/kubectl"
chmod +x kubectl
sudo mv kubectl /usr/local/bin/kubectl
kubectl version --client
```

On arm64, replace `amd64` with `arm64` in the URL.

Install kind from its release binary. This course uses kind **v0.33.0**; if a
newer release is current, use its version in the URL:

```bash
KIND_VERSION="v0.33.0"
curl -Lo ./kind \
    "https://kind.sigs.k8s.io/dl/${KIND_VERSION}/kind-linux-amd64"
chmod +x ./kind
sudo mv ./kind /usr/local/bin/kind
kind version
```

On arm64, replace `kind-linux-amd64` with `kind-linux-arm64`.

### macOS

```bash
brew install kind kubectl
```

### Windows

Use WSL2 and follow the Linux instructions inside the WSL2 distribution. Docker
Desktop must be running with the WSL2 backend.

### Verify everything

```bash
docker info --format '{{.ServerVersion}}'
kind version
kubectl version --client
```

All three must succeed before you continue. If `docker info` fails, start
Docker.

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

**`Cannot connect to the Docker daemon`** — start Docker and retry. kind creates
Docker containers, so Docker must be running.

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
