# Exercise 03 — Inspect the cluster

**Exercise break:** 03 · **Time:** 12 minutes

## Goal

Look at the same cluster from three layers: Docker sees the kind node
containers, `kubectl` sees the API objects, and `crictl` sees the containers
inside a node.

Run the commands in the Ubuntu terminal, from the module directory:

```bash
cd ~/kubernetes-course/modules/01-kubernetes-from-the-ground-up
```

## Step 1 — See the nodes as Docker containers

```bash
echo "--- NODE CONTAINERS ---"; docker ps --filter name=course
echo "--- NODES ---"; kubectl get nodes -o wide
```

The Docker containers are the nodes. The Kubernetes node names are the container
names: `course-control-plane`, `course-worker`, and `course-worker2`.

## Step 2 — Inspect the control-plane Pods

```bash
echo "--- SYSTEM PODS ---"; kubectl get pods -n kube-system -o wide
```

You should see:

- `etcd-course-control-plane`
- `kube-apiserver-course-control-plane`
- `kube-scheduler-course-control-plane`
- `kube-controller-manager-course-control-plane`
- CoreDNS, the kindnet CNI, and kube-proxy

Read the API server log:

```bash
echo "--- API SERVER LOGS ---"; kubectl logs -n kube-system \
    kube-apiserver-course-control-plane --tail=20
```

If the Pod name is different, find it:

```bash
echo "--- API SERVER POD ---"; kubectl get pods -n kube-system | grep apiserver
```

## Step 3 — Look through CRI

`crictl` talks to containerd inside a node. The kind node image already has it:

```bash
echo "--- CONTROL PLANE CONTAINERS ---"; docker exec -it course-control-plane crictl ps
echo "--- WORKER CONTAINERS ---"; docker exec -it course-worker crictl ps
```

Compare what you see with `kubectl get pods -A`. `kubectl` is the API view;
`crictl` is the node's container-runtime view.

## Step 4 — Inspect a worker

```bash
echo "--- WORKER DETAILS ---"; kubectl describe node course-worker
```

Find:

- `Capacity` and `Allocatable`
- the `Pods` table, which lists the Pods scheduled on that node
- the node conditions (`Ready`, `MemoryPressure`, etc.)

## Step 5 — See where the Pods live

```bash
echo "--- ALL PODS ---"; kubectl get pods -A -o wide
```

The `NODE` column is the scheduler's decision. The `IP` column is the Pod's
address in the cluster network.

## Checkpoint

- [ ] `docker ps` showed the three node containers.
- [ ] `kubectl get pods -n kube-system` showed the control-plane Pods.
- [ ] `crictl ps` inside a node showed containers.
- [ ] `kubectl describe node course-worker` showed capacity and scheduled Pods.

## Why this matters

A kind node is a Docker container running a full node userland: kubelet,
containerd, kube-proxy, and the node's Kubernetes components. The control-plane
components run as static Pods on the control-plane node. This is the concrete
version of the architecture diagram in the deck.
