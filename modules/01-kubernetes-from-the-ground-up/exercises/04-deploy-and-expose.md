# Exercise 04 — Deploy, expose, and roll out

**Exercise break:** 04 · **Time:** 15 minutes

## Goal

Apply a ConfigMap, Deployment, and Service; scale the Deployment; reach the
Service with `kubectl port-forward`; and perform a rolling update and rollback.

Run the commands in the Ubuntu terminal, from the module directory:

```bash
cd ~/kubernetes-course/modules/01-kubernetes-from-the-ground-up
```

## Step 1 — Apply the application

```bash
kubectl apply -f exercises/manifests/app.yaml
echo "--- ALL RESOURCES ---"; kubectl get all -n demo
```

The manifest creates:

- a `demo` namespace
- a `web-content` ConfigMap holding `index.html`
- a `web` Deployment with two replicas
- a `web` ClusterIP Service

Watch the Pods appear:

```bash
watch kubectl get pods -n demo
```

Press `Ctrl+C` when both Pods are `Running`.

## Step 2 — Reach the Service

The Service is a ClusterIP, so it is only reachable inside the cluster. Use a
port-forward in one Ubuntu terminal:

```bash
kubectl port-forward -n demo svc/web 8080:80
```

Leave that running. In a second Ubuntu terminal:

```bash
echo "--- PAGE ---"; curl http://localhost:8080
```

You should see `Hello from kind` from the ConfigMap. Your Windows browser shows
the same page at `http://localhost:8080`. `port-forward` is a
debugging tool; it is not how production traffic reaches a Service.

When you've seen the page, go back to the first terminal and press `Ctrl+C` to
stop the port-forward.

## Step 3 — Scale the Deployment

```bash
kubectl scale deploy/web -n demo --replicas=4
```

```bash
watch kubectl get pods -n demo
```

The ReplicaSet sees the new desired count and creates two more Pods. Press
`Ctrl+C` when all four are `Running`.

```bash
echo "--- REPLICASETS ---"; kubectl get rs -n demo
echo "--- ENDPOINTS ---"; kubectl get endpoints -n demo web
```

The Endpoints object lists the Pod IP (Internet Protocol) addresses behind the Service. It updates as Pods
come and go.

## Step 4 — Roll out and roll back

Change the image:

```bash
kubectl set image deploy/web -n demo web=nginx:1.27-alpine
echo "--- ROLLOUT STATUS ---"; kubectl rollout status deploy/web -n demo
echo "--- ROLLOUT HISTORY ---"; kubectl rollout history deploy/web -n demo
```

The Deployment creates a new ReplicaSet and gradually moves traffic to it. Roll
back to the previous ReplicaSet:

```bash
kubectl rollout undo deploy/web -n demo
echo "--- ROLLBACK STATUS ---"; kubectl rollout status deploy/web -n demo
```

Check the current image:

```bash
echo "--- IMAGE ---"; kubectl get deploy/web -n demo \
    -o jsonpath='{.spec.template.spec.containers[0].image}{"\n"}'
```

## Optional — edit the ConfigMap

```bash
KUBE_EDITOR=nano kubectl edit configmap web-content -n demo
```

Change `Hello from kind` to `Hello from a ConfigMap`, save, and wait for the
kubelet to sync the mounted volume (up to a minute).

Start the port-forward again in one Ubuntu terminal:

```bash
kubectl port-forward -n demo svc/web 8080:80
```

In the second terminal:

```bash
echo "--- PAGE ---"; curl http://localhost:8080
echo "--- PODS ---"; kubectl get pods -n demo
```

The page shows the new text, but the Pods have the same names and no restarts:
the kubelet updated the mounted file in place. If you still see the old text,
wait a little and run `curl` again. Press `Ctrl+C` in the first terminal when
you're done.

## Step 5 — Clean up the application

```bash
kubectl delete -f exercises/manifests/app.yaml
```

This removes the Deployment, Service, ConfigMap, and namespace. Exercise 05
recreates the namespace if needed.

## Checkpoint

- [ ] The Deployment reached two Ready Pods.
- [ ] `curl` through port-forward returned the ConfigMap page.
- [ ] Scaling produced four Pods.
- [ ] `rollout undo` restored the previous image.
- [ ] `kubectl delete -f` removed the application.

## Notes

- kind does not provide a cloud LoadBalancer by default. Use `port-forward` or a
  NodePort for local labs.
- A Service selects Pods by label. If the selector does not match the Pod
  template labels, the Service has no endpoints.
- A rolling update is a new ReplicaSet, not an in-place edit of old Pods.
