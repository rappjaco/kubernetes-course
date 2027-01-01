# Exercise 05 — Break and fix

**Exercise break:** 05 · **Time:** 15 minutes

## Goal

Create three common failure modes and use the Kubernetes debugging tools to
identify each cause:

- a Pod stuck in **Pending**
- a Pod stuck in **ImagePullBackOff**
- a Pod stuck in **CrashLoopBackOff**

Run the commands in the Ubuntu terminal, from the module directory:

```bash
cd ~/kubernetes-course/modules/01-kubernetes-from-the-ground-up
```

## Step 0 — Make sure the namespace exists

```bash
kubectl get namespace demo >/dev/null 2>&1 || kubectl create namespace demo
```

## Step 1 — Pending: the scheduler cannot place it

```bash
kubectl apply -f exercises/manifests/pending-pod.yaml
echo "--- POD STATUS ---"; kubectl get pod -n demo pending-demo
echo "--- DESCRIBE ---"; kubectl describe pod -n demo pending-demo
```

The Pod stays `Pending`. In the `Events` section, look for a
`FailedScheduling` message like:

```text
0/3 nodes are available: 3 Insufficient cpu, 3 Insufficient memory.
```

The requests are intentionally larger than any node in the cluster. The
scheduler refuses to place the Pod rather than overcommit.

Diagnose, then delete it:

```bash
kubectl delete pod -n demo pending-demo
```

## Step 2 — ImagePullBackOff: the kubelet cannot get the image

```bash
kubectl apply -f exercises/manifests/broken-pod.yaml
echo "--- POD STATUS ---"; kubectl get pod -n demo broken-demo
echo "--- DESCRIBE ---"; kubectl describe pod -n demo broken-demo
```

The Pod moves from `ErrImagePull` to `ImagePullBackOff`. The events show:

```text
Failed to pull image "nginx:does-not-exist"
```

This is a kubelet/image problem, not a scheduler problem. The node was chosen;
the image reference or registry credentials are wrong.

Delete it:

```bash
kubectl delete pod -n demo broken-demo
```

## Step 3 — CrashLoopBackOff: the process exits

```bash
kubectl apply -f exercises/manifests/crash-pod.yaml
echo "--- POD STATUS ---"; kubectl get pod -n demo crash-demo
echo "--- LOGS ---"; kubectl logs -n demo crash-demo
echo "--- DESCRIBE ---"; kubectl describe pod -n demo crash-demo
```

The container prints `crashing` and exits with status 1. The kubelet restarts it
with exponential backoff, which is why the status becomes
`CrashLoopBackOff`. The logs are the program's own output; the events show
`Back-off restarting failed container`.

Delete it:

```bash
kubectl delete pod -n demo crash-demo
```

## Step 4 — Read the timeline

```bash
echo "--- EVENTS ---"; kubectl get events -n demo --sort-by=.lastTimestamp
```

Events are namespaced, timestamped, and often the fastest explanation of what
the control plane and kubelet tried.

## The debugging map

| Symptom | Stage | First command | What to look for |
| --- | --- | --- | --- |
| `Pending` | Scheduler | `kubectl describe pod` | `FailedScheduling`, insufficient resources, taints, affinity |
| `ImagePullBackOff` | Kubelet / image | `kubectl describe pod` | `Failed to pull image`, bad tag, registry auth |
| `CrashLoopBackOff` | Container / runtime | `kubectl logs` | application error, exit code, missing config |
| `Running` but not ready | Probes / app | `kubectl describe pod` | readiness probe failures |
| Service has no endpoints | Selector / Pods | `kubectl get endpoints` | label mismatch, Pods not Ready |

## Checkpoint

- [ ] You saw a Pod stay `Pending` with a `FailedScheduling` event.
- [ ] You saw `ErrImagePull` / `ImagePullBackOff`.
- [ ] You read `crashing` from the crash Pod's logs.
- [ ] You can map each symptom to its stage.

## Final cleanup

After all five exercises, delete the kind cluster:

```bash
kind delete cluster --name course
```

That removes the node containers and the kubeconfig context. The kind node
image stays cached, so a later cluster is faster.
