# Kubernetes Course

Teaching materials for a beginner-friendly Kubernetes course. **Module 0** is a
short Docker primer; **Module 1** is the Kubernetes core. Both are generated from
Python and taught as **teach → demo** blocks, with hands-on labs in each module.

**Lab environment:** every lab assumes **Ubuntu on WSL 2** on a Windows PC, with
Docker Engine installed inside Ubuntu. Start with
[Module 0, exercise 00](modules/00-containers-with-docker/exercises/00-set-up-wsl-ubuntu.md).

The Kubernetes module is **API-first**: instead of starting with `minikube start`
and a pile of commands, Module 1 begins with the history that produced
containers, then builds the mental model — *the API is the product, nodes are
workers, and every resource is an object in a control loop* — before touching a
single YAML file.

## Module 0 — Containers with Docker

*A practical primer before Kubernetes*

Three parts, six demo breaks. Each demo maps to a lab in
[`modules/00-containers-with-docker/exercises/`](modules/00-containers-with-docker/exercises/README.md).

### Part 0 · Why containers

- The environment problem: “works on my machine”
- Containers vs. virtual machines
- What a container actually is: a process, not a tiny VM

### Lab setup · WSL 2

- How WSL 2 provides a Linux kernel on Windows
- Files, `localhost`, and lifetime across Windows and Ubuntu
- Installing and verifying Ubuntu
- Docker Engine in Ubuntu vs. Docker Desktop

### Part 1 · How containers use Linux

- Namespaces: what a process can see
- cgroups: what a process can use
- A private root filesystem: images, layers, and `overlay2`
- From image to process: `containerd` and `runc`
- The shared kernel: speed, portability, and weaker isolation

### Part 2 · Docker in practice

- Run, stop, and remove containers
- Images, tags, and registries
- Build an image with a Dockerfile
- Ports, logs, and `docker exec`
- Named volumes and bind mounts
- Compose: several containers, one file
- Cleanup and the daily cheat sheet

### Close

- What Docker stops at, and why Kubernetes exists
- The mental model in three sentences
- What's next

### Exercises

- 00 — Set up WSL 2 and Ubuntu
- 01 — Install Docker Engine on Ubuntu
- 02 — See the isolation: namespaces, cgroups, and the root filesystem
- 03 — Build and run a static-site image
- 04 — Ports, logs, and persistence
- 05 — Compose and cleanup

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
- Docker vs. Kubernetes: different jobs, complementary layers
- From container to Pod: what Kubernetes adds
- The networking vocabulary you need (IPs, ports, DNS, NAT)
- The orchestration problem
- Desired state and the declarative model
- kind: a cluster inside Docker (lab setup)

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

### Hands-on exercises

Six exercise breaks build a three-node kind cluster and use it throughout the
module:

- 01 — Build a kind cluster
- 02 — Tour the API
- 03 — Inspect the cluster
- 04 — Deploy, expose, and roll out
- 05 — Break and fix

The labs are in
[`modules/01-kubernetes-from-the-ground-up/exercises/`](modules/01-kubernetes-from-the-ground-up/exercises/README.md).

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
│   ├── 00-containers-with-docker/
│   │   ├── build.py        # Module 0 content + assembly
│   │   ├── exercises/      # six labs, including WSL and Docker setup
│   │   └── slides/
│   │       └── kubernetes-module-0-containers.pptx
│   └── 01-kubernetes-from-the-ground-up/
│       ├── build.py        # Module 1 content + assembly
│       ├── exercises/      # setup lab and five kind-based labs
│       └── slides/
│           └── kubernetes-module-1.pptx
└── src/
    └── deck_lib.py         # theme, layout helpers, diagram primitives
```

## Building the slides

Requires Python 3.10+. On Ubuntu, install the build and preview tools first:

```bash
sudo apt install -y make python3-venv libreoffice-impress poppler-utils \
    fonts-liberation
```

Then:

```bash
make setup    # create .venv and install python-pptx
make deck     # rebuild every deck under modules/*/slides/
make render   # PDF + PNG previews in renders/
make check    # layout and speaker-notes QA
make qa       # deck + render + check (the full gate)
```

Run `make` with no arguments to list targets. The raw commands are documented in
[`AGENTS.md`](AGENTS.md) if you prefer to run them directly.

The decks are written to `modules/<module>/slides/`. For example, Module 0 is at
`modules/00-containers-with-docker/slides/kubernetes-module-0-containers.pptx`
and Module 1 is at
`modules/01-kubernetes-from-the-ground-up/slides/kubernetes-module-1.pptx`. To
preview one as images (requires LibreOffice and poppler), use the skill's render
script:

```bash
bash .agents/skills/course-slide-deck/scripts/render_deck.sh \
    modules/00-containers-with-docker/slides/kubernetes-module-0-containers.pptx renders
```

`make render` renders every deck and names the PNGs after the deck, so modules
can share the `renders/` directory.

## Adding a module

Each course module is one folder under `modules/`, containing its generator, its
generated deck, and optionally an `exercises/` folder:

```
modules/
  02-workloads-in-depth/
    build.py
    exercises/
    slides/
      kubernetes-module-2.pptx
```

Copy `modules/00-containers-with-docker/build.py` for a teach → demo module, or
`modules/01-kubernetes-from-the-ground-up/build.py` for a lecture-style module.
Update the module docstring, the `Deck(footer_label=...)`, and the `OUT`
filename; keep importing the shared design system from `src/deck_lib.py`. The
`deck`, `render`, and `check` targets discover every `modules/*/build.py`
automatically. Deck basenames must stay unique, because renders are named after
the `.pptx` file.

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

Module 0 complete: 33 slides with speaker notes, six demo breaks, and six labs
in `modules/00-containers-with-docker/`. Module 1 complete: 70 slides with
speaker notes, six exercise breaks, and six labs in
`modules/01-kubernetes-from-the-ground-up/exercises/`. Deeper Module 1 labs and
Modules 2+ (workloads in depth, networking, storage, security, operations) to
follow.
