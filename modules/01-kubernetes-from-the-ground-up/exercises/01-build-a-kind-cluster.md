# Exercise 01 — Build a kind cluster

**Exercise break:** 01 · **Time:** 15 minutes

## Goal

Create a real three-node Kubernetes cluster with kind, verify that the nodes are
Ready, and keep the cluster for the rest of the module.

kind stands for **Kubernetes IN Docker**. It runs each Kubernetes node as a
Docker container. Here those containers run in Ubuntu on WSL 2.

## Prerequisites

- Ubuntu runs on WSL 2, and Docker Engine is installed and running inside it.
- `kind` and `kubectl` are installed. See [exercise 00](00-set-up-kind.md).
- Run the commands in the Ubuntu terminal, from the module directory:

```bash
cd ~/kubernetes-course/modules/01-kubernetes-from-the-ground-up
```

## Step 1 — Verify the tools

```bash
echo "--- DOCKER ---"; docker info --format '{{.ServerVersion}}'
echo "--- KIND ---"; kind version
echo "--- KUBECTL ---"; kubectl version --client
```

All three must succeed. If `docker info` fails, start Docker with
`sudo systemctl start docker` and try again.

## Step 2 — Inspect the cluster config

```bash
echo "--- KIND CONFIG ---"; cat exercises/kind-config.yaml
```

The config asks for one control-plane node and two workers. kind creates one
Docker container per node. With the cluster name `course`, the node containers
will be:

- `course-control-plane`
- `course-worker`
- `course-worker2`

## Step 3 — Create the cluster

```bash
kind create cluster --name course \
    --config exercises/kind-config.yaml \
    --wait 120s
```

The first run downloads the kind node image, so it can take a few minutes.
Later clusters are much faster because the image is cached.

When it finishes, kind writes a `kind-course` context into your kubeconfig and
switches to it.

## Step 4 — Verify the cluster

```bash
echo "--- CONTEXT ---"; kubectl config current-context
echo "--- CLUSTER INFO ---"; kubectl cluster-info
echo "--- NODES ---"; kubectl get nodes -o wide
echo "--- SYSTEM PODS ---"; kubectl get pods -n kube-system
```

Expected:

- The context is `kind-course`.
- `kubectl get nodes` shows three nodes, all `Ready`.
- `kube-system` contains the control-plane Pods (`etcd`, `kube-apiserver`,
  `kube-scheduler`, `kube-controller-manager`), CoreDNS, the CNI, and
  kube-proxy.

Nodes may be `NotReady` for the first few seconds while the CNI starts. Wait and
run `kubectl get nodes` again.

## Step 5 — See the nodes as Docker containers

```bash
echo "--- NODE CONTAINERS ---"; docker ps --filter name=course
```

You should see three containers. That is the whole trick: a kind node is a
Docker container running kubelet and containerd, plus the Kubernetes components
for that node.

```bash
echo "--- CLUSTERS ---"; kind get clusters
```

The output should include `course`.

## Keep the cluster

Do **not** delete the cluster yet. Exercises 02–05 use it. Keep an Ubuntu
terminal open too, so WSL does not stop the distribution.

## Checkpoint

- [ ] `kind version` and `kubectl version --client` work.
- [ ] The context is `kind-course`.
- [ ] Three nodes are `Ready`.
- [ ] `docker ps --filter name=course` shows three node containers.

## Troubleshooting

**`Cannot connect to the Docker daemon`** — Docker is not running. Start it and
retry:

```bash
sudo systemctl start docker
```

**The cluster stopped after closing Ubuntu, `wsl --shutdown`, or a Windows
restart** — start the node containers again:

```bash
docker start course-control-plane course-worker course-worker2
echo "--- NODES ---"; kubectl get nodes
```

Allow a minute for the nodes to become `Ready`. If they do not, delete and
recreate the cluster.

**Pods crash with `too many open files`** — raise Ubuntu's inotify limits, then
recreate the cluster:

```bash
sudo tee /etc/sysctl.d/99-kind.conf > /dev/null <<'EOF'
fs.inotify.max_user_watches = 524288
fs.inotify.max_user_instances = 512
EOF
sudo sysctl --system
```

**Creation fails with `error adding pid ... to cgroups`** — update WSL from
PowerShell with `wsl --update`, then `wsl --shutdown`, and reopen Ubuntu. Inside
Ubuntu, `stat -fc %T /sys/fs/cgroup` should print `cgroup2fs`.

**Pods are evicted or the cluster is very slow** — check `free -h`. If WSL has
less than about 4 GB, raise its memory limit as shown in Module 0, exercise 00.

**`node(s) didn't reach Ready`** — check the control-plane Pods:

```bash
echo "--- SYSTEM PODS ---"; kubectl get pods -n kube-system
echo "--- CONTROL PLANE NODE ---"; kubectl describe node course-control-plane
```

**A cluster named `course` already exists** — delete it and recreate:

```bash
kind delete cluster --name course
```

**Wrong context after creating the cluster** — switch to it:

```bash
kubectl config use-context kind-course
```
