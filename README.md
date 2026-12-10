# Kubernetes Course

Teaching materials for a beginner-friendly Kubernetes course — written for people who
already understand containers, but have never run a cluster.

The course is **API-first**: instead of starting with `minikube start` and a pile of
commands, Module 1 begins with the history that produced containers, then builds the
mental model — *the API is the product, nodes are workers, and every resource is an
object in a control loop* — before touching a single YAML file.

## Module 1 — Kubernetes, From the Ground Up

*The API, the Node, and the Core Objects*

### Part 0 · Foundations

- A short history: the 40-year road from `chroot` to Docker
- 2013: Docker makes containers a product
- 2014–2017: the orchestration wars (Mesos, Swarm, Fleet, Nomad)
- Inside Google: Borg, Omega, and the lessons that became Kubernetes
- 2014–2015: Kubernetes is announced, open-sourced, and donated to the CNCF
- The name, the wheel, and why it is spelled `k8s`
- 2016–2022: consolidation, containerd, and the Great dockershim Removal
- Cattle, not pets: the mental shift that makes Kubernetes make sense
- What a container actually is (namespaces, cgroups, union filesystems)
- Images, layers, and registries
- The networking vocabulary you need (IPs, ports, DNS, NAT)
- The orchestration problem
- Desired state and the declarative model

### Part 1 · The Kubernetes API

- Everything is an API object
- Desired state vs. observed state, and the reconciliation loop
- The API server: authentication, authorization, admission, persistence
- A request's journey (kubectl → API server → etcd → watch)
- Groups, versions, and kinds (GVK/GVR, stability levels)
- Discovery: `api-resources`, `explain`, OpenAPI
- Anatomy of a manifest
- Labels, selectors, and annotations
- `kubectl` is just an API client

### Part 2 · Nodes & the Control Plane

- Cluster topology: control plane nodes vs. worker nodes
- Control plane components: etcd, API server, scheduler, controller-manager
- Worker node components: kubelet, container runtime, kube-proxy, CNI
- `kubectl apply`, end to end
- The scheduler: filters, scores, and why pods stay Pending
- The kubelet: the node's agent
- Container runtimes and the CRI
- Pod lifecycle and restart policies
- The pod network
- kube-proxy and the service dataplane
- Node health, heartbeats, and eviction

### Part 3 · Core Resources

- The resource map
- Pods: the atomic unit of scheduling
- Pods are disposable
- Multi-container pods (sidecars and init containers)
- ReplicaSets: keeping N pods alive
- Deployments: versioned rollouts
- A rolling update, step by step
- Services: a stable address for shifting pods
- Service types: ClusterIP, NodePort, LoadBalancer, headless
- Cluster DNS
- ConfigMaps and Secrets
- Namespaces
- DaemonSets, Jobs, and CronJobs
- Requests, limits, and QoS
- Core resource cheat sheet

### Close

- The mental model in three sentences
- `kubectl` cheat sheet
- Beginner gotchas
- What's next

## Repository layout

```
.
├── README.md
├── AGENTS.md               # repo context and contributor guardrails
├── Makefile                # build and QA entry points
├── requirements.txt
├── .agents/
│   └── skills/
│       └── course-slide-deck/    # reusable deck-building skill
│           ├── SKILL.md
│           ├── reference.md
│           └── scripts/
├── modules/
│   └── 01-kubernetes-from-the-ground-up/
│       ├── build.py        # Module 1 content + assembly
│       └── slides/
│           └── kubernetes-module-1.pptx
└── src/
    └── deck_lib.py         # theme, layout helpers, diagram primitives
```

## Building the slides

Requires Python 3.10+.

```bash
make setup    # create .venv and install python-pptx
make deck     # rebuild every deck under modules/*/slides/
make render   # PDF + PNG previews in renders/
make check    # layout and speaker-notes QA
make qa       # deck + render + check (the full gate)
```

Run `make` with no arguments to list targets. The raw commands are documented in
[`AGENTS.md`](AGENTS.md) if you prefer to run them directly.

The Module 1 deck is written to
`modules/01-kubernetes-from-the-ground-up/slides/kubernetes-module-1.pptx`. To
preview it as images (requires LibreOffice and poppler), use the skill's render
script:

```bash
bash .agents/skills/course-slide-deck/scripts/render_deck.sh \
    modules/01-kubernetes-from-the-ground-up/slides/kubernetes-module-1.pptx renders
```

## Adding a module

Each course module is one folder under `modules/`, containing its generator and
its generated deck:

```
modules/
  02-workloads-in-depth/
    build.py
    slides/
      kubernetes-module-2.pptx
```

Copy `modules/01-kubernetes-from-the-ground-up/build.py`, update the module
docstring and the `OUT` filename, and keep importing the shared design system
from `src/deck_lib.py`. The `deck`, `render`, and `check` targets discover every
`modules/*/build.py` automatically. Deck basenames must stay unique, because
renders are named after the `.pptx` file.

## Contributing

Agents and contributors should start with [`AGENTS.md`](AGENTS.md) for the
repo's context, invariants, and QA gate. The deck-building process itself is
packaged as a project skill in
[`.agents/skills/course-slide-deck/`](.agents/skills/course-slide-deck/SKILL.md),
which includes:

- the slide design system and content conventions (`SKILL.md`, `reference.md`)
- `scripts/render_deck.sh` to render a deck to PDF + PNG previews
- `scripts/check_layout.py` for automated overflow, collision, and
  speaker-notes checks

## Status

Module 1 deck complete: 63 slides with speaker notes, in
`modules/01-kubernetes-from-the-ground-up/slides/`. Labs and Modules 2+
(workloads in depth, networking, storage, security, operations) to follow.
