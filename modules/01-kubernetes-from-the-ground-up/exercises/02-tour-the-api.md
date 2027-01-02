# Exercise 02 — Tour the API

**Exercise break:** 02 · **Time:** 12 minutes

## Goal

Use `kubectl` as an API client: discover resources, read a schema, apply a
manifest, and inspect the object that the API server created.

Run the commands in the Ubuntu terminal, from the module directory:

```bash
cd ~/kubernetes-course/modules/01-kubernetes-from-the-ground-up
```

## Step 1 — Discover the API

```bash
echo "--- API RESOURCES ---"; kubectl api-resources
echo "--- API VERSIONS ---"; kubectl api-versions
```

`api-resources` lists the resource types the API server knows, with their
short names, API groups, and whether they are namespaced. `api-versions` lists
the group/version pairs.

Try a resource explanation:

```bash
echo "--- POD FIELDS ---"; kubectl explain pod
echo "--- CONTAINER FIELDS ---"; kubectl explain pod.spec.containers
```

`kubectl explain` reads the OpenAPI schema from the API server. It is the same
documentation the server publishes to every client.

## Step 2 — Apply a Pod manifest

```bash
kubectl apply -f exercises/manifests/pod.yaml
```

The manifest creates the `demo` namespace and a Pod named `demo-pod`.

Watch it start:

```bash
watch kubectl get pod -n demo
```

Press `Ctrl+C` when the Pod is `Running`. Then inspect it:

```bash
echo "--- YAML ---"; kubectl get pod -n demo demo-pod -o yaml
echo "--- DESCRIBE ---"; kubectl describe pod -n demo demo-pod
echo "--- LOGS ---"; kubectl logs -n demo demo-pod
```

In the YAML (YAML Ain't Markup Language), find:

- `metadata.uid` — the server-assigned identity
- `spec.containers[0].image` — what you asked for
- `status.phase` — what the system reports
- `spec.nodeName` — where the scheduler placed it

## Step 3 — Read the events

```bash
echo "--- EVENTS ---"; kubectl get events -n demo --sort-by=.lastTimestamp
```

The events show the path: scheduled, pulled, created, started. This is the
control loop at work.

## Step 4 — Clean up the Pod, keep the namespace

```bash
kubectl delete pod -n demo demo-pod
```

Keep the `demo` namespace for the later exercises.

## Checkpoint

- [ ] `kubectl api-resources` listed resources.
- [ ] `kubectl explain pod.spec.containers` returned a schema.
- [ ] The Pod reached `Running`.
- [ ] You found the assigned node and the events.

## Optional — see the HTTP request

```bash
echo "--- API REQUESTS ---"; kubectl -v=8 get pods -n demo
```

The output includes the actual HTTPS (HTTP Secure) request and response. `kubectl` has no
special access; it is an authenticated API client.
