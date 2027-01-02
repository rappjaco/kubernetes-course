"""Module 1: Kubernetes, From the Ground Up.

Builds modules/01-kubernetes-from-the-ground-up/slides/kubernetes-module-1.pptx.

Run from anywhere:
    python modules/01-kubernetes-from-the-ground-up/build.py
"""
import sys
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent
ROOT = MODULE_DIR.parents[1]
sys.path.insert(0, str(ROOT / "src"))

from deck_lib import (
    Deck, add_acronym_appendix, add_acronym_keys, add_notes,
    add_project_appendix, arrow_down, arrow_right, bullets, card, code_block,
    content, demo_slide, num_badge, pill, rect, section_slide, set_alpha_line,
    shape_text, stmt, table, text, timeline, title_slide,
    ACCENT, ACCENT_LT, ACCENT_DK, AMBER, AMBER_LT, CODE_FG, FAINT, INK, INK2,
    LINE, MUTED, PURPLE, PURPLE_LT, ROSE, ROSE_LT, SLATE, SOFT, SW, SH, TEAL,
    TEAL_LT, WHITE, MONO, FONT,
)
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

OUT = MODULE_DIR / "slides" / "kubernetes-module-1.pptx"

deck = Deck()

K0 = "PART 0  ·  FOUNDATIONS"
K1 = "PART 1  ·  THE KUBERNETES API"
K2 = "PART 2  ·  NODES & CONTROL PLANE"
K3 = "PART 3  ·  CORE RESOURCES"


# =============================================================== PART 0 ====
# 1 -- title ---------------------------------------------------------------
s = title_slide(
    deck,
    "Course module 1",
    "Kubernetes,\nFrom the Ground Up",
    "The API, the node, and the core objects \u2014 "
    "a history-first introduction for developers.",
    "Jacob Rapp   \u00b7   github.com/rappjaco/kubernetes-course",
)
add_notes(s, "Welcome. Set logistics first (recording, repo, how to ask "
             "questions), then the promise: this module is not a kubectl "
             "tour. We start forty years before Kubernetes was announced, "
             "because the constraints of container isolation explain almost "
             "every design decision we will meet. Expect 71 slides and four "
             "parts; plan two sessions or one long workshop.")

# 2 -- agenda --------------------------------------------------------------
s = content(deck, "ORIENTATION", "What this module covers")
parts = [
    ("00", "Foundations", "Why containers exist, how we got here, and the "
     "vocabulary Kubernetes assumes.", ACCENT),
    ("01", "The API", "The object model, the control loop, and the server "
     "that everything talks to.", TEAL),
    ("02", "Nodes", "Control plane vs. worker, and what really happens "
     "when a pod is created.", PURPLE),
    ("03", "Resources", "Pods, Deployments, Services, ConfigMaps, "
     "Secrets, and Namespaces.", AMBER),
]
x = 0.55
for num, name, desc, color in parts:
    rect(s, x, 1.9, 2.95, 2.85, fill=SOFT, line=LINE,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
    text(s, x + 0.24, 2.08, 1.0, 0.5, num, size=26, bold=True, color=color)
    text(s, x + 0.24, 2.62, 2.5, 0.4, name, size=17, bold=True, color=INK)
    text(s, x + 0.24, 3.08, 2.5, 1.5, desc, size=11.5, color=MUTED,
         line_spacing=1.12)
    x += 3.1
text(s, 0.55, 5.15, 12.2, 1.1,
     "**By the end** you can take any `kubectl` command and explain which API "
     "objects it touches, which controller reacts, and which node does the work.",
     size=17, color=INK2, line_spacing=1.2)
text(s, 0.55, 6.15, 12.2, 0.5,
     "Six exercise breaks build a kind cluster in Ubuntu on WSL 2. No prior "
     "cluster experience required.",
     size=12, color=MUTED)
add_notes(s, "Set expectations for the module. We are not learning commands "
             "first \u2014 we are learning the system that commands talk to. "
             "The four parts mirror the actual request path: history gives "
             "context, the API gives the model, nodes give execution, and "
             "resources are the vocabulary. If students completed Module 0, "
             "Part 0 is a fast recap; if not, containers are explained from "
             "zero. Six exercise breaks build a three-node kind cluster and "
             "use it throughout. Promise: by slide 71, a Deployment YAML will "
             "read like a sentence.")

# 3 -- section divider -----------------------------------------------------
s = section_slide(deck, "00", "Before Kubernetes",
              "Nobody designed containers for Kubernetes. Kubernetes was "
              "built to run containers that already existed \u2014 and to fix "
              "what running them at scale had broken.",
              ["chroot, 1979", "FreeBSD jails", "namespaces",
               "cgroups", "Docker", "orchestration wars", "Borg"])
add_notes(s, "Set the frame for Part 0: we are not learning commands yet, "
             "we are learning why the system is shaped the way it is. Every "
             "constraint Kubernetes has \u2014 immutable images, declarative "
             "config, disposable pods \u2014 is a reaction to a specific "
             "failure from this history. Ask how many people have run "
             "containers in production; use that to set the pace.")

# 4 -- pets ----------------------------------------------------------------
s = content(deck, K0, "Before containers, every server was a pet")
bullets(s, 0.55, 1.85, 12.2, 4.6, [
    "One application per machine. The OS, the packages, and the config were "
    "installed by hand, then **nursed for years**.",
    "Configuration **drifts**: no two \u201cidentical\u201d servers stay "
    "identical. They become fragile, irreplaceable **snowflakes**.",
    "Deploying meant SSH, scripts, and hope. Rolling back meant remembering "
    "what you changed at 2 a.m.",
    "Utilisation was terrible: capacity is sized for Friday-night peak, so "
    "most machines sit idle all week.",
    "**The metaphor:** servers were pets \u2014 named, fed, and taken to the "
    "vet. The cloud era demanded cattle: numbered, interchangeable, replaced.",
], size=18, gap=14)
add_notes(s, "Start with the lived experience of operations before 2010. "
             "Ask: how many people in the room have hand-fixed a production "
             "server at night? Snowflake server and pet vs. cattle are real "
             "terms: Martin Fowler's snowflake server (2012) and Randy Bias' "
             "cattle vs pets (2012). Two consequences set up the whole "
             "course: if servers are disposable, deployments become routine; "
             "if deployments are routine, you need software to run them.")

# 5 -- isolation timeline --------------------------------------------------
s = content(deck, K0, "Isolation is older than the cloud")
text(s, 0.55, 1.55, 12.2, 0.4,
     "Container isolation took decades of kernel work. Each step made one "
     "more piece of the machine private to a process.", size=13, color=MUTED)
timeline(s, [
    ("1979", "chroot", "Unix V7: a process sees its own root"),
    ("2000", "FreeBSD jails", "first full container-style isolation"),
    ("2004", "Solaris Zones", "OS-level virtualisation matures"),
    ("2006", "cgroups", "Google starts \u201cprocess containers\u201d"),
    ("2008", "namespaces + LXC", "primitives complete; LXC packages them"),
], y_mid=3.95)
text(s, 0.55, 6.35, 12.2, 0.4,
     "All of it existed. None of it was usable by application developers.",
     size=14, italic=True, color=ACCENT_DK, align=PP_ALIGN.CENTER)
add_notes(s, "The point is not the exact dates \u2014 it is that containers "
             "are a 30-year accumulation, not a 2013 invention. chroot only "
             "isolated the filesystem. Jails added processes and networking. "
             "Linux namespaces split what a process can see (mounts, PIDs, "
             "network, hostname, IPC, users); cgroups split what it can use "
             "(CPU, memory, I/O). LXC glues them together, but with a steep "
             "learning curve. Hold that thought for the next slide.")

# 6 -- Docker --------------------------------------------------------------
s = content(deck, K0, "2013: Docker makes containers a product")
bullets(s, 0.55, 1.8, 6.9, 4.7, [
    "Solomon Hykes demos `docker run` at PyCon, March 2013, from a tiny PaaS "
    "company called dotCloud.",
    "Docker wrapped the kernel primitives in three things developers needed: "
    "a **simple CLI**, a **portable image format**, and a **registry**.",
    "One command replaced a page of LXC incantations \u2014 and the image "
    "travelled from laptop to server unchanged.",
    "**\u201cWorks on my machine\u201d** suddenly had a fix: ship the machine.",
    "Docker 1.0 arrived in June 2014, with an ecosystem growing weekly.",
], size=16.5, gap=12)
code_block(s, 7.75, 1.85, 5.0, 2.2, "FROM alpine:3.19\n"
           "RUN apk add --no-cache nginx\n"
           "COPY site/ /var/www/\n"
           "CMD [\"nginx\", \"-g\", \"daemon off;\"]", size=11.5,
           label="Dockerfile")
text(s, 7.75, 4.25, 5.0, 0.35, "Build once, run anywhere \u2014 the pitch "
     "that changed the industry.", size=11.5, color=MUTED)
rect(s, 7.75, 4.85, 5.0, 1.45, fill=AMBER_LT, shape=MSO_SHAPE.ROUNDED_RECTANGLE,
     radius=0.06)
text(s, 7.98, 5.0, 4.6, 1.2,
     "**New problem:** running one container is easy. Running thousands of "
     "them, across many machines, is not.", size=13, color=INK2,
     line_spacing=1.1)
text(s, 0.55, 6.25, 12.2, 0.25,
     "**Recommended watch:** Kubernetes: The Documentary, by Honeypot "
     "(now CultRepo)", size=12, color=INK2)
for part, video, y in ((1, "BE77h7dmoQU", 6.52), (2, "318elIq37PE", 6.79)):
    url = "https://www.youtube.com/watch?v=" + video
    link = text(s, 0.55, y, 6.9, 0.25, f"Part {part}: {url}", size=12,
                color=INK2)
    link.text_frame.paragraphs[0].runs[-1].hyperlink.address = url
add_notes(s, "Tell the PyCon story: Hykes demoed running SQLite inside a "
             "container in one command. What Docker added was not isolation "
             "\u2014 it was packaging: a content-addressed image, a registry "
             "to share it, and a UX that made it a developer tool. Crucially, "
             "Docker images follow a spec (later OCI), so anyone can run "
             "them. And the slide's last point is the segue: Docker solved "
             "distribution, not operations. Suggest the documentary as "
             "optional viewing after class; it comes in two parts.")

# 7 -- orchestration wars --------------------------------------------------
s = content(deck, K0, "2014\u20132017: the orchestration wars")
text(s, 0.55, 1.5, 12.2, 0.4,
     "Several systems tried to answer \u201cwhich machine runs this container, "
     "and what happens when it dies?\u201d", size=13, color=MUTED)
wars = [
    ("Mesos + Marathon", "2009 \u00b7 2013", "The incumbent. Ran Twitter and "
     "Airbnb at scale, but two moving parts and a steep setup.", SLATE),
    ("Docker Swarm", "2014", "Native to Docker, late to scheduling. Swarm "
     "mode arrived in 2016; momentum did not.", AMBER),
    ("Fleet", "CoreOS \u00b7 2014", "etcd plus systemd units. Elegant for "
     "CoreOS \u2014 which itself later moved to Kubernetes.", PURPLE),
    ("Nomad", "HashiCorp \u00b7 2015", "One binary, easy operations. Still "
     "loved, still niche, best in HashiCorp shops.", TEAL),
]
x = 0.55
for name, year, desc, color in wars:
    rect(s, x, 2.15, 2.95, 2.5, fill=SOFT, line=LINE,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
    rect(s, x + 0.02, 2.17, 2.91, 0.08, fill=color)
    text(s, x + 0.22, 2.4, 2.55, 0.35, name, size=14.5, bold=True, color=INK)
    text(s, x + 0.22, 2.75, 2.55, 0.25, year, size=10, color=color, bold=True)
    text(s, x + 0.22, 3.1, 2.55, 1.4, desc, size=10.5, color=MUTED,
         line_spacing=1.1)
    x += 3.1
rect(s, 0.55, 4.95, 12.2, 1.35, fill=ACCENT_LT,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
text(s, 0.85, 5.12, 11.7, 1.05,
     "**Kubernetes was not first.** It won because it was open, extensible, "
     "and carried a decade of Google's cluster experience \u2014 while the "
     "clouds lined up behind one neutral API.", size=15.5, color=INK2,
     line_spacing=1.15)
add_notes(s, "The wars were real and expensive: teams picked a horse and "
             "often switched. Mesos was the big incumbent \u2014 Apache, "
             "two-tier scheduling, Marathon as the long-running-services "
             "framework. Swarm was Docker's answer but came from a company "
             "whose business was Docker Enterprise, not orchestration. Fleet "
             "is the ironic one: CoreOS built Tectonic on Kubernetes and "
             "abandoned Fleet. Nomad survived because it is genuinely "
             "simpler. Ask students: what would make you choose the "
             "'simpler' orchestrator today?")

# 8 -- Borg ----------------------------------------------------------------
s = content(deck, K0, "Inside Google: Borg and Omega")
bullets(s, 0.55, 1.8, 6.8, 4.8, [
    "**Borg** (internal, from ~2003\u20132004) scheduled Google's workloads "
    "across giant shared clusters \u2014 long before Docker existed.",
    "Its ideas are now familiar: **declarative job specs**, **pods** "
    "(co-scheduled groups), **labels** for grouping, and mixing batch with "
    "latency-sensitive work to raise utilisation.",
    "**Omega** (paper, 2013) added a shared-state design: many schedulers, "
    "one consistent store, optimistic concurrency.",
    "Kubernetes took **Borg's model** and **Omega's architecture**: one "
    "central API, many independent controllers.",
], size=15.5, gap=12)
text(s, 7.55, 1.85, 5.2, 0.3, "WHAT BECAME WHAT", size=9.5, bold=True,
     color=ACCENT, spc=120)
map_rows = [
    ["Borg", "Kubernetes"],
    ["Job / task", "Pod"],
    ["Alloc set", "ReplicaSet + selector"],
    ["Borgmaster", "API server + etcd"],
    ["Borg scheduler", "kube-scheduler"],
    ["Chubby", "etcd"],
]
table(s, 7.55, 2.2, 5.2, map_rows, [2.5, 2.7], row_h=0.5, size=11.5)
text(s, 7.55, 5.45, 5.2, 0.9,
     "The abstraction names changed. The control-loop architecture survived.",
     size=12, color=MUTED, line_spacing=1.15)
add_notes(s, "Borg is the reason Kubernetes feels opinionated in specific "
             "ways: declarative specs, pods as the unit, labels as the "
             "grouping mechanism, and a master that is not a single "
             "monolithic scheduler. The Borg paper appeared in 2015 \u2014 "
             "after Kubernetes launched \u2014 and reading it is the best "
             "way to understand the design. Note the honest trade-off: "
             "Omega's shared-state scheduling was more flexible but harder "
             "to implement; Kubernetes picked a simpler central API plus "
             "separate controllers.")

# 9 -- Kubernetes 2014-2015 ------------------------------------------------
s = content(deck, K0, "2014: Kubernetes is open-sourced")
bullets(s, 0.55, 1.8, 7.3, 4.7, [
    "**June 2014** \u2014 Google opens the source and announces it at "
    "DockerCon in San Francisco. The name is already Kubernetes.",
    "**July 2015** \u2014 version 1.0 ships, and Google donates the project "
    "to the brand-new **Cloud Native Computing Foundation**.",
    "Written in Go under Apache 2.0, with **no privileged runtime**: it "
    "replaces a container runtime rather than owning one.",
    "The strategic bet: **neutral governance** would beat every "
    "vendor-owned orchestrator \u2014 and it did.",
], size=16.5, gap=14)
code_block(s, 8.15, 1.85, 4.6, 2.5, "2013  Docker opens the ecosystem\n"
           "2014  Kubernetes announced\n"
           "2015  v1.0 \u00b7 donated to CNCF\n"
           "2018  CNCF's first graduated project\n"
           "2022  1.24 removes dockershim", size=11, label="timeline")
text(s, 8.15, 4.55, 4.6, 1.5,
     "**Why donation mattered:** CNCF made Kubernetes a shared commons. "
     "AWS, Azure, and Google could all build managed offerings on the same "
     "API without owning it.", size=11.5, color=INK2, line_spacing=1.12)
add_notes(s, "The DockerCon announcement is worth emphasising: Google had "
             "the internal answer (Borg) but chose to give away the external "
             "one. Donating to the Linux Foundation's new CNCF removed the "
             "'Google lock-in' objection \u2014 the same objection that sank "
             "several proprietary orchestrators. Within three years every "
             "major cloud sold managed Kubernetes. This is also the moment "
             "the word 'cloud native' starts appearing everywhere.")

# 10 -- name ---------------------------------------------------------------
s = content(deck, K0, "The name, the wheel, and \u201ck8s\u201d")
text(s, 0.55, 1.75, 12.2, 0.5, "\u03ba\u03c5\u03b2\u03b5\u03c1\u03bd\u03ae"
     "\u03c4\u03b7\u03c2", size=40, bold=True, color=ACCENT,
     align=PP_ALIGN.CENTER)
text(s, 0.55, 2.55, 12.2, 0.35, "kybern\u0113t\u0113s  \u2014  helmsman, "
     "pilot", size=15, color=INK2, align=PP_ALIGN.CENTER)
facts = [
    ("The word", "Same Greek root as **cybernetics**. Kubernetes is the "
     "helmsman of your cluster."),
    ("k8s", "k + the **8 letters** between k and s + s. An abbreviation, "
     "not an acronym."),
    ("The logo", "A **ship's wheel**, seven spokes \u2014 the helm the "
     "helmsman holds."),
]
x = 0.55
for title_txt, body in facts:
    rect(s, x, 3.35, 3.95, 1.85, fill=SOFT, line=LINE,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
    text(s, x + 0.25, 3.55, 3.45, 0.35, title_txt, size=15, bold=True,
         color=INK)
    text(s, x + 0.25, 3.98, 3.45, 1.1, body, size=11.5, color=MUTED,
         line_spacing=1.15)
    x += 4.1
text(s, 0.55, 5.55, 12.2, 0.9,
     "Pronounced \u201ckoo-ber-net-eez\u201d. Engineers say \u201ckube\u201d.",
     size=15, color=MUTED, align=PP_ALIGN.CENTER)
add_notes(s, "A light slide, but worth it: the name is genuinely hard to "
             "spell, and the abbreviation confuses newcomers. k8s counts the "
             "eight letters u-b-e-r-n-e-t-e (k + 8 + s). The wheel is a helm, "
             "not a steering wheel or a gear. This is also a good place to "
             "say the word out loud and have the room repeat it \u2014 "
             "mispronunciation sticks.")

# 11 -- consolidation ------------------------------------------------------
s = content(deck, K0, "2016\u20132022: the market consolidates")
timeline(s, [
    ("2016", "Swarm mode", "Docker 1.12; the war's last real battle"),
    ("2017", "Managed K8s", "EKS, GKE, AKS: the clouds commit"),
    ("2018", "Graduation", "first CNCF project to graduate"),
    ("2019", "Docker's exit", "Enterprise sold to Mirantis"),
    ("2022", "dockershim", "1.24 removes Docker as a runtime"),
], y_mid=3.85)
text(s, 0.55, 6.35, 12.2, 0.4,
     "The API won. The runtime became an implementation detail.",
     size=14, italic=True, color=ACCENT_DK, align=PP_ALIGN.CENTER)
add_notes(s, "Walk the arc: 2016 Docker integrates Swarm and it still loses, "
             "because the market has already standardised on the Kubernetes "
             "API. 2017 is the tipping point \u2014 all three major clouds "
             "ship managed Kubernetes, which makes it the safe choice for "
             "every enterprise. 2018: CNCF graduation, the project's "
             "quality bar. 2019: Docker Inc sells Enterprise to Mirantis; "
             "the company that started the wave pivots to developer tooling "
             "and later Docker Desktop. 2022: dockershim removal \u2014 "
             "which the next slide explains.")

# 12 -- dockershim ---------------------------------------------------------
s = content(deck, K0, "Kubernetes does not run containers")
bullets(s, 0.55, 1.8, 6.9, 4.7, [
    "Since 2016 the kubelet talks to runtimes through the **CRI** "
    "(Container Runtime Interface) \u2014 a gRPC contract.",
    "**Docker was never a CRI runtime.** Kubernetes shipped `dockershim`, "
    "an adapter that translated for it.",
    "Deprecated in **1.20** (2020), deleted in **1.24** (2022). No images "
    "broke: Docker images follow the **OCI** spec, so containerd and "
    "CRI-O run them unchanged.",
    "`docker build` is still a perfectly good way to make images. It is "
    "the **runtime layer** that moved on.",
], size=15.5, gap=12)
code_block(s, 7.7, 1.85, 5.1, 4.6,
           "# what a node actually runs today\n"
           "$ kubectl get nodes -o wide\n"
           "$ crictl ps            # CRI-level view\n"
           "$ ctr -n k8s.io containers list\n\n"
           "# Docker's role: build + push images\n"
           "$ docker build -t registry.example/app:1.2 .\n"
           "$ docker push registry.example/app:1.2\n\n"
           "# the node pulls and runs it via containerd",
           size=10.5, label="terminal")
add_notes(s, "This is the single most common beginner confusion, and it is "
             "worth five minutes. Sequence: Kubernetes 1.5 introduced CRI "
             "(2016). Docker's API did not match CRI, so the dockershim "
             "adapter lived inside kubelet. Maintaining it became a tax on "
             "the core project, so it was deprecated in 1.20 and removed in "
             "1.24. The key reassurance: an image built by Docker is an OCI "
             "image; containerd \u2014 itself originally Docker's engine "
             "\u2014 runs it. Nothing about Dockerfiles changed.")

# 13 -- docker vs kubernetes ------------------------------------------------
s = content(deck, K0, "Docker and Kubernetes are not rivals")
text(s, 0.55, 1.5, 12.2, 0.4,
     "Docker builds and runs containers on one machine. Kubernetes schedules "
     "and reconciles them across many.", size=13, color=MUTED)
rows = [
    ["Job", "Docker", "Kubernetes"],
    ["Build an image", "`docker build`", "consumes images; does not build"],
    ["Run a container", "`docker run` on one host",
     "schedules Pods across nodes"],
    ["Multi-container app", "Compose on one host",
     "Pods, Deployments, Services"],
    ["Scaling", "manual or Compose", "ReplicaSets + autoscaling"],
    ["Self-healing", "restart policy", "controllers reconcile"],
    ["Service discovery", "Compose DNS, one host", "Services + cluster DNS"],
    ["Scope", "one machine", "a cluster"],
]
table(s, 0.55, 1.95, 12.2, rows, [2.4, 4.4, 5.4], row_h=0.44, size=10.5)
rect(s, 0.55, 5.55, 12.2, 0.95, fill=ACCENT_LT,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
text(s, 0.85, 5.68, 11.6, 0.7,
     "**They solve different layers.** Docker is the developer workshop; "
     "Kubernetes is the cluster fleet manager. A node runs containerd, not "
     "dockerd, behind CRI.", size=12.5, color=INK2, line_spacing=1.15)
add_notes(s, "Docker and Kubernetes get compared because both are associated "
             "with containers, but they sit at different layers. Docker is a "
             "developer toolchain: build an image, run a container on one "
             "host, use Compose to coordinate a few containers locally. "
             "Kubernetes is a cluster control plane: schedule Pods across "
             "nodes, reconcile desired state, provide Service discovery, and "
             "roll out changes. They are complementary, not competing. Docker "
             "builds the image; Kubernetes runs it at scale. On a node the "
             "runtime is containerd or CRI-O, not dockerd. If someone asks "
             "'do I need Docker for Kubernetes?', the answer is no: you need "
             "an OCI image and a CRI runtime, and Docker is one convenient "
             "way to produce that image.")

# 14 -- cattle not pets ----------------------------------------------------
s = content(deck, K0, "Cattle, not pets")
rect(s, 0.55, 1.8, 5.9, 2.55, fill=ROSE_LT, shape=MSO_SHAPE.ROUNDED_RECTANGLE,
     radius=0.05)
text(s, 0.85, 1.98, 5.3, 0.35, "PETS", size=13, bold=True, color=ROSE)
text(s, 0.85, 2.4, 5.3, 1.8,
     "Named, hand-fed, nursed when sick. Unique and irreplaceable. "
     "If it dies, someone drives to the datacenter.", size=14, color=INK2,
     line_spacing=1.2)
rect(s, 6.85, 1.8, 5.9, 2.55, fill=TEAL_LT, shape=MSO_SHAPE.ROUNDED_RECTANGLE,
     radius=0.05)
text(s, 7.15, 1.98, 5.3, 0.35, "CATTLE", size=13, bold=True, color=TEAL)
text(s, 7.15, 2.4, 5.3, 1.8,
     "Numbered, interchangeable, treated statistically. If one is sick, "
     "replace it and move on.", size=14, color=INK2, line_spacing=1.2)
text(s, 0.55, 4.75, 12.2, 1.5,
     "Kubernetes is a cattle-management system. It never repairs a pod \u2014 "
     "it deletes it and creates a new one.", size=22, bold=True, color=INK,
     align=PP_ALIGN.CENTER, line_spacing=1.15)
text(s, 0.55, 6.1, 12.2, 0.4,
     "Randy Bias coined \u201ccattle, not pets\u201d in 2012; immutable "
     "infrastructure made it real.", size=11, color=MUTED,
     align=PP_ALIGN.CENTER)
add_notes(s, "This metaphor is the whole operational philosophy in two "
             "words. Pets: you care about the individual, so you repair it "
             "in place; that is also why state is dangerous. Cattle: the "
             "herd is the unit of care. Kubernetes never fixes a broken pod "
             "in place \u2014 it deletes and replaces. That single design "
             "decision explains rolling updates, ReplicaSets, and why "
             "storing data inside a pod is a mistake (a later module). "
             "Mention the cost: cattle requires automation and observability, "
             "or you lose track of the herd.")

# 15 -- container to pod ----------------------------------------------------
s = content(deck, K0, "From container to Pod")
steps = [
    ("Image", "read-only template", PURPLE),
    ("Container", "running process + writable layer", ACCENT),
    ("Pod", "1+ containers, shared network", TEAL),
    ("Workload", "Deployment manages Pods", AMBER),
    ("Service", "stable address for Pods", ROSE),
]
x = 0.55
for name, sub, color in steps:
    rect(s, x, 1.9, 2.1, 1.35, fill=SOFT, line=LINE,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
    rect(s, x + 0.02, 1.92, 2.06, 0.07, fill=color)
    text(s, x + 0.15, 2.1, 1.8, 0.3, name, size=12.5, bold=True, color=INK)
    text(s, x + 0.15, 2.48, 1.8, 0.65, sub, size=9.5, color=MUTED,
         line_spacing=1.1)
    x += 2.45
for ax in (2.67, 5.12, 7.57, 10.02):
    arrow_right(s, ax, 2.45, 0.25, h=0.28, color=FAINT)
text(s, 0.55, 3.65, 12.2, 0.7,
     "**Kubernetes does not run containers directly.** It schedules Pods, "
     "and a Pod contains one or more containers.",
     size=17, bold=True, color=INK, align=PP_ALIGN.CENTER,
     line_spacing=1.15)
rect(s, 0.55, 4.65, 5.9, 1.6, fill=SOFT, line=LINE,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
text(s, 0.85, 4.8, 5.3, 0.3, "THE CONTAINER IS STILL THE UNIT", size=9.5,
     bold=True, color=ACCENT, spc=100)
text(s, 0.85, 5.18, 5.3, 1.0,
     "Image + writable layer, one main process. It is what the runtime "
     "actually starts.", size=11.5, color=INK2, line_spacing=1.15)
rect(s, 6.85, 4.65, 5.9, 1.6, fill=SOFT, line=LINE,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
text(s, 7.15, 4.8, 5.3, 0.3, "THE POD ADDS THE WRAPPER", size=9.5,
     bold=True, color=TEAL, spc=100)
text(s, 7.15, 5.18, 5.3, 1.0,
     "Shared network namespace and IP, shared volumes, co-scheduling, one "
     "lifecycle. Scaling and rollouts operate on Pods.",
     size=11.5, color=INK2, line_spacing=1.15)
text(s, 0.55, 6.5, 12.2, 0.3,
     "**In practice:** Deployments manage Pods; Services expose them; you "
     "rarely create a bare Pod in production.", size=10.5, color=MUTED,
     align=PP_ALIGN.CENTER)
add_notes(s, "A container is the running process. Kubernetes wraps it in a "
             "Pod: one or more containers that share a network namespace, an "
             "IP, volumes, and a lifecycle. The Pod, not the container, is "
             "the smallest unit Kubernetes schedules. Workload controllers "
             "\u2014 Deployments, StatefulSets, DaemonSets \u2014 manage "
             "Pods; Services give a stable address to a changing set of "
             "Pods. So the container is still the unit of execution, but the "
             "Pod is the unit of orchestration. A Pod is not a small cluster; "
             "it is a wrapper. In production, create Pods through a workload "
             "controller, not directly.")

# 16 -- networking vocab ---------------------------------------------------
s = content(deck, K0, "The networking vocabulary you need")
terms = [
    ("IP address", "A machine's number on a network. Pods get their own, "
     "separate from the node's.", ACCENT),
    ("Port", "Which program on that machine. `:8080` is not part of the "
     "IP, it is an address on it.", TEAL),
    ("DNS", "Names for IPs. Mandatory when IPs change every few seconds "
     "\u2014 which they do.", PURPLE),
    ("NAT", "Rewriting addresses in flight. ClusterIPs are NAT\u2019d to "
     "pod IPs by every node.", AMBER),
]
x = 0.55
for name, body, color in terms:
    rect(s, x, 1.8, 2.95, 2.2, fill=SOFT, line=LINE,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
    rect(s, x + 0.02, 1.82, 2.91, 0.08, fill=color)
    text(s, x + 0.22, 2.02, 2.5, 0.4, name, size=15, bold=True, color=INK)
    text(s, x + 0.22, 2.5, 2.55, 1.4, body, size=10.5, color=MUTED,
         line_spacing=1.1)
    x += 3.1
text(s, 0.55, 4.35, 12.2, 0.3, "THREE NETWORKS, ONE CLUSTER", size=9.5,
     bold=True, color=ACCENT, spc=110)
nets = [
    ("Node network", "Real IPs on real machines. Your laptop can reach "
     "these.", SLATE),
    ("Pod network", "Every pod gets a routable IP. Flat, no NAT between "
     "pods.", TEAL),
    ("Service network", "Virtual IPs that no host owns. Rules translate "
     "them.", ACCENT),
]
x = 0.55
for name, body, color in nets:
    rect(s, x, 4.75, 3.9, 1.25, fill=WHITE, line=LINE,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
    rect(s, x, 4.75, 0.07, 1.25, fill=color)
    text(s, x + 0.22, 4.88, 3.5, 0.3, name, size=12.5, bold=True, color=INK)
    text(s, x + 0.22, 5.2, 3.5, 0.7, body, size=9.8, color=MUTED,
         line_spacing=1.1)
    x += 4.15
text(s, 0.55, 6.25, 12.2, 0.4,
     "If these four words are solid, everything in Parts 2 and 3 will land.",
     size=12, italic=True, color=MUTED, align=PP_ALIGN.CENTER)
add_notes(s, "Beginners trip on the three-network distinction, so give it "
             "explicitly. Node IPs belong to machines. Pod IPs belong to "
             "pods and are routable across the cluster (CNI guarantees it). "
             "Service IPs are virtual \u2014 no interface has them; "
             "kube-proxy programs NAT rules. DNS maps names to the latter "
             "two. Also plant the vocabulary: port vs address, and the fact "
             "that Kubernetes never exposes a pod IP directly to the "
             "internet.")

# 17 -- orchestration problem ----------------------------------------------
s = content(deck, K0, "The orchestration problem")
text(s, 0.55, 1.5, 12.2, 0.4,
     "Running a container is easy. Keeping a fleet healthy is six hard "
     "problems at once.", size=13, color=MUTED)
jobs = [
    ("Scheduling", "Choose a machine with room, in the right place.", ACCENT),
    ("Health", "Notice a dead process and replace it.", ROSE),
    ("Scaling", "Add or remove copies as load changes.", TEAL),
    ("Updates", "Swap versions without downtime.", PURPLE),
    ("Discovery", "Let services find each other as IPs churn.", AMBER),
    ("Self-healing", "Converge back to the declared state, forever.", SLATE),
]
for i, (name, body, color) in enumerate(jobs):
    r, c = divmod(i, 3)
    x = 0.55 + c * 4.15
    y = 2.05 + r * 1.85
    rect(s, x, y, 3.9, 1.55, fill=SOFT, line=LINE,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
    rect(s, x, y, 0.07, 1.55, fill=color)
    text(s, x + 0.25, y + 0.18, 3.4, 0.35, name, size=14.5, bold=True,
         color=INK)
    text(s, x + 0.25, y + 0.62, 3.45, 0.8, body, size=10.8, color=MUTED,
         line_spacing=1.1)
text(s, 0.55, 6.05, 12.2, 0.6,
     "Two containers: a shell script. Two thousand: a distributed system "
     "that manages itself.", size=15, bold=True, color=ACCENT_DK,
     align=PP_ALIGN.CENTER)
add_notes(s, "Frame orchestration as a job description rather than a "
             "product. Every item on this slide becomes a Kubernetes "
             "component later: scheduling is kube-scheduler and requests; "
             "health is probes and ReplicaSets; scaling is the replica "
             "count; updates are Deployments; discovery is Services and "
             "DNS; self-healing is controllers. Ask the room which of the "
             "six is hardest \u2014 usually updates and discovery. That is "
             "where most of the tooling complexity lives.")

# 18 -- one sentence -------------------------------------------------------
s = content(deck, K0, "Kubernetes in one sentence")
stmt(s, "Kubernetes is a control plane that stores your desired state as "
     "API objects \u2014 and a set of loops that continuously make the real "
     "world match it.", y=2.15, size=30, width=11.6)
text(s, 1.6, 4.65, 10.1, 1.3,
     "Everything else in this course \u2014 Pods, Deployments, Services, "
     "even the scheduler \u2014 is a special case of that sentence.",
     size=16, color=MUTED, align=PP_ALIGN.CENTER, line_spacing=1.25)
rect(s, 4.9, 6.0, 3.5, 0.42, fill=ACCENT_LT,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
text(s, 4.9, 6.06, 3.5, 0.3, "write it down", size=11, bold=True,
     color=ACCENT_DK, align=PP_ALIGN.CENTER)
add_notes(s, "This is the thesis of the module. Read it slowly, then have "
             "the room say it back. Unpack it live: 'stores your desired "
             "state' = the API and etcd; 'API objects' = the YAML you "
             "write; 'loops' = controllers; 'make the real world match' = "
             "kubelet and runtimes. If a student can derive where a feature "
             "sits from this sentence, the rest of the course is "
             "downhill.")

# 19 -- declarative --------------------------------------------------------
s = content(deck, K0, "Declarative vs. imperative")
rect(s, 0.55, 1.8, 5.9, 2.7, fill=ROSE_LT, shape=MSO_SHAPE.ROUNDED_RECTANGLE,
     radius=0.05)
text(s, 0.85, 1.96, 5.2, 0.3, "IMPERATIVE \u2014 DO THESE STEPS", size=10,
     bold=True, color=ROSE, spc=100)
bullets(s, 0.85, 2.35, 5.2, 1.9, [
    "`kubectl run web --image=nginx`",
    "`kubectl scale deploy web --replicas=3`",
    "You are the control loop. Drift survives.",
], size=12, color=INK2, gap=7)
rect(s, 6.85, 1.8, 5.9, 2.7, fill=TEAL_LT, shape=MSO_SHAPE.ROUNDED_RECTANGLE,
     radius=0.05)
text(s, 7.15, 1.96, 5.2, 0.3, "DECLARATIVE \u2014 THIS IS WHAT I WANT",
     size=10, bold=True, color=TEAL, spc=100)
bullets(s, 7.15, 2.35, 5.2, 1.9, [
    "`kubectl apply -f deployment.yaml`",
    "Re-run it as often as you like \u2014 idempotent",
    "The cluster closes the gap for you",
], size=12, color=INK2, gap=7)
rect(s, 0.55, 4.85, 12.2, 1.45, fill=SOFT, line=LINE,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
text(s, 0.85, 5.0, 11.6, 1.15,
     "**The thermostat analogy:** you set 21\u00b0C once. You do not tell it "
     "to open the valve. It compares the sensor to your target and acts "
     "\u2014 and keeps acting, because the room keeps changing.",
     size=14, color=INK2, line_spacing=1.2)
add_notes(s, "The thermostat is the cleanest analogy for reconciliation: "
             "you declare a target, the system measures and acts. Contrast "
             "with imperative: you are issuing each step, so the system has "
             "no idea what you actually wanted, and a reboot or manual edit "
             "leaves it drifting. Declarative also gives you a paper trail: "
             "the manifest is the intent. This is the foundation of GitOps "
             "later \u2014 git as the source of desired state.")

# 20 -- kind architecture ---------------------------------------------------
s = content(deck, "LAB SETUP  \u00b7  KIND", "kind: a cluster inside Docker")
text(s, 0.55, 1.55, 12.2, 0.35,
     "kind runs each Kubernetes node as a Docker container. Ours run in Ubuntu "
     "on WSL 2.",
     size=13, color=MUTED)
rect(s, 2.95, 1.95, 9.8, 4.35, fill=SOFT, line=LINE,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.04)
text(s, 3.15, 2.08, 9.4, 0.3,
     "UBUNTU ON WSL 2  \u00b7  DOCKER ENGINE  \u00b7  one container per node", size=9.5, bold=True,
     color=ACCENT, spc=110)
rect(s, 0.55, 2.65, 1.9, 0.95, fill=INK,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
text(s, 0.75, 2.78, 1.55, 0.3, "kubectl", size=13, bold=True, color=WHITE,
     font=MONO)
text(s, 0.75, 3.1, 1.55, 0.3, "your CLI", size=9, color=ACCENT_LT)
text(s, 0.55, 3.72, 1.9, 0.25, "context: kind-course", size=8, color=MUTED,
     font=MONO)
arrow_right(s, 2.48, 2.95, 0.4, h=0.28, color=ACCENT)
rect(s, 3.15, 2.5, 3.35, 3.45, fill=WHITE, line=LINE,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
text(s, 3.3, 2.62, 3.0, 0.28, "course-control-plane", size=10.5, bold=True,
     color=INK)
text(s, 3.3, 2.86, 3.0, 0.25, "control plane + node", size=8, color=MUTED)
cp = ["etcd", "kube-apiserver", "kube-scheduler",
      "kube-controller-manager", "kubelet", "containerd", "kube-proxy"]
y = 3.2
for name in cp:
    pill(s, 3.35, y, 2.95, 0.3, name, fill=SOFT, color=INK2, size=8.5,
         border=LINE)
    y += 0.36
workers = [("course-worker", 6.7), ("course-worker2", 9.7)]
for name, x in workers:
    rect(s, x, 2.5, 2.8, 3.45, fill=WHITE, line=LINE,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
    text(s, x + 0.15, 2.62, 2.5, 0.28, name, size=10.5, bold=True,
         color=INK)
    text(s, x + 0.15, 2.86, 2.5, 0.25, "worker node", size=8, color=MUTED)
    for j, comp in enumerate(("kubelet", "containerd", "kube-proxy")):
        pill(s, x + 0.15, 3.2 + j * 0.38, 2.5, 0.3, comp, fill=SOFT,
             color=INK2, size=8.5, border=LINE)
    text(s, x + 0.15, 4.4, 2.5, 0.25, "PODS", size=8, bold=True,
         color=FAINT, spc=100)
    for k in range(3):
        pod = rect(s, x + 0.15 + k * 0.72, 4.68, 0.62, 0.5,
                   fill=ACCENT_LT, shape=MSO_SHAPE.ROUNDED_RECTANGLE,
                   radius=0.2)
        shape_text(pod, "pod", size=7.5, color=ACCENT_DK)
text(s, 0.55, 6.45, 12.2, 0.4,
     "Each node is a Docker container. Inside it, kubelet \u2192 containerd "
     "\u2192 Pods; every container shares the WSL 2 kernel.", size=10.5,
     color=MUTED, align=PP_ALIGN.CENTER)
add_notes(s, "kind stands for Kubernetes IN Docker. It creates one Docker "
             "container per Kubernetes node, so the whole cluster is just a "
             "few containers in Ubuntu on WSL 2. The control-plane container "
             "runs etcd, the API server, the scheduler, and the controller "
             "manager as static Pods, plus kubelet and containerd. The worker "
             "containers run kubelet, containerd, and kube-proxy, and your "
             "Pods are nested inside them. kubectl talks to the API server "
             "through the kind-course context. It is real upstream "
             "Kubernetes, but it is for local development and CI, not "
             "production. The next exercise builds exactly this topology.")

# 21 -- exercise 0 setup ---------------------------------------------------
s = demo_slide(
    deck, "00", "10 MIN", "Set up kubectl, kind, and k9s",
    "exercises/00-set-up-kind.md",
    [
        "In Ubuntu, check your processor architecture.",
        "Install `kubectl` and verify its checksum.",
        "Install kind v0.33.0 and k9s v0.60.0 from their releases.",
        "Confirm all three run and Docker reports Ubuntu.",
    ],
    [
        "$ dpkg --print-architecture",
        "$ type kubectl kind k9s",
        "$ kind version",
        "$ kubectl version --client",
        "$ k9s version",
    ],
    label="EXERCISE BREAK",
)
add_notes(s, "Pause and install the tools before building anything. All three are "
             "single binaries that go in /usr/local/bin. Use the Linux "
             "versions inside Ubuntu: Windows builds use a different "
             "kubeconfig and will not see the cluster. The exercise file has "
             "the download commands, including the checksum step for kubectl. "
             "If a tool path starts with /mnt/c, the student is picking up a "
             "Windows copy. k9s is a terminal view of the cluster, useful once "
             "it exists. Docker from Module 0 must already work without "
             "sudo.")

# 22 -- exercise 1 kind cluster --------------------------------------------
s = demo_slide(
    deck, "01", "15 MIN", "Build a cluster with kind",
    "exercises/01-build-a-kind-cluster.md",
    [
        "In Ubuntu, verify Docker, kind, and kubectl.",
        "Create a three-node cluster from `kind-config.yaml`.",
        "Confirm three Ready nodes and the control-plane Pods.",
        "Keep this cluster for the rest of the module.",
    ],
    [
        "$ kind create cluster --name course \\",
        "    --config exercises/kind-config.yaml",
        "$ kubectl get nodes",
        "$ kubectl get pods -n kube-system",
    ],
    label="EXERCISE BREAK",
)
add_notes(s, "Pause and build the cluster. kind pulls a node image and starts "
             "three Docker containers: one control plane and two workers. "
             "When it finishes, kind writes a kubeconfig context named "
             "kind-course and switches to it. Verify three Ready nodes and the "
             "kube-system Pods. The first run takes a few minutes because it "
             "downloads the node image; later runs are faster. If Docker is "
             "not running, creation fails immediately. Keep this cluster for "
             "the rest of the module, and keep an Ubuntu terminal open so WSL "
             "does not stop it; delete it only after the last exercise.")

# =============================================================== PART 1 ====
s = section_slide(deck, "01", "The API is the Product",
              "Kubernetes has no shell, no privileged back door, and no "
              "separate admin interface. Every action \u2014 yours or a "
              "controller's \u2014 is an HTTP request to one server.",
              ["objects", "reconciliation", "the API server",
               "request flow", "groups & versions", "labels", "kubectl"])
add_notes(s, "Transition from 'why containers' to 'how the system thinks'. "
             "The claim to defend in this section: Kubernetes is an API with "
             "a scheduler attached, not a scheduler with an API. If students "
             "leave understanding that the API is the source of truth and "
             "everything else is a client, the rest of the module is "
             "mechanical.")

# 24 -- objects ------------------------------------------------------------
s = content(deck, K1, "Everything is an object")
bullets(s, 0.55, 1.8, 6.8, 4.8, [
    "A cluster is a database of **resources**: Pods, Services, Deployments, "
    "Nodes, Namespaces, and hundreds more.",
    "Every object carries a `kind`, a name, a **spec** (what you want) and "
    "a **status** (what is true right now).",
    "You never mutate the cluster directly \u2014 you create, update, and "
    "delete **objects**.",
    "`kubectl`, controllers, operators, and CI systems are all just "
    "**API clients**.",
    "The API is **typed and versioned**, and it publishes its own OpenAPI "
    "schema \u2014 which is why validation, completion, and server-side "
    "apply work.",
], size=15.5, gap=11)
code_block(s, 7.55, 1.85, 5.25, 4.4,
           "kind: Deployment\n"
           "metadata:\n"
           "  name: web\n"
           "  namespace: default\n"
           "spec:\n"
           "  replicas: 3          # desired\n"
           "  template: { ... }\n"
           "status:\n"
           "  replicas: 3          # observed\n"
           "  readyReplicas: 2     # not yet converged",
           size=11, label="the same object, two halves")
add_notes(s, "Kubernetes maintainers like to say the API is the product. "
             "There is no hidden configuration database: if something "
             "exists, it exists as an object you can GET. This is why "
             "kubectl, dashboards, operators, and GitOps tools are all "
             "peers \u2014 they speak the same HTTP API. Point out that "
             "spec and status live in the same object but are written by "
             "different actors: you write spec, the system writes status. "
             "That separation is enforced by the API.")

# 25 -- reconciliation -----------------------------------------------------
s = content(deck, K1, "Desired state meets observed state")
rect(s, 0.75, 2.05, 3.4, 1.5, fill=ACCENT_LT,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.07)
text(s, 0.95, 2.2, 3.0, 0.35, "DESIRED", size=10, bold=True, color=ACCENT_DK,
     spc=100)
text(s, 0.95, 2.55, 3.0, 0.8, "`spec.replicas: 3`\nwritten by you", size=12,
     color=INK2, line_spacing=1.15)
rect(s, 5.05, 2.05, 3.4, 1.5, fill=TEAL_LT,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.07)
text(s, 5.25, 2.2, 3.0, 0.35, "OBSERVED", size=10, bold=True, color=TEAL,
     spc=100)
text(s, 5.25, 2.55, 3.0, 0.8, "`status.replicas: 1`\nreported by nodes", size=12,
     color=INK2, line_spacing=1.15)
arrow_right(s, 3.95, 2.55, w=0.85, h=0.45, color=MUTED)
rect(s, 8.85, 1.95, 3.75, 1.7, fill=INK, shape=MSO_SHAPE.ROUNDED_RECTANGLE,
     radius=0.06)
text(s, 9.1, 2.1, 3.3, 0.3, "CONTROLLER", size=9.5, bold=True, color=ACCENT_LT,
     spc=110)
text(s, 9.1, 2.42, 3.3, 1.1,
     "compares them, then acts:\ncreate 2 pods \u2192 loops again",
     size=11.5, color=WHITE, line_spacing=1.15)
bullets(s, 0.75, 4.1, 12.0, 2.5, [
    "Controllers do not react once \u2014 they **reconcile continuously**, "
    "forever.",
    "**Level-triggered, not edge-triggered:** they compare full state, so a "
    "missed event or a crashed controller does not corrupt anything.",
    "Reconciliation is **idempotent**: running it twice changes nothing the "
    "second time.",
], size=14.5, gap=9)
add_notes(s, "Define reconciliation precisely: fetch desired from spec, "
             "observe actual, compute the difference, take an action, "
             "repeat. The level-triggered point matters: Kubernetes does not "
             "rely on receiving every event exactly once \u2014 it re-reads "
             "reality, so lost events are harmless. Contrast with "
             "edge-triggered systems where a missed message means permanent "
             "drift. This is also why deleting a pod 'just works': the "
             "controller sees fewer than desired and creates another.")

# 26 -- api server ---------------------------------------------------------
s = content(deck, K1, "The API server is the front door")
steps = [
    ("1", "Authentication", "Who is this? TLS client certs, tokens, OIDC."),
    ("2", "Authorization", "May they do it? RBAC rules, usually."),
    ("3", "Admission", "Mutating and validating webhooks may rewrite or "
     "reject the object."),
    ("4", "Validation + storage", "Schema check, then persist to etcd."),
]
y = 1.9
for num, name, detail in steps:
    num_badge(s, 0.7, y + 0.08, 0.5, num, fill=ACCENT, size=13)
    text(s, 1.45, y, 5.1, 0.35, name, size=15, bold=True, color=INK)
    text(s, 1.45, y + 0.38, 5.1, 0.5, detail, size=11, color=MUTED,
         line_spacing=1.1)
    y += 1.05
rect(s, 7.1, 1.95, 5.6, 3.3, fill=SOFT, line=LINE,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
text(s, 7.35, 2.1, 5.1, 0.3, "PROPERTIES THAT MATTER", size=9.5, bold=True,
     color=ACCENT, spc=110)
bullets(s, 7.35, 2.5, 5.1, 2.6, [
    "**Only** the API server talks to etcd.",
    "It is **stateless**: run three or more behind a load balancer.",
    "It serves a **watch cache**, so thousands of controllers and kubelets "
    "can stream changes efficiently.",
], size=11, color=INK2, gap=7)
text(s, 0.7, 6.3, 12.0, 0.4,
     "No component bypasses this path \u2014 not even the scheduler.",
     size=12.5, italic=True, color=ACCENT_DK)
add_notes(s, "Walk the four gates in order; this is the sequence any "
             "production incident traces through. Authentication answers "
             "who; authorization answers whether; admission is where "
             "policy engines (OPA, Kyverno) and defaults live; validation "
             "and storage finish the job. Emphasise that the API server is "
             "stateless \u2014 etcd is the only stateful piece \u2014 which "
             "is why you can scale it and why etcd backups are the real "
             "backups.")

# 27 -- request journey ----------------------------------------------------
s = content(deck, K1, "A request's journey")
b1 = rect(s, 0.55, 2.3, 2.3, 1.15, fill=WHITE, line=LINE,
          shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
text(s, 0.75, 2.45, 1.9, 0.3, "kubectl", size=14, bold=True, color=INK)
text(s, 0.75, 2.8, 1.95, 0.5, "your laptop\n(kubeconfig)", size=9.5,
     color=MUTED, line_spacing=1.1)
arrow_right(s, 2.95, 2.72, w=0.7, h=0.32)
b2 = rect(s, 3.75, 1.95, 3.0, 1.85, fill=ACCENT_LT, line=ACCENT,
          line_w=1.2, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
text(s, 4.0, 2.12, 2.5, 0.3, "kube-apiserver", size=14, bold=True,
     color=ACCENT_DK)
text(s, 4.0, 2.5, 2.55, 1.2,
     "authn \u00b7 authz\nadmission \u00b7 validation", size=10, color=INK2,
     line_spacing=1.2)
arrow_right(s, 6.85, 2.72, w=0.65, h=0.32)
b3 = rect(s, 7.6, 2.35, 2.5, 1.1, fill=TEAL_LT, line=TEAL,
          shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
text(s, 7.8, 2.5, 2.1, 0.3, "etcd", size=14, bold=True, color=TEAL)
text(s, 7.8, 2.83, 2.15, 0.5, "the only durable\nstate", size=9.5, color=MUTED,
     line_spacing=1.1)
text(s, 10.35, 2.45, 2.5, 0.9, "every change is\npersisted here first",
     size=10, color=MUTED, line_spacing=1.15)
text(s, 3.75, 4.0, 3.0, 0.3, "watch streams", size=9, bold=True,
     color=ACCENT, spc=100, align=PP_ALIGN.CENTER)
arrow_down(s, 5.1, 4.35, w=0.3, h=0.45, color=ACCENT)
watchers = [
    ("kube-scheduler", "watches unscheduled pods", 3.4, 2.0, PURPLE_LT, PURPLE),
    ("controllers", "watch objects they own", 5.55, 2.0, AMBER_LT, AMBER),
    ("kubelet", "watches pods for its node", 7.7, 1.9, TEAL_LT, TEAL),
]
for name, detail, x, w, fill, line_c in watchers:
    rect(s, x, 4.9, w, 0.95, fill=fill, line=line_c,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
    text(s, x + 0.15, 5.02, w - 0.3, 0.3, name, size=10.5, bold=True,
         color=INK)
    text(s, x + 0.15, 5.32, w - 0.3, 0.45, detail, size=8.5, color=MUTED,
         line_spacing=1.05)
code_block(s, 0.55, 5.85, 12.2, 0.95,
           "POST /apis/apps/v1/namespaces/default/deployments   "
           "Content-Type: application/json", size=9.5)
add_notes(s, "Trace one write end to end: kubectl reads kubeconfig, does "
             "discovery, sends HTTPS/JSON, the API server runs its gates and "
             "writes to etcd, then the object becomes visible in the watch "
             "cache. Everything downstream is a watcher: scheduler, "
             "controllers, kubelets. Note the URL shape \u2014 group, "
             "version, namespace, resource \u2014 because the next slide "
             "decomposes it. Also: reads are served from the watch cache, "
             "which is why GETs scale.")

# 28 -- groups versions ----------------------------------------------------
s = content(deck, K1, "Groups, versions, and kinds")
bullets(s, 0.55, 1.8, 6.7, 4.8, [
    "`apiVersion` identifies **group + version**: `apps/v1`, `batch/v1`, "
    "`networking.k8s.io/v1`.",
    "The original **core group has no name** \u2014 just `v1` (Pods, "
    "Services, ConfigMaps).",
    "**Kind** is the object type (`Deployment`); the **resource** is its "
    "plural (`deployments`).",
    "Stability channels: **alpha** (off by default), **beta** (on, may "
    "change), **stable** (GA, General Availability).",
    "The same kind can exist in several versions; the server converts "
    "between them.",
], size=14.5, gap=10)
rows = [
    ["apiVersion", "Common objects"],
    ["v1", "Pod, Service, ConfigMap"],
    ["apps/v1", "Deployment, ReplicaSet"],
    ["batch/v1", "Job, CronJob"],
    ["networking.k8s.io/v1", "Ingress, NetworkPolicy"],
    ["rbac.authorization.k8s.io/v1", "Role, RoleBinding"],
]
table(s, 7.45, 1.95, 5.35, rows, [2.5, 2.85], row_h=0.52, size=10)
text(s, 7.45, 5.35, 5.35, 0.8,
     "YAML you copy from the internet is the most common source of "
     "version errors \u2014 always check `apiVersion`.",
     size=10.5, color=MUTED, line_spacing=1.15)
add_notes(s, "This slide answers 'why does apiVersion change all the time?' "
             "Groups are ownership boundaries: apps owns workloads, batch "
             "owns run-to-completion work, networking owns ingress. Versions "
             "are contracts: Deployments famously moved apps/v1beta1 \u2192 "
             "v1 in 1.9 before v1beta2 was retired later. Alpha/beta/GA "
             "map to support guarantees. Resource vs kind: you GET "
             "`deployments`, but the object says `kind: Deployment`.")

# 29 -- discovery ----------------------------------------------------------
s = content(deck, K1, "The API documents itself")
code_block(s, 0.55, 1.9, 7.3, 4.5,
           "# what kinds does this cluster serve?\n"
           "$ kubectl api-resources\n\n"
           "# which versions of Deployment?\n"
           "$ kubectl api-versions | grep apps\n\n"
           "# built-in docs, straight from the schema\n"
           "$ kubectl explain deployment\n"
           "$ kubectl explain deployment.spec.strategy\n\n"
           "# the raw OpenAPI document\n"
           "$ kubectl get --raw /openapi/v2 | jq '.paths | keys[0:5]'",
           size=11, label="terminal")
text(s, 8.15, 1.95, 4.5, 0.3, "WHY THIS MATTERS", size=9.5, bold=True,
     color=ACCENT, spc=110)
bullets(s, 8.15, 2.35, 4.5, 3.9, [
    "The schema is **authoritative**: it validates manifests and powers "
    "editor completion.",
    "`explain` works offline against the server's published schema \u2014 "
    "no internet docs needed.",
    "Every CRD and operator shows up in `api-resources` too.",
    "When in doubt, ask the cluster, not a blog post.",
], size=12, color=INK2, gap=9)
add_notes(s, "Teach the habit: the cluster is its own documentation. "
             "api-resources lists every kind, including CRDs installed by "
             "operators, with short names and whether it is namespaced. "
             "explain walks the schema field by field, which is faster than "
             "searching the docs and always matches your cluster's version. "
             "The OpenAPI endpoint is what kubectl, dashboards, and "
             "validating tools consume.")

# 30 -- manifest anatomy ---------------------------------------------------
s = content(deck, K1, "Anatomy of a manifest")
code_block(s, 0.55, 1.8, 6.9, 4.75,
           "apiVersion: apps/v1\n"
           "kind: Deployment\n"
           "metadata:\n"
           "  name: web\n"
           "  labels:\n"
           "    app: web\n"
           "spec:\n"
           "  replicas: 3\n"
           "  selector:\n"
           "    matchLabels:\n"
           "      app: web\n"
           "  template:\n"
           "    metadata:\n"
           "      labels:\n"
           "        app: web\n"
           "    spec:\n"
           "      containers:\n"
           "        - name: web\n"
           "          image: nginx:1.25",
           size=10, label="deployment.yaml")
labels = [
    ("apiVersion + kind", "What kind of object am I describing?", ACCENT),
    ("metadata", "Identity: name, namespace, labels.", TEAL),
    ("spec", "Desired state \u2014 the only part you write.", PURPLE),
    ("status", "Reality, written by the system. Never yours.", AMBER),
]
y = 1.9
for name, body, color in labels:
    rect(s, 7.7, y, 5.1, 1.0, fill=SOFT, line=LINE,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
    rect(s, 7.7, y, 0.07, 1.0, fill=color)
    text(s, 7.95, y + 0.14, 4.6, 0.3, name, size=12, bold=True, color=INK)
    text(s, 7.95, y + 0.47, 4.6, 0.45, body, size=10.2, color=MUTED,
         line_spacing=1.05)
    y += 1.17
add_notes(s, "Walk the YAML top to bottom. The four blocks are always the "
             "same shape, for every object in Kubernetes. Note the nested "
             "pod template: a Deployment does not run containers itself, it "
             "describes Pods and lets a controller create them. Also point "
             "out selector.matchLabels must match template labels or the "
             "Deployment will be rejected \u2014 a classic first error. "
             "And status never appears in what you write; `kubectl get -o "
             "yaml` shows it because the server merges it in.")

# 31 -- labels -------------------------------------------------------------
s = content(deck, K1, "Labels: how objects find each other")
bullets(s, 0.55, 1.8, 6.9, 4.7, [
    "Labels are **key=value pairs** attached to every object: `app=web`, "
    "`tier=frontend`, `env=prod`.",
    "**Selectors** are queries over labels: `app=web`, `tier in "
    "(frontend,edge)`.",
    "Controllers manage objects **by selector, not by name** \u2014 this is "
    "the glue of the whole system.",
    "`kubectl get pods -l app=web` uses exactly the same mechanism.",
    "**Names identify one object; labels group many.**",
], size=15, gap=12)
code_block(s, 7.6, 1.85, 5.2, 3.2,
           "metadata:\n"
           "  labels:\n"
           "    app: web\n"
           "    tier: frontend\n"
           "spec:\n"
           "  selector:\n"
           "    matchLabels:\n"
           "      app: web",
           size=10.5, label="the join key")
rect(s, 7.6, 5.25, 5.2, 1.2, fill=AMBER_LT,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
text(s, 7.82, 5.4, 4.8, 0.95,
     "**Consequence:** overlapping selectors mean two controllers fight "
     "over the same pods. Labels are an API contract.",
     size=10.8, color=INK2, line_spacing=1.12)
add_notes(s, "Labels are the most important 'small' concept in Kubernetes: "
             "Deployments select pods, Services select pods, NetworkPolicies "
             "select pods, and kubectl queries everything by label. Explain "
             "why selectors rather than names: names are unique, but "
             "controllers need to own a set, and the set changes as pods are "
             "replaced. Warn about overlap: if a Service selects "
             "app=web and two Deployments both label themselves app=web, the "
             "Service quietly routes to both.")

# 32 -- annotations --------------------------------------------------------
s = content(deck, K1, "Annotations: metadata, not identity")
bullets(s, 0.55, 1.8, 6.9, 4.8, [
    "Also key=value \u2014 but **never used for selection**.",
    "For tooling and humans: ingress behaviour, config checksums, image "
    "provenance, last-applied config.",
    "Values can be **free-form**, even JSON blobs.",
    "**Labels answer \u201cwhich objects?\u201d Annotations answer \u201cwhat "
    "about this object?\u201d**",
], size=15.5, gap=14)
code_block(s, 7.6, 1.85, 5.2, 3.9,
           "metadata:\n"
           "  annotations:\n"
           "    nginx.ingress.kubernetes.io/\n"
           "      rewrite-target: /\n"
           "    kubectl.kubernetes.io/\n"
           "      last-applied-configuration: >\n"
           "      {\"apiVersion\":\"apps/v1\", ...}\n"
           "    prometheus.io/scrape: \"true\"",
           size=10.5, label="examples")
add_notes(s, "Annotations look like labels but serve a different purpose: "
             "they are opaque metadata for controllers and external tools. "
             "The `kubectl.kubernetes.io/last-applied-configuration` example "
             "is worth pointing out because it explains how `kubectl apply` "
             "computes diffs. Ingress controllers use annotations heavily "
             "for behaviour that was never put in the Ingress spec. Rule of "
             "thumb: if a selector should be able to find the object by it, "
             "it is a label; otherwise an annotation.")

# 33 -- kubectl is a client ------------------------------------------------
s = content(deck, K1, "kubectl is just an API client")
code_block(s, 0.55, 1.85, 7.4, 4.55,
           "$ kubectl -v=8 get pods\n"
           "I1210 10:32:01  GET https://10.0.0.1:6443/api/v1/\n"
           "    namespaces/default/pods?limit=500\n\n"
           "$ kubectl proxy &\n"
           "$ curl -s localhost:8001/api/v1/namespaces/\n"
           "    default/pods | jq -r '.items[].metadata.name'\n\n"
           "$ kubectl get --raw /apis/apps/v1",
           size=10.5, label="terminal")
text(s, 8.25, 1.9, 4.4, 0.3, "WHAT KUBECTL DOES", size=9.5, bold=True,
     color=ACCENT, spc=110)
bullets(s, 8.25, 2.3, 4.4, 3.6, [
    "Reads `kubeconfig`: server URL, credentials, context.",
    "Discovers resources and their schemas.",
    "Sends HTTPS REST calls.",
    "Formats the response \u2014 nothing more.",
    "`--dry-run=server` runs validation through the real API without "
    "persisting.",
], size=11, color=INK2, gap=7)
text(s, 0.55, 6.5, 12.2, 0.35,
     "If kubectl can do it, any HTTP client with the right token can.",
     size=11.5, italic=True, color=MUTED, align=PP_ALIGN.CENTER)
add_notes(s, "Demonstrate `-v=8` live if possible: it prints the actual HTTP "
             "requests. `kubectl proxy` lets you curl the API with your "
             "kubeconfig credentials, which is a great way to demystify it. "
             "The takeaway: kubectl has no special powers. Everything it "
             "does is available to any client with credentials \u2014 which "
             "is why operators and CI systems are possible. Exercise 02 "
             "repeats the HTTP view with `-v=8` and a raw API call.")

# 34 -- exercise 2 api tour ------------------------------------------------
s = demo_slide(
    deck, "02", "12 MIN", "Tour the API with kubectl",
    "exercises/02-tour-the-api.md",
    [
        "List API groups and resources.",
        "Explain a resource and read its schema.",
        "Apply a Pod manifest and watch it start.",
        "Inspect the object, its events, and its logs.",
    ],
    [
        "$ kubectl api-resources",
        "$ kubectl explain pod.spec",
        "$ kubectl apply -f exercises/manifests/pod.yaml",
        "$ watch kubectl get pod -n demo",
    ],
    label="EXERCISE BREAK",
)
add_notes(s, "Pause and use the cluster. `kubectl api-resources` shows the "
             "discovery surface, and `kubectl explain` reads the OpenAPI "
             "schema behind a resource. Applying the Pod walks through the "
             "whole path: the API server persists it, the scheduler assigns "
             "a node, the kubelet pulls the image, and the container starts. "
             "Have students inspect the object with `-o yaml` and find "
             "`metadata.uid`, `spec`, `status`, and the assigned node. The "
             "manifest creates the `demo` namespace; keep it for the later "
             "exercises, and delete only the Pod if you need to reset.")

# =============================================================== PART 2 ====
s = section_slide(deck, "02", "Inside the Cluster",
              "The control plane decides. The nodes execute. Between them "
              "run the loops that turn YAML into running containers.",
              ["topology", "control plane", "kubelet", "CRI",
               "scheduler", "networking", "health"])
add_notes(s, "Transition from the model to the machinery. This is where "
             "the abstract control loop becomes concrete components with "
             "names: etcd stores, the API server accepts, the scheduler "
             "places, the kubelet executes. Keep repeating the division of "
             "labour \u2014 one job per component \u2014 because it is the "
             "key to debugging later.")

# 36 -- topology -----------------------------------------------------------
s = content(deck, K2, "Cluster topology")
rect(s, 0.55, 1.85, 4.1, 4.55, fill=INK, shape=MSO_SHAPE.ROUNDED_RECTANGLE,
     radius=0.04)
text(s, 0.8, 1.98, 3.6, 0.3, "CONTROL PLANE", size=9.5, bold=True,
     color=ACCENT_LT, spc=130)
cp = ["etcd", "kube-apiserver", "kube-scheduler", "kube-controller-manager"]
y = 2.4
for name in cp:
    pill(s, 0.82, y, 3.55, 0.55, name, fill=INK2, color=WHITE, size=10.5,
         border=RGBColor(0x33, 0x41, 0x55))
    y += 0.68
text(s, 0.8, 5.55, 3.6, 0.7,
     "Can run as 1 node (dev) or 3\u20135 for HA.", size=9.5, color=MUTED,
     line_spacing=1.1)
arrow_right(s, 4.875, 4.0, w=0.45, h=0.3, color=ACCENT)
text(s, 4.65, 3.55, 0.9, 0.4, "HTTPS\n+ watch", size=8.5, color=MUTED,
     align=PP_ALIGN.CENTER, line_spacing=1.1)
nodes = [
    ("node-1", ["kubelet", "containerd", "kube-proxy"], "10.244.1.0/24"),
    ("node-2", ["kubelet", "containerd", "kube-proxy"], "10.244.2.0/24"),
    ("node-3", ["kubelet", "cri-o", "kube-proxy"], "10.244.3.0/24"),
]
x = 5.55
for name, comps, cidr in nodes:
    rect(s, x, 1.85, 2.45, 4.55, fill=SOFT, line=LINE,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.04)
    text(s, x + 0.18, 1.98, 2.1, 0.3, name, size=13, bold=True, color=INK)
    text(s, x + 0.18, 2.28, 2.15, 0.25, cidr, size=8.5, color=MUTED,
         font=MONO)
    y = 2.65
    for comp in comps:
        pill(s, x + 0.18, y, 2.1, 0.42, comp, fill=WHITE, color=INK2,
             size=9.5, border=LINE)
        y += 0.52
    text(s, x + 0.18, y + 0.1, 2.1, 0.25, "pods", size=8.5, bold=True,
         color=FAINT)
    for j in range(2):
        rect(s, x + 0.18 + j * 0.55, y + 0.4, 0.45, 0.45, fill=ACCENT_LT,
             shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.2)
    x += 2.6
text(s, 0.55, 6.55, 12.2, 0.4,
     "Every node runs an agent, a runtime, and a proxy. Only the control "
     "plane talks to etcd.", size=10, color=MUTED, align=PP_ALIGN.CENTER)
add_notes(s, "Draw the mental picture: a cluster is a control plane plus "
             "worker nodes, connected by the API. The control plane is the "
             "brain; workers are hands. Note that the control plane can be "
             "multiple nodes for HA \u2014 etcd needs an odd number for "
             "quorum. On managed Kubernetes (EKS, GKE, AKS) you never see "
             "these components; in our lab, kind runs them as containers in "
             "Ubuntu on WSL 2. Same architecture either way.")

# 37 -- control plane components -------------------------------------------
s = content(deck, K2, "The control plane components")
comps = [
    ("etcd", "The only persistent state. A Raft-backed KV store. Back it "
     "up or lose the cluster.", TEAL),
    ("kube-apiserver", "Front door. Auth, admission, validation, REST. "
     "Stateless \u2014 scale it horizontally.", ACCENT),
    ("kube-scheduler", "Assigns pending pods to nodes. Writes nodeName and "
     "nothing else.", PURPLE),
    ("kube-controller-manager", "Runs the built-in loops: deployments, "
     "replicasets, nodes, jobs.", AMBER),
]
for i, (name, body, color) in enumerate(comps):
    r, c = divmod(i, 2)
    x = 0.55 + c * 6.2
    y = 1.9 + r * 2.15
    rect(s, x, y, 5.95, 1.9, fill=SOFT, line=LINE,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
    rect(s, x, y, 0.07, 1.9, fill=color)
    text(s, x + 0.25, y + 0.2, 5.4, 0.35, name, size=14.5, bold=True,
         color=INK, font=MONO)
    text(s, x + 0.25, y + 0.7, 5.4, 1.0, body, size=11.5, color=MUTED,
         line_spacing=1.15)
text(s, 0.55, 6.35, 12.2, 0.4,
     "Optional: cloud-controller-manager connects nodes, routes, and load "
     "balancers to a cloud provider.", size=10, color=MUTED,
     align=PP_ALIGN.CENTER)
add_notes(s, "Four components, four jobs. etcd: the source of truth; if it "
             "is lost, the cluster is lost \u2014 which is why managed "
             "services handle backups for you and self-hosted clusters must "
             "schedule them. API server: stateless, so you can run several. "
             "Scheduler: only decides placement, never starts anything. "
             "Controller-manager: one process running dozens of loops "
             "(deployment, replicaset, node, job, endpoints...). Mention "
             "that 'master' was renamed to 'control plane' in 2020.")

# 38 -- worker node --------------------------------------------------------
s = content(deck, K2, "Inside a worker node")
rect(s, 0.55, 1.85, 7.6, 4.75, fill=SOFT, line=LINE,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.03)
text(s, 0.8, 1.98, 4.0, 0.3, "WORKER NODE", size=9.5, bold=True, color=ACCENT,
     spc=130)
node_comps = [
    ("kubelet", "The node's agent. Watches the API for pods assigned here, "
     "drives the runtime, runs probes.", ACCENT, 0.8, 2.4, 3.5, 1.35),
    ("container runtime", "containerd or CRI-O. Pulls images, creates "
     "sandboxes, starts containers.", TEAL, 4.45, 2.4, 3.45, 1.35),
    ("kube-proxy", "Programs iptables/nftables so ClusterIPs reach pods on "
     "this node.", PURPLE, 0.8, 3.9, 3.5, 1.35),
    ("CNI plugin", "Assigns pod IPs and routes traffic between nodes.", AMBER,
     4.45, 3.9, 3.45, 1.35),
]
for name, body, color, x, y, w, h in node_comps:
    rect(s, x, y, w, h, fill=WHITE, line=LINE,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
    rect(s, x, y, 0.07, h, fill=color)
    text(s, x + 0.2, y + 0.12, w - 0.4, 0.3, name, size=11.5, bold=True,
         color=INK)
    text(s, x + 0.2, y + 0.5, w - 0.38, 0.75, body, size=8.8, color=MUTED,
         line_spacing=1.05)
pill(s, 0.8, 5.45, 7.05, 0.5, "pods \u2014 ordinary Linux processes, in "
     "their own namespaces", fill=ACCENT_LT, color=ACCENT_DK, size=9.5)
bullets(s, 8.5, 1.95, 4.25, 4.3, [
    "One kubelet per node, running as a systemd service.",
    "The kubelet **does not schedule** \u2014 it only runs what the "
    "scheduler assigned.",
    "It reports node conditions and pod status back to the API server.",
    "If the kubelet dies, pods keep running \u2014 but nobody is watching "
    "them.",
], size=11.5, color=INK2, gap=10)
add_notes(s, "The worker node is simpler than people expect: kubelet, a "
             "runtime, kube-proxy, and a CNI plugin. The kubelet is the only "
             "long-running Kubernetes process on the node and the only one "
             "that talks to the API server. Important nuance: if the kubelet "
             "crashes, existing containers keep running (they are just "
             "processes) but status reporting stops and the node eventually "
             "goes NotReady. That distinction impresses interviewers.")

# 39 -- apply end to end ---------------------------------------------------
s = content(deck, K2, "kubectl apply, end to end")
# The steps live in make_apply_gif.py; rerun it after changing them.
gif = s.shapes.add_picture(
    str(Path(__file__).parent / "assets" / "apply-end-to-end.gif"),
    Inches(0.55), Inches(1.65), width=Inches(12.2))
gif._element.nvPicPr.cNvPr.set(
    "descr", "Animation of kubectl apply in eight steps: kubectl, API "
    "server, etcd, controllers, scheduler, kubelet, containerd, runc, "
    "and status.")
text(s, 0.55, 6.7, 12.2, 0.35,
     "This single flow is the backbone of everything that follows.",
     size=10.5, italic=True, color=MUTED, align=PP_ALIGN.CENTER)
add_notes(s, "This is the slide to slow down on. Trace the manifest through "
             "the system: two controllers chain (Deployment creates "
             "ReplicaSet; ReplicaSet creates Pods), then the scheduler binds, "
             "then the kubelet executes. Point out that no component does "
             "more than one job \u2014 that is the design. Also note the "
             "two different kinds of 'creation': controllers create new "
             "objects via the API, while kubelet creates Linux processes. "
             "Ask students to reproduce this from memory; it is the "
             "backbone of debugging later. The animation plays by itself "
             "in the slide show and loops; each step holds for about three "
             "seconds.")

# 40 -- scheduler ----------------------------------------------------------
s = content(deck, K2, "The scheduler: where pods land")
bullets(s, 0.55, 1.8, 6.9, 4.8, [
    "Two phases: **filter** (which nodes are feasible?), then **score** "
    "(which is best?).",
    "Feasibility checks **requests**, taints and tolerations, affinity, "
    "topology spread.",
    "Scoring prefers least-allocated nodes, image locality, and balance "
    "across zones.",
    "The scheduler only writes `nodeName`. It never talks to the node.",
    "No feasible node \u2192 the Pod stays **Pending**. `kubectl describe "
    "pod` says why.",
], size=14.5, gap=10)
rect(s, 7.6, 1.9, 5.2, 1.75, fill=AMBER_LT,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
text(s, 7.82, 2.04, 4.8, 0.3, "THE #1 BEGINNER BUG", size=9, bold=True,
     color=AMBER, spc=110)
text(s, 7.82, 2.38, 4.8, 1.15,
     "A Pod requests more CPU or memory than any node has \u2014 or has no "
     "`resources` block at all and the node is already full.",
     size=10.8, color=INK2, line_spacing=1.12)
code_block(s, 7.6, 3.9, 5.2, 2.55,
           "$ kubectl get pod web-0 -o wide\n"
           "$ kubectl describe pod web-0\n"
           "  Events:\n"
           "    Warning  FailedScheduling\n"
           "    0/3 nodes available:\n"
           "      3 Insufficient cpu",
           size=9.5, label="diagnosing Pending")
add_notes(s, "Scheduling is a two-pass algorithm: filter removes impossible "
             "nodes, score ranks the rest. Requests are the currency \u2014 "
             "the scheduler reserves requested amounts, not actual usage, "
             "which is why setting no requests lets the node overcommit. "
             "Taints repel pods; tolerations allow them. Affinity is "
             "attraction. The scheduler's only output is the nodeName "
             "field; everything else is the kubelet's job.")

# 41 -- taints, tolerations, affinity --------------------------------------
s = content(deck, K2, "Taints, tolerations, and affinity")
text(s, 0.55, 1.5, 12.2, 0.35,
     "Rules that steer which Pods can, or should, land on which nodes.",
     size=13, color=MUTED)
table(s, 0.55, 2.0, 12.2, [
    ["Term", "Set on", "What it does", "Example"],
    ["Taint", "Node", "Keeps Pods away unless they tolerate it",
     "Reserve a node for GPU work"],
    ["Toleration", "Pod", "Allows a Pod onto a tainted node",
     "The GPU job may run there"],
    ["Affinity", "Pod", "Attracts a Pod to certain nodes or Pods",
     "Run on nodes with SSDs"],
    ["Anti-affinity", "Pod", "Keeps Pods apart from each other",
     "Spread 3 replicas over 3 nodes"],
], [2.0, 1.1, 5.0, 4.1], row_h=0.46, size=12, header_size=11)
code_block(s, 0.55, 4.6, 6.6, 1.35,
           "# taint a node: no new Pods without a toleration\n"
           "$ kubectl taint nodes node-1 gpu=true:NoSchedule\n"
           "# remove it again (note the trailing dash)\n"
           "$ kubectl taint nodes node-1 gpu=true:NoSchedule-",
           size=10.5)
text(s, 7.5, 4.65, 5.25, 1.3,
     "**A toleration only grants permission.** It does not send the Pod to "
     "that node. To dedicate a node, use a taint and toleration to keep "
     "others off, and node affinity to bring your Pods to it.",
     size=13, color=INK2, line_spacing=1.15)
add_notes(s, "Use a bouncer and a guest list. A taint is the bouncer on a "
             "node, turning Pods away. A toleration is the Pod's pass to get "
             "past, but holding a pass does not make anyone go to that club. "
             "Affinity is the Pod's own preference about where to go. It can "
             "be required or preferred; anti-affinity keeps replicas on "
             "separate nodes so one failure does not take them all. The "
             "control-plane node usually carries a taint, which is why your "
             "Pods land on the workers.")

# 42 -- kubelet ------------------------------------------------------------
s = content(deck, K2, "The kubelet: the node's agent")
bullets(s, 0.55, 1.8, 6.9, 4.8, [
    "Watches the API for Pods whose `spec.nodeName` is this node.",
    "Sync loop: for each pod, ask the **CRI** to create, update, or delete "
    "containers.",
    "Mounts volumes, sets up DNS, applies cgroup limits.",
    "Runs **probes**: liveness (restart), readiness (remove from Service), "
    "startup (delay other probes).",
    "Reports pod status and **Node conditions** back to the API server.",
], size=14.5, gap=10)
code_block(s, 7.6, 1.9, 5.2, 3.5,
           "apiVersion: v1\n"
           "kind: Pod\n"
           "metadata:\n"
           "  name: web\n"
           "spec:\n"
           "  nodeName: node-2      # set by scheduler\n"
           "  containers:\n"
           "    - name: web\n"
           "      image: nginx:1.25\n"
           "      livenessProbe:\n"
           "        httpGet: { path: /, port: 80 }",
           size=9.8, label="what the kubelet consumes")
text(s, 7.6, 5.6, 5.2, 0.85,
     "The kubelet is the only Kubernetes component on a node that talks to "
     "the API server.", size=10.5, color=MUTED, line_spacing=1.15)
add_notes(s, "The kubelet is the node's supervisor. It does not decide "
             "anything \u2014 it executes what the scheduler already placed. "
             "The probes deserve emphasis because they are the most common "
             "production-tuning topic: liveness failures cause restarts, "
             "readiness failures remove the pod from Service endpoints "
             "without restarting it, and startup probes protect slow-booting "
             "apps from being killed early. The kubelet also reports node "
             "conditions and resource pressure.")

# -- from API server to container -----------------------------------------
s = content(deck, K2, "From API server to running container")
chain = [
    ("API server", "stores the Pod's desired state", ACCENT, 0.55),
    ("kubelet", "the node's agent", ACCENT, 3.1),
    ("containerd", "pulls images, manages containers", TEAL, 5.65),
    ("runc", "creates the container process", TEAL, 8.2),
    ("container", "your app, running", PURPLE, 10.75),
]
for name, desc, color, x in chain:
    rect(s, x, 2.35, 2.0, 1.25, fill=WHITE, line=color,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
    text(s, x + 0.1, 2.5, 1.8, 0.3, name, size=14, bold=True, color=INK,
         align=PP_ALIGN.CENTER)
    text(s, x + 0.1, 2.9, 1.8, 0.55, desc, size=10, color=MUTED,
         align=PP_ALIGN.CENTER, line_spacing=1.05)
rect(s, 2.62, 2.84, 0.41, 0.27, fill=MUTED, shape=MSO_SHAPE.LEFT_RIGHT_ARROW)
for x in (5.17, 7.72, 10.27):
    arrow_right(s, x, 2.84, w=0.41, h=0.27)
for label, x in (("HTTPS", 2.4), ("CRI", 4.95)):
    text(s, x, 2.0, 0.85, 0.28, label, size=10.5, bold=True,
         color=ACCENT_DK, align=PP_ALIGN.CENTER)
text(s, 0.55, 3.75, 2.0, 0.28, "control plane", size=10.5, color=MUTED,
     align=PP_ALIGN.CENTER)
text(s, 3.1, 3.75, 2.0, 0.28, "on every node", size=10.5, color=MUTED,
     align=PP_ALIGN.CENTER)
rect(s, 6.52, 3.7, 0.27, 0.41, fill=MUTED, shape=MSO_SHAPE.UP_ARROW)
rect(s, 5.4, 4.2, 2.5, 0.8, fill=SOFT, line=LINE,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
text(s, 5.5, 4.3, 2.3, 0.65, "**crictl**\ndebugging on the node", size=11,
     color=INK2, align=PP_ALIGN.CENTER, line_spacing=1.1)
bullets(s, 0.55, 5.35, 12.2, 1.4, [
    "The kubelet watches the API server for Pods assigned to its node.",
    "It asks the runtime, through **CRI**, to create the containers.",
    "It reports Pod status back. The API server never talks to the runtime.",
], size=13.5, color=INK2, gap=6)
add_notes(s, "Follow one Pod from left to right. The API server only stores "
             "what should exist. The kubelet on the chosen node sees the Pod "
             "and asks containerd, over CRI, to make it real. containerd pulls "
             "the image and uses runc to start the process. The kubelet then "
             "reports status back the other way. CRI-O can take the place of "
             "containerd. When you need to see what the runtime sees, run "
             "crictl on the node.")

# 43 -- probes -------------------------------------------------------------
s = content(deck, K2, "Probes: how the kubelet checks health")
text(s, 0.55, 1.5, 12.2, 0.35,
     "The kubelet runs these checks against each container that defines them.",
     size=13, color=MUTED)
table(s, 0.55, 2.0, 7.4, [
    ["Probe", "Question", "If it keeps failing"],
    ["startup", "Has the app finished starting?",
     "Container is restarted"],
    ["readiness", "Can it take traffic now?",
     "Removed from Service endpoints"],
    ["liveness", "Is it still working?", "Container is restarted"],
], [1.4, 3.0, 3.0], row_h=0.55, size=12, header_size=11)
code_block(s, 8.15, 2.0, 4.6, 3.9,
           "startupProbe:\n"
           "  httpGet: {path: /healthz, port: 8080}\n"
           "  failureThreshold: 30\n"
           "  periodSeconds: 2\n"
           "readinessProbe:\n"
           "  httpGet: {path: /ready, port: 8080}\n"
           "  periodSeconds: 5\n"
           "livenessProbe:\n"
           "  httpGet: {path: /healthz, port: 8080}\n"
           "  periodSeconds: 10",
           size=10.5, label="container spec")
bullets(s, 0.55, 4.5, 7.4, 2.0, [
    "Check methods: `httpGet`, `tcpSocket`, `exec`, and `grpc`.",
    "A startup probe holds back the other two until it succeeds.",
    "Defaults: every 10 seconds, 1-second timeout, 3 failures in a row.",
], size=13, gap=8)
text(s, 0.55, 6.55, 12.2, 0.4,
     "Keep liveness checks simple: if they depend on a database, an outage "
     "there can restart every Pod.",
     size=11, color=MUTED, align=PP_ALIGN.CENTER)
add_notes(s, "Use a new employee as the analogy. Startup asks whether they "
             "have finished onboarding. Readiness asks whether they can take "
             "a customer right now; if not, send customers elsewhere. "
             "Liveness asks whether they have stopped responding entirely, "
             "and the only remedy is a restart. In the example, the startup "
             "probe allows up to sixty seconds, thirty failures two seconds "
             "apart. A container with no probes counts as ready once it is "
             "running.")

# 44 -- pod lifecycle ------------------------------------------------------
s = content(deck, K2, "Pod lifecycle")
states = [
    ("Pending", "accepted, not running yet", AMBER_LT, AMBER, 0.55),
    ("Running", "at least one container up", TEAL_LT, TEAL, 3.75),
    ("Succeeded", "all exited 0", ACCENT_LT, ACCENT_DK, 6.95),
    ("Failed", "a container exited non-zero", ROSE_LT, ROSE, 10.15),
]
for name, desc, fill, text_c, x in states:
    rect(s, x, 2.0, 2.5, 1.05, fill=fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE,
         radius=0.12)
    text(s, x + 0.2, 2.12, 2.1, 0.3, name, size=13, bold=True, color=text_c)
    text(s, x + 0.2, 2.46, 2.15, 0.5, desc, size=8.8, color=INK2,
         line_spacing=1.05)
arrow_right(s, 3.15, 2.4, w=0.45, h=0.25, color=MUTED)
arrow_right(s, 6.35, 2.4, w=0.45, h=0.25, color=MUTED)
arrow_right(s, 9.55, 2.4, w=0.45, h=0.25, color=MUTED)
text(s, 6.6, 3.15, 4.2, 0.3, "exit 0 / non-zero", size=8.5, color=MUTED,
     align=PP_ALIGN.CENTER)
rect(s, 0.55, 3.75, 5.9, 2.5, fill=SOFT, line=LINE,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
text(s, 0.8, 3.9, 5.4, 0.3, "CONTAINER STATES (INSIDE A POD)", size=9, bold=True,
     color=ACCENT, spc=100)
bullets(s, 0.8, 4.28, 5.4, 1.85, [
    "`Waiting` \u2014 image pull, config missing, crash backoff.",
    "`Running` \u2014 process is alive.",
    "`Terminated` \u2014 exited; reason and exit code recorded.",
], size=10.5, color=INK2, gap=5)
rect(s, 6.85, 3.75, 5.9, 2.5, fill=SOFT, line=LINE,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
text(s, 7.1, 3.9, 5.4, 0.3, "RESTART POLICY", size=9, bold=True, color=ACCENT,
     spc=100)
bullets(s, 7.1, 4.28, 5.4, 1.85, [
    "`Always` (default) \u2014 restart on any exit.",
    "`OnFailure` \u2014 restart only on non-zero exit.",
    "`Never` \u2014 run once, whatever happens.",
], size=10.5, color=INK2, gap=5)
text(s, 0.55, 6.45, 12.2, 0.4,
     "CrashLoopBackOff is not a state \u2014 it is the growing delay between "
     "restart attempts.", size=10, color=MUTED, align=PP_ALIGN.CENTER)
add_notes(s, "Distinguish pod phase from container state: a pod can be "
             "Running while its container is in CrashLoopBackOff (the "
             "container is restarting, so the pod phase stays Running). "
             "Pending covers two very different things: not yet scheduled, "
             "or scheduled but image not pulled. Exit codes matter: 0 is "
             "success, 137 is SIGKILL (often OOM), 143 is SIGTERM. The "
             "restart policy is per-pod, and it is what makes a bare pod "
             "different from a controller-managed one \u2014 controllers "
             "replace pods; the kubelet restarts containers.")

# 45 -- pod network --------------------------------------------------------
s = content(deck, K2, "The pod network")
nodes = [
    ("node-1", ["10.244.1.2", "10.244.1.3"], 0.55),
    ("node-2", ["10.244.2.2", "10.244.2.3"], 6.3),
]
for name, ips, x in nodes:
    rect(s, x, 1.9, 5.3, 2.0, fill=SOFT, line=LINE,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
    text(s, x + 0.2, 2.02, 2.0, 0.3, name, size=11.5, bold=True, color=INK)
    for i, ip in enumerate(ips):
        rect(s, x + 0.35, 2.42 + i * 0.6, 1.15, 0.42, fill=ACCENT_LT,
             shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.2)
        text(s, x + 0.35, 2.49 + i * 0.6, 1.15, 0.25, "pod", size=8.5,
             color=ACCENT_DK, align=PP_ALIGN.CENTER)
        text(s, x + 1.65, 2.48 + i * 0.6, 1.8, 0.3, ip, size=10.5, color=INK2,
             font=MONO)
arrow_right(s, 5.95, 2.65, w=0.25, h=0.3, color=TEAL)
text(s, 5.15, 3.1, 1.9, 0.5, "route,\nno NAT", size=8.5, color=TEAL,
     align=PP_ALIGN.CENTER, line_spacing=1.05)
bullets(s, 0.55, 4.35, 12.2, 2.3, [
    "Every Pod gets a **cluster-routable IP** \u2014 not a NAT\u2019d port "
    "on the node. Containers inside a Pod share one network namespace, so "
    "they talk over `localhost`.",
    "**CNI plugins** (Calico, Cilium, Flannel) assign addresses and program "
    "routes across nodes. The contract: pod-to-pod is flat, no NAT, same "
    "address everywhere.",
    "Pod IPs are **ephemeral** \u2014 they vanish with the pod. That is "
    "exactly why Services exist (Part 3).",
], size=13.5, gap=9)
text(s, 0.55, 6.55, 12.2, 0.35,
     "The Service network is a separate, virtual layer on top of this.",
     size=10, italic=True, color=MUTED, align=PP_ALIGN.CENTER)
add_notes(s, "The networking model is one of the hardest parts for "
             "beginners, so keep the contract crisp: every pod has an IP; "
             "any pod can reach any pod by that IP without NAT; containers "
             "inside a pod share localhost. CNI plugins implement this \u2014 "
             "Calico and Cilium via routing/eBPF, Flannel via overlay "
             "encapsulation. Pod IPs are not stable; do not hardcode them. "
             "The next slide shows how the virtual Service layer sits on "
             "top.")

# 46 -- kube-proxy ---------------------------------------------------------
s = content(deck, K2, "kube-proxy and the service dataplane")
def box(x, y, w, h, title, detail, fill, line):
    rect(s, x, y, w, h, fill=fill, line=line,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.1)
    text(s, x + 0.06, y + 0.09, w - 0.12, 0.26, title, size=11, bold=True,
         color=INK, align=PP_ALIGN.CENTER)
    text(s, x + 0.06, y + 0.4, w - 0.12, h - 0.44, detail, size=9,
         color=INK2, align=PP_ALIGN.CENTER, line_spacing=1.05)


def note(x, y, w, words, color=MUTED, align=PP_ALIGN.CENTER):
    text(s, x, y, w, 0.24, words, size=9, color=color, align=align)


# top row: what kube-proxy learns
box(2.4, 1.6, 2.0, 0.9, "kube-proxy", "runs on every node", PURPLE_LT, PURPLE)
box(5.6, 1.55, 2.85, 1.2, "EndpointSlice",
    "list of ready Pods\n10.244.1.2   10.244.2.2\n10.244.3.2", SOFT, TEAL)
rect(s, 4.55, 1.93, 0.9, 0.26, fill=TEAL, shape=MSO_SHAPE.LEFT_ARROW)
note(4.45, 1.65, 1.1, "watches")
arrow_down(s, 3.27, 2.6, w=0.26, h=0.62, color=PURPLE)
note(3.65, 2.78, 2.0, "writes rules", align=PP_ALIGN.LEFT)

# bottom row: the path a request takes
box(0.55, 3.45, 1.25, 0.8, "client", "a Pod", WHITE, LINE)
arrow_right(s, 1.88, 3.72, w=0.34, h=0.26, color=ACCENT)
box(2.3, 3.33, 2.2, 1.04, "Service ClusterIP", "10.96.0.10:80\nvirtual, stable",
    ACCENT_LT, ACCENT)
arrow_right(s, 4.62, 3.72, w=1.45, h=0.26, color=ACCENT)
note(4.55, 3.42, 1.55, "DNAT", color=ACCENT)
note(4.55, 4.05, 1.55, "picks one Pod")
for i, (name, addr) in enumerate((("pod A", "10.244.1.2:8080"),
                                  ("pod B", "10.244.2.2:8080"),
                                  ("pod C", "10.244.3.2:8080"))):
    y = 3.14 + i * 0.5
    chosen = name == "pod B"
    rect(s, 6.2, y, 2.25, 0.42, fill=ACCENT_LT if chosen else WHITE,
         line=ACCENT if chosen else LINE,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.2)
    text(s, 6.3, y + 0.09, 0.6, 0.25, name, size=9.5, bold=True, color=INK)
    text(s, 6.9, y + 0.11, 1.5, 0.25, addr, size=8.5, color=INK2, font=MONO)
bullets(s, 8.75, 1.85, 4.0, 4.6, [
    "An **EndpointSlice** lists the ready Pods behind a Service. Traffic "
    "never passes through it.",
    "Programs **iptables / IPVS (deprecated) / nftables** rules: ClusterIP \u2192 pod "
    "IP.",
    "The ClusterIP is **virtual** \u2014 no process listens on it.",
    "Cilium can replace kube-proxy entirely with eBPF.",
], size=11.5, color=INK2, gap=9)
code_block(s, 0.55, 4.6, 7.7, 1.85,
           "$ kubectl get endpointslices\n"
           "$ ipvsadm -Ln | grep 10.96.0.10\n"
           "$ iptables-save | grep 10.96.0.10   # older mode", size=9.5,
           label="looking under the hood")
add_notes(s, "Services feel magical until you see the rules. kube-proxy is "
             "an agent on every node that watches Service and "
             "EndpointSlice objects and programs the kernel's packet "
             "filters. When a client connects to the ClusterIP, the rule "
             "rewrites the destination to a real pod IP \u2014 DNAT \u2014 "
             "so replies come back correctly too. No process owns the VIP. "
             "Newer clusters may use eBPF (Cilium) and skip kube-proxy "
             "entirely, but the concept is identical.")

# 47 -- node health --------------------------------------------------------
s = content(deck, K2, "Is the node healthy?")
bullets(s, 0.55, 1.8, 6.9, 4.8, [
    "Node conditions: `Ready`, `MemoryPressure`, `DiskPressure`, "
    "`PIDPressure`.",
    "The kubelet renews a **Lease** every ~10\u00a0s \u2014 that is the "
    "heartbeat.",
    "The node controller waits ~40\u00a0s (`node-monitor-grace-period`) "
    "before marking **NotReady**.",
    "NotReady nodes get a **taint**; pods are evicted after a longer "
    "timeout.",
    "`kubectl cordon` stops new pods; `kubectl drain` evicts existing ones "
    "safely.",
], size=14, gap=10)
code_block(s, 7.6, 1.9, 5.2, 3.3,
           "$ kubectl get nodes\n"
           "$ kubectl describe node node-2\n"
           "  Conditions:\n"
           "    Ready   True   KubeletReady\n"
           "    MemoryPressure  False\n\n"
           "$ kubectl cordon node-2\n"
           "$ kubectl drain node-2 \\\n"
           "    --ignore-daemonsets", size=9.5, label="node operations")
text(s, 7.6, 5.45, 5.2, 0.9,
     "Evicted pods are **not** deleted by the node \u2014 their controllers "
     "recreate them elsewhere.", size=10.2, color=MUTED, line_spacing=1.15)
add_notes(s, "Node health is a lease-based liveness check: kubelet renews "
             "a Lease object, the node controller watches for staleness. "
             "The defaults are 10s renew and 40s grace, so a genuinely dead "
             "node usually produces NotReady within a minute. Cordon is the "
             "safe step before maintenance \u2014 it marks unschedulable "
             "without touching running pods. Drain evicts, and with "
             "DaemonSets you need --ignore-daemonsets because those pods "
             "cannot move. Exercise 03 inspects node conditions, capacity, "
             "and scheduled Pods with `kubectl describe node`.")

# 48 -- exercise 3 inspect cluster -----------------------------------------
s = demo_slide(
    deck, "03", "12 MIN", "Look inside the cluster",
    "exercises/03-inspect-the-cluster.md",
    [
        "Map the kind nodes to Docker containers.",
        "Inspect the control-plane Pods and their logs.",
        "See the same Pods through `crictl` and `kubectl`.",
        "Check capacity and scheduling on a worker.",
    ],
    [
        "$ docker ps --filter name=course",
        "$ kubectl get pods -n kube-system -o wide",
        "$ docker exec -it course-control-plane crictl ps",
        "$ kubectl describe node course-worker",
    ],
    label="EXERCISE BREAK",
)
add_notes(s, "Now open the hood. `docker ps` shows the three node containers. "
             "`kubectl get pods -n kube-system` shows the control-plane "
             "static Pods plus the CNI and DNS Pods. `crictl` inside the "
             "control-plane container shows the same workloads at the CRI "
             "layer. `kubectl describe node` shows capacity, allocatable, and "
             "which Pods are scheduled there. The point is that kubectl and "
             "Docker are looking at the same cluster from different layers: "
             "the API versus the node containers. This is the concrete "
             "version of the Part 2 architecture diagram.")

# =============================================================== PART 3 ====
s = section_slide(deck, "03", "The Core Objects",
              "Four families and about a dozen objects. Learn their shape "
              "once, and every other resource in Kubernetes will feel "
              "familiar.",
              ["Pods", "ReplicaSets", "Deployments", "Services",
               "ConfigMaps", "Secrets", "Namespaces"])
add_notes(s, "Transition to the objects students will actually write. The "
             "pedagogy here is pattern recognition: every resource has the "
             "same four-block shape and belongs to one of four families. If "
             "the room can place a new object on the resource map, they can "
             "learn the rest from the docs without help.")

# 50 -- resource map -------------------------------------------------------
s = content(deck, K3, "The resource map")
groups = [
    ("WORKLOADS", "Pod \u00b7 ReplicaSet \u00b7 Deployment\nStatefulSet \u00b7 "
     "DaemonSet \u00b7 Job \u00b7 CronJob", ACCENT, 0.55, 1.8),
    ("NETWORKING", "Service \u00b7 EndpointSlice \u00b7 Ingress\n"
     "NetworkPolicy \u00b7 IngressClass", TEAL, 6.85, 1.8),
    ("CONFIGURATION", "ConfigMap \u00b7 Secret \u00b7 Namespace\n"
     "ServiceAccount \u00b7 ResourceQuota", PURPLE, 0.55, 4.15),
    ("STORAGE", "Volume \u00b7 PersistentVolume\nPersistentVolumeClaim \u00b7 "
     "StorageClass", AMBER, 6.85, 4.15),
]
for name, body, color, x, y in groups:
    rect(s, x, y, 5.9, 2.1, fill=SOFT, line=LINE,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
    rect(s, x, y, 0.07, 2.1, fill=color)
    text(s, x + 0.25, y + 0.18, 4.0, 0.3, name, size=9.5, bold=True,
         color=color, spc=100)
    text(s, x + 0.25, y + 0.62, 5.4, 1.3, body, size=12.5, color=INK2,
         line_spacing=1.25)
text(s, 0.55, 6.45, 12.2, 0.35,
     "This module covers the bold ones; the rest arrive as the course "
     "progresses.", size=10, color=MUTED, align=PP_ALIGN.CENTER)
add_notes(s, "Give the map before the territory. Workloads control pods; "
             "networking gives them stable addresses and policies; "
             "configuration parameterises them; storage gives them durable "
             "data. Every resource in later modules slots into one of these "
             "four buckets, which keeps the API from feeling like an "
             "endless list.")

# 51 -- pod ----------------------------------------------------------------
s = content(deck, K3, "Pod: the atomic unit")
bullets(s, 0.55, 1.8, 6.9, 4.8, [
    "The smallest deployable unit: one or more containers **always "
    "scheduled together**.",
    "Containers share a network namespace \u2014 one IP, `localhost` "
    "between them \u2014 and can share volumes.",
    "Usually **one container**. Multi-container is for tight coupling "
    "(sidecars).",
    "Pods are **mortal**: a lost Pod is replaced, not revived. The new one "
    "gets a new name and IP.",
    "You rarely create bare Pods \u2014 controllers do it for you.",
], size=14.5, gap=10)
code_block(s, 7.6, 1.9, 5.2, 3.55,
           "apiVersion: v1\n"
           "kind: Pod\n"
           "metadata:\n"
           "  name: web\n"
           "spec:\n"
           "  containers:\n"
           "    - name: web\n"
           "      image: nginx:1.25\n"
           "      ports:\n"
           "        - containerPort: 80",
           size=10, label="bare pod \u2014 for learning only")
text(s, 7.6, 5.65, 5.2, 0.9,
     "If this Pod dies, nothing recreates it. That is the problem controllers "
     "solve.", size=10.2, color=MUTED, line_spacing=1.15)
add_notes(s, "A pod is a wrapper around one or more containers that must "
             "share a fate: same node, same network namespace, same "
             "lifecycle. That is why 'pod' exists at all \u2014 the "
             "scheduler schedules pods, not containers. Most pods have a "
             "single container; sidecars are for proxies, log shippers, and "
             "config reloaders. Creating a bare pod is fine for learning, "
             "but it has no controller, so nobody replaces it when it dies.")

# 52 -- disposable ---------------------------------------------------------
s = content(deck, K3, "Pods are disposable by design")
bullets(s, 0.55, 1.8, 12.2, 3.4, [
    "A Pod is not a server. Do not SSH into it, hand-edit it, or store "
    "state in it \u2014 it can be replaced at any moment.",
    "If it crashes, it is **replaced**, not repaired. The replacement may "
    "land on a different node with a different IP.",
    "Debug with `kubectl logs`, `kubectl exec`, and `kubectl debug` \u2014 "
    "observation, not mutation.",
    "This is the cattle model from Part 0, enforced by the API itself.",
], size=16, gap=12)
rect(s, 0.55, 5.15, 12.2, 1.1, fill=ACCENT_LT,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
text(s, 0.85, 5.3, 11.6, 0.85,
     "**The test:** if you would be upset about losing this Pod, it is doing "
     "something a Pod should not do.", size=14, color=INK2,
     line_spacing=1.15)
add_notes(s, "Make the operational rule concrete. Students coming from VMs "
             "treat pods like servers: they exec in, install packages, "
             "write files to the container filesystem. Then the pod is "
             "rescheduled and everything vanishes. The container filesystem "
             "is ephemeral; use volumes for data and images for software. "
             "If a pod is precious, that is a design smell \u2014 move the "
             "state out.")

# 53 -- multi-container ----------------------------------------------------
s = content(deck, K3, "Multi-container pods")
rect(s, 0.55, 1.9, 7.0, 3.5, fill=SOFT, line=ACCENT, line_w=1.2,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.04)
text(s, 0.8, 2.02, 4.5, 0.3, "ONE POD \u00b7 ONE IP \u00b7 ONE SCHEDULING "
     "DECISION", size=8.5, bold=True, color=ACCENT, spc=100)
conts = [
    ("app", "main container", ACCENT_LT, 0.85, 2.45, 1.75),
    ("log shipper", "sidecar", TEAL_LT, 2.8, 2.45, 1.85),
    ("proxy", "sidecar", PURPLE_LT, 4.85, 2.45, 1.6),
]
for name, tag, fill, x, y, w in conts:
    rect(s, x, y, w, 1.2, fill=fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE,
         radius=0.08)
    text(s, x + 0.12, y + 0.15, w - 0.24, 0.3, name, size=11, bold=True,
         color=INK)
    text(s, x + 0.12, y + 0.48, w - 0.24, 0.5, tag, size=8.5, color=MUTED)
    text(s, x + 0.12, y + 0.78, w - 0.24, 0.25, "localhost", size=7.5,
         color=FAINT, font=MONO)
rect(s, 0.85, 3.95, 5.6, 0.55, fill=WHITE, line=LINE,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.2)
text(s, 1.05, 4.08, 5.2, 0.3, "shared emptyDir volume", size=9.5, color=INK2)
rect(s, 0.85, 4.65, 5.6, 0.5, fill=AMBER_LT,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.2)
text(s, 1.05, 4.75, 5.2, 0.3, "init container runs first, then exits",
     size=9.5, color=AMBER)
bullets(s, 8.0, 1.95, 4.7, 4.6, [
    "**Sidecar:** shares network and volumes; runs alongside the app.",
    "**Init container:** runs to completion **before** the app starts \u2014 "
    "migrations, downloads, config generation.",
    "Common sidecars: proxies (Envoy), log shippers (Fluent Bit), config "
    "reloaders.",
    "Do not co-locate unrelated apps \u2014 they scale and fail together.",
], size=10.8, color=INK2, gap=8)
add_notes(s, "Multi-container pods are an advanced pattern, but the "
             "reasoning is simple: containers in a pod share fate, so only "
             "put things together that must scale and fail together. "
             "Sidecars extend the main container (service mesh proxies, log "
             "forwarders). Init containers run before the app and must "
             "finish. Native sidecars (restartPolicy: Always on init "
             "containers) were introduced in Kubernetes 1.28 and became "
             "beta in 1.29 \u2014 the modern way for mesh proxies.")

# 54 -- replicaset ---------------------------------------------------------
s = content(deck, K3, "ReplicaSet: keep N pods alive")
bullets(s, 0.55, 1.8, 6.9, 4.8, [
    "Desired: `replicas: 3`. The controller creates or deletes Pods to "
    "match.",
    "**Selector + template:** \u201cpods labeled `app=web` should look like "
    "this.\u201d",
    "Delete a pod and a replacement appears within seconds \u2014 the first "
    "real taste of self-healing.",
    "You almost never write a ReplicaSet directly: **Deployments own "
    "them**.",
], size=15, gap=14)
code_block(s, 7.6, 1.9, 5.2, 3.9,
           "apiVersion: apps/v1\n"
           "kind: ReplicaSet\n"
           "metadata:\n"
           "  name: web\n"
           "spec:\n"
           "  replicas: 3\n"
           "  selector:\n"
           "    matchLabels:\n"
           "      app: web\n"
           "  template:\n"
           "    metadata:\n"
           "      labels:\n"
           "        app: web\n"
           "    spec:\n"
           "      containers:\n"
           "        - name: web\n"
           "          image: nginx:1.25",
           size=9.5, label="replicaset.yaml", )
add_notes(s, "The ReplicaSet is the simplest controller: compare the number "
             "of matching pods to replicas and create or delete. The "
             "selector is what defines 'matching' \u2014 the template only "
             "says what new pods look like. Demonstrate deleting a pod and "
             "watching a new name appear. Why not use it directly? Because "
             "it has no update strategy: change the template and nothing "
             "happens to existing pods.")

# 55 -- deployment ---------------------------------------------------------
s = content(deck, K3, "Deployment: versioned rollouts")
bullets(s, 0.55, 1.8, 6.9, 4.8, [
    "A Deployment owns **one ReplicaSet per revision**.",
    "Change the pod template \u2192 new ReplicaSet \u2192 **rolling "
    "update**.",
    "`maxSurge` / `maxUnavailable` trade speed against availability.",
    "History is kept: `kubectl rollout undo` is just another rollout.",
    "`kubectl rollout status` waits for convergence \u2014 use it in CI.",
], size=14.5, gap=10)
code_block(s, 7.6, 1.9, 5.2, 3.4,
           "strategy:\n"
           "  type: RollingUpdate\n"
           "  rollingUpdate:\n"
           "    maxSurge: 1\n"
           "    maxUnavailable: 0\n\n"
           "$ kubectl set image deploy/web \\\n"
           "    web=nginx:1.26\n"
           "$ kubectl rollout status deploy/web\n"
           "$ kubectl rollout undo deploy/web",
           size=9.5, label="update strategy")
text(s, 7.6, 5.5, 5.2, 0.9,
     "A **Recreate** strategy exists too \u2014 all pods die first. Use it "
     "only when versions cannot overlap.", size=10, color=MUTED,
     line_spacing=1.12)
add_notes(s, "The Deployment is the ReplicaSet's manager: each template "
             "change produces a new ReplicaSet, and the Deployment scales "
             "one down while scaling the other up. That is the entire "
             "rolling update. maxSurge is how many extra pods you allow; "
             "maxUnavailable is how many you allow to be missing. Setting "
             "maxUnavailable to 0 plus maxSurge 1 gives zero-downtime if "
             "readiness probes behave. Rollback flips back to the previous "
             "ReplicaSet \u2014 which is still there, at replicas 0.")

# 56 -- rolling update -----------------------------------------------------
s = content(deck, K3, "A rolling update, step by step")
phases = [
    ("BEFORE", [("v1", True), ("v1", True), ("v1", True)], "old RS: 3 \u00b7 "
     "new RS: 0", 0.75),
    ("DURING", [("v2", True), ("v1", True), ("v1", True)], "old RS: 2 \u00b7 "
     "new RS: 1", 4.9),
    ("AFTER", [("v2", True), ("v2", True), ("v2", True)], "old RS: 0 \u00b7 "
     "new RS: 3", 9.05),
]
for title_txt, pods, caption, x in phases:
    text(s, x, 1.9, 3.4, 0.3, title_txt, size=9.5, bold=True, color=ACCENT,
         spc=110)
    rect(s, x, 2.3, 3.4, 2.5, fill=SOFT, line=LINE,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
    for i, (ver, ready) in enumerate(pods):
        px = x + 0.35 + i * 0.98
        color = ACCENT if ver == "v1" else TEAL
        rect(s, px, 2.75, 0.82, 0.82, fill=color,
             shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.15)
        text(s, px, 2.95, 0.82, 0.3, ver, size=11, bold=True, color=WHITE,
             align=PP_ALIGN.CENTER)
    text(s, x + 0.2, 4.0, 3.0, 0.55, caption, size=9, color=INK2,
         line_spacing=1.1)
arrow_right(s, 4.2, 3.25, w=0.55, h=0.3, color=MUTED)
arrow_right(s, 8.35, 3.25, w=0.55, h=0.3, color=MUTED)
rect(s, 0.75, 5.25, 11.7, 1.1, fill=WHITE, line=LINE,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
text(s, 1.0, 5.4, 11.2, 0.85,
     "With `maxSurge: 1`, `maxUnavailable: 0`: create one new pod, wait "
     "until it is **Ready**, then terminate one old pod. Repeat until the "
     "new ReplicaSet holds all replicas.", size=11.5, color=INK2,
     line_spacing=1.15)
text(s, 0.55, 6.55, 12.2, 0.35,
     "If new pods never become Ready, the rollout stalls \u2014 and that is "
     "the feature, not a bug.", size=10, italic=True, color=MUTED,
     align=PP_ALIGN.CENTER)
add_notes(s, "Walk the three states. The critical detail is readiness: the "
             "Deployment waits for new pods to pass readiness probes before "
             "removing old ones, which is why a broken image or a bad "
             "config stalls the rollout instead of taking the service down. "
             "That is a feature. `kubectl rollout status` tells you it is "
             "stuck; `kubectl describe deployment` and pod events tell you "
             "why. Mention that with maxUnavailable: 0 you still briefly run "
             "4 pods (surge 1) \u2014 capacity costs money, availability "
             "costs money.")

# 57 -- services -----------------------------------------------------------
s = content(deck, K3, "Services: one stable address")
rect(s, 0.55, 1.95, 3.3, 1.5, fill=ACCENT_LT, line=ACCENT,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
text(s, 0.78, 2.08, 2.9, 0.3, "Service", size=12.5, bold=True,
     color=ACCENT_DK)
text(s, 0.78, 2.42, 2.95, 0.9, "ClusterIP: 10.96.0.10\nselector: app=web",
     size=9.5, color=INK2, font=MONO, line_spacing=1.2)
arrow_right(s, 4.0, 2.55, w=0.7, h=0.32, color=ACCENT)
rect(s, 4.85, 2.05, 2.6, 1.3, fill=TEAL_LT, line=TEAL,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
text(s, 5.05, 2.18, 2.2, 0.3, "EndpointSlice", size=11, bold=True, color=TEAL)
text(s, 5.05, 2.5, 2.25, 0.7, "pod IPs that\nmatch the selector", size=8.8,
     color=INK2, line_spacing=1.1)
arrow_right(s, 7.55, 2.55, w=0.6, h=0.32, color=TEAL)
for i in range(3):
    y = 1.85 + i * 0.62
    rect(s, 8.3, y, 2.4, 0.5, fill=WHITE, line=LINE,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.2)
    text(s, 8.45, y + 0.11, 2.1, 0.3, f"pod 10.244.1.{i + 2}", size=9,
         color=INK2, font=MONO)
bullets(s, 0.55, 3.9, 7.6, 2.6, [
    "Pod IPs churn; Services give a **stable virtual IP and DNS name**.",
    "The Service has **no process** \u2014 kube-proxy\u2019s rules make the "
    "VIP work.",
    "Membership is dynamic: new ready pods join the EndpointSlice "
    "automatically.",
], size=12.5, gap=9)
code_block(s, 8.75, 3.9, 4.0, 2.45,
           "apiVersion: v1\n"
           "kind: Service\n"
           "metadata:\n"
           "  name: web\n"
           "spec:\n"
           "  selector:\n"
           "    app: web\n"
           "  ports:\n"
           "    - port: 80\n"
           "      targetPort: 8080",
           size=8.8, label="service.yaml")
add_notes(s, "A Service is a stable identity in front of ephemeral pods. "
             "The selector decides membership; matching Ready pods appear "
             "in an EndpointSlice. Clients connect to the ClusterIP and the "
             "node's rules DNAT to a real pod. No process listens on the "
             "VIP \u2014 which is why `ping` on a ClusterIP does not work. "
             "Note the port vs targetPort distinction: the Service port is "
             "the contract, the targetPort is what the container listens "
             "on.")

# 58 -- service types ------------------------------------------------------
s = content(deck, K3, "Service types")
rows = [
    ["Type", "Reachable from", "Use it for"],
    ["ClusterIP (default)", "inside the cluster", "internal service-to-service"],
    ["NodePort", "outside via any node IP :30000+", "dev, edge, no cloud LB"],
    ["LoadBalancer", "one external IP per Service", "cloud production traffic"],
    ["ExternalName", "a DNS CNAME", "wrapping an external dependency"],
    ["Headless (clusterIP: None)", "direct pod IPs via DNS", "StatefulSets, discovery"],
]
table(s, 0.55, 1.9, 12.2, rows, [3.3, 4.0, 4.9], row_h=0.62, size=11.5)
bullets(s, 0.55, 5.85, 12.2, 1.2, [
    "LoadBalancer **implies NodePort** \u2014 the cloud controller wires an "
    "external LB to the node port.",
    "Without a cloud provider, a LoadBalancer Service stays `<pending>` "
    "forever.",
    "Ingress is not a Service type \u2014 it is HTTP routing **in front of** "
    "Services (later module).",
], size=10.5, color=INK2, gap=5)
add_notes(s, "Walk the ladder from internal to external. ClusterIP is the "
             "primitive; everything else builds on it. NodePort opens a "
             "port on every node \u2014 good for debugging, not for "
             "production (ports are limited and your node IPs change). "
             "LoadBalancer asks the cloud controller for an actual load "
             "balancer; on bare metal it stays pending unless you install "
             "MetalLB. ExternalName is just a DNS alias. Headless returns "
             "pod IPs directly, which StatefulSets use for stable identity.")

# 59 -- DNS ----------------------------------------------------------------
s = content(deck, K3, "DNS inside the cluster")
bullets(s, 0.55, 1.8, 6.9, 4.8, [
    "Every Service gets `<name>.<namespace>.svc.cluster.local`.",
    "Same namespace: just `<name>` works, thanks to the pod's DNS search "
    "paths.",
    "**CoreDNS** pods run the resolver; Service DNS is how apps find each "
    "other.",
    "Headless Services return **pod IPs** (A records) \u2014 the basis of "
    "StatefulSet identity.",
], size=14.5, gap=12)
code_block(s, 7.6, 1.9, 5.2, 3.6,
           "# same namespace\n"
           "curl http://api:8080\n\n"
           "# cross namespace\n"
           "curl http://api.payments.svc.cluster.local:8080\n\n"
           "# resolve from a debug pod\n"
           "$ kubectl run tmp --rm -it --image=busybox \\\n"
           "    -- nslookup api.payments", size=9.5, label="talking to services")
text(s, 7.6, 5.7, 5.2, 0.85,
     "Search path explains why `api` works locally and silently fails "
     "across namespaces \u2014 use FQDNs in config.", size=10, color=MUTED,
     line_spacing=1.12)
add_notes(s, "DNS is the practical interface to Services. The full name is "
             "service.namespace.svc.cluster.local. Pods get a resolv.conf "
             "with search paths for their own namespace, so a bare `api` "
             "resolves locally \u2014 which is convenient until you move the "
             "caller to another namespace and it breaks. Use fully qualified "
             "names in configuration. CoreDNS is a Deployment in kube-system; "
             "if it is down, everything fails in confusing ways. ndots:5 is "
             "the classic latency tuning knob.")

# 60 -- configmaps ---------------------------------------------------------
s = content(deck, K3, "ConfigMaps: config lives outside the image")
bullets(s, 0.55, 1.8, 6.9, 4.8, [
    "Key-value configuration: literals, a file, or a whole directory.",
    "Consume as **environment variables** or **mounted files**.",
    "The same image runs in dev, staging, and prod \u2014 the 12-factor "
    "idea.",
    "Mounted volumes update **eventually**; env vars never update without a "
    "restart.",
], size=15, gap=12)
code_block(s, 7.6, 1.9, 5.2, 4.2,
           "apiVersion: v1\n"
           "kind: ConfigMap\n"
           "metadata:\n"
           "  name: web-config\n"
           "data:\n"
           "  LOG_LEVEL: info\n"
           "  nginx.conf: |\n"
           "    server { listen 80; }\n"
           "---\n"
           "spec:\n"
           "  containers:\n"
           "    - name: web\n"
           "      envFrom:\n"
           "        - configMapRef:\n"
           "            name: web-config",
           size=9.2, label="configmap + pod")
add_notes(s, "ConfigMaps are the first half of 'configuration as objects'. "
             "The same image plus different ConfigMaps equals different "
             "environments. Two consumption modes with different semantics: "
             "env vars are frozen at container start; volume mounts are "
             "refreshed by the kubelet (with a delay). That difference is a "
             "classic source of 'I changed the config and nothing happened'. "
             "Also mention immutable ConfigMaps and the checksum-annotation "
             "trick to force rolling restarts.")

# 61 -- secrets ------------------------------------------------------------
s = content(deck, K3, "Secrets: sensitive config, not magic")
bullets(s, 0.55, 1.8, 6.9, 4.8, [
    "Same mechanics as ConfigMaps, but values live in `data` as **base64**.",
    "**Base64 is encoding, not encryption.** Anyone who can read the object "
    "can decode it.",
    "Real protections: RBAC, **encryption at rest** for etcd, and external "
    "secret managers.",
    "Prefer mounted files over env vars \u2014 env leaks into logs, crash "
    "dumps, and child processes.",
], size=14.5, gap=11)
code_block(s, 7.6, 1.9, 5.2, 3.9,
           "$ kubectl create secret generic db \\\n"
           "    --from-literal=password=s3cret\n\n"
           "apiVersion: v1\n"
           "kind: Secret\n"
           "metadata:\n"
           "  name: db\n"
           "stringData:            # plaintext in\n"
           "  password: s3cret      # base64 out\n"
           "type: Opaque",
           size=9.5, label="creating a secret")
text(s, 7.6, 5.95, 5.2, 0.75,
     "Production habit: Sealed Secrets, External Secrets Operator, or Vault "
     "\u2014 never plain Secrets in git.", size=9.8, color=MUTED,
     line_spacing=1.12)
add_notes(s, "The most important sentence on this slide: base64 is not "
             "encryption. By default etcd stores Secrets unencrypted; "
             "encryption at rest must be configured explicitly. RBAC is the "
             "real access control \u2014 anyone who can get secrets in a "
             "namespace can read them. Never commit Secrets to git; use "
             "Sealed Secrets (encrypted in the repo), External Secrets "
             "Operator (syncs from a vault), or Vault directly. stringData "
             "lets you write plaintext in the manifest and the API encodes "
             "it on the way in.")

# 62 -- namespaces ---------------------------------------------------------
s = content(deck, K3, "Namespaces: virtual clusters")
bullets(s, 0.55, 1.8, 6.9, 4.8, [
    "Names scope objects: `web` in `dev` is a different object from `web` "
    "in `prod`.",
    "They also scope **RBAC**, **quotas**, and (with NetworkPolicy) "
    "isolation.",
    "Built-ins: `default`, `kube-system`, `kube-public`.",
    "**Not a network boundary by default** \u2014 pods across namespaces "
    "can talk freely.",
    "DNS names include the namespace; that is why moving an app can break "
    "short names.",
], size=14, gap=9)
code_block(s, 7.6, 1.9, 5.2, 3.2,
           "$ kubectl create namespace staging\n"
           "$ kubectl get pods -n staging\n"
           "$ kubectl get pods --all-namespaces\n\n"
           "# set a default namespace for the context\n"
           "$ kubectl config set-context --current \\\n"
           "    --namespace=staging",
           size=9.5, label="working with namespaces")
text(s, 7.6, 5.3, 5.2, 0.9,
     "Namespaces are the unit for multi-tenancy, not the unit for security. "
     "That needs NetworkPolicy.", size=9.8, color=MUTED, line_spacing=1.12)
add_notes(s, "Namespaces are cheap and useful: team separation, environment "
             "separation, quotas, and RBAC boundaries. But they are not a "
             "security boundary \u2014 all pods share the flat network unless "
             "NetworkPolicy says otherwise, and cluster-scoped resources "
             "(Nodes, PersistentVolumes, ClusterRoles) ignore them entirely. "
             "Rule: always specify -n or set a context default; the 'my "
             "deployment disappeared' bug is almost always a namespace mix-up.")

# 63 -- exercise 4 deploy --------------------------------------------------
s = demo_slide(
    deck, "04", "15 MIN", "Deploy, expose, and roll out",
    "exercises/04-deploy-and-expose.md",
    [
        "Apply a ConfigMap, Deployment, and Service.",
        "Scale the Deployment and watch new Pods appear.",
        "Reach the Service with `kubectl port-forward`.",
        "Roll out a new image and roll back.",
    ],
    [
        "$ kubectl apply -f exercises/manifests/app.yaml",
        "$ kubectl get all -n demo",
        "$ kubectl scale deploy/web -n demo --replicas=4",
        "$ kubectl rollout undo deploy/web -n demo",
    ],
    label="EXERCISE BREAK",
)
add_notes(s, "This is the core workload loop. Applying app.yaml creates a "
             "namespace, ConfigMap, Deployment, and Service. The Deployment "
             "creates a ReplicaSet, which creates Pods; the Service selects "
             "them by label. Scaling changes the desired replica count and "
             "the ReplicaSet reconciles. Port-forward is the simplest way to "
             "reach a ClusterIP Service from Ubuntu, and from the Windows "
             "browser at localhost; it is a debugging "
             "tool, not a production ingress. Changing the image starts a "
             "rolling update, and rollback switches to the previous "
             "ReplicaSet. If students finish early, change the ConfigMap and "
             "watch the mounted file update.")

# 64 -- daemonset etc ------------------------------------------------------
s = content(deck, K3, "The rest of the workload family")
cards_data = [
    ("DaemonSet", "One Pod on **every** node (or a subset). Log agents, "
     "node exporters, CNI, storage daemons.", TEAL),
    ("Job", "Runs Pods **to completion**. Migrations, batch jobs, one-shot "
     "tasks.", PURPLE),
    ("CronJob", "Creates Jobs on a **schedule**. Backups, reports, cleanup.",
     AMBER),
]
x = 0.55
for name, body, color in cards_data:
    rect(s, x, 1.95, 3.9, 2.5, fill=SOFT, line=LINE,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
    rect(s, x, 1.95, 3.9, 0.08, fill=color)
    text(s, x + 0.25, 2.2, 3.4, 0.4, name, size=16, bold=True, color=INK)
    text(s, x + 0.25, 2.75, 3.45, 1.5, body, size=11.5, color=MUTED,
         line_spacing=1.2)
    x += 4.15
rect(s, 0.55, 4.85, 12.2, 1.15, fill=WHITE, line=LINE,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
text(s, 0.85, 5.0, 11.6, 0.9,
     "**StatefulSet** is the fourth workload type \u2014 stable identity and "
     "storage for databases. It gets its own module, because it changes how "
     "you think about pods.", size=13, color=INK2, line_spacing=1.15)
text(s, 0.55, 6.4, 12.2, 0.4,
     "All four are controllers. All four create Pods. The difference is the "
     "lifecycle they promise.", size=10, italic=True, color=MUTED,
     align=PP_ALIGN.CENTER)
add_notes(s, "Complete the workload family so the map is not missing pieces. "
             "DaemonSet: runs on every node, which is how CNI, log "
             "collectors, and node exporters work. Job: runs until success, "
             "with completions and parallelism. CronJob: a Job on a "
             "cron schedule, with concurrency policy. StatefulSet is the "
             "odd one out \u2014 stable pod names, ordered startup, and "
             "per-pod storage \u2014 and it deserves its own treatment, "
             "which it gets later.")

# 65 -- requests limits ----------------------------------------------------
s = content(deck, K3, "Requests, limits, and QoS")
bullets(s, 0.55, 1.8, 6.9, 4.8, [
    "**Requests** are a reservation the scheduler honors. **Limits** are a "
    "cap the runtime enforces.",
    "CPU over limit \u2192 **throttled**. Memory over limit \u2192 "
    "**OOMKilled**.",
    "QoS classes: **Guaranteed** (requests = limits), **Burstable**, "
    "**BestEffort** (neither).",
    "Unset requests let the scheduler overcommit \u2192 noisy neighbours.",
], size=14.5, gap=12)
code_block(s, 7.6, 1.9, 5.2, 3.3,
           "resources:\n"
           "  requests:\n"
           "    cpu: 250m        # 0.25 core\n"
           "    memory: 256Mi\n"
           "  limits:\n"
           "    cpu: 500m\n"
           "    memory: 512Mi",
           size=10, label="container resources")
rect(s, 7.6, 5.35, 5.2, 1.0, fill=AMBER_LT,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
text(s, 7.82, 5.5, 4.8, 0.75,
     "**Rule of thumb:** always set memory requests and limits. CPU can be "
     "tuned later.", size=10.8, color=INK2, line_spacing=1.12)
add_notes(s, "Requests vs limits is the resource-management triangle: the "
             "scheduler places based on requests, the kernel enforces "
             "limits. Memory is not compressible, so exceeding it kills the "
             "container (exit 137). CPU is compressible, so exceeding it "
             "throttles. QoS comes from how requests and limits relate; "
             "Guaranteed pods are last to be evicted under node pressure. "
             "Beginner-friendly default: set memory requests = limits, set "
             "CPU requests and a generous CPU limit. Exercise 05 makes the "
             "request side concrete with a Pod that no node can satisfy.")

# 66 -- exercise 5 debug ---------------------------------------------------
s = demo_slide(
    deck, "05", "15 MIN", "Break it, then debug it",
    "exercises/05-break-and-fix.md",
    [
        "Create a Pod that can never be scheduled.",
        "Create a Pod with a bad image reference.",
        "Create a Pod that exits immediately.",
        "Use describe, events, and logs to find each cause.",
    ],
    [
        "$ kubectl apply -f exercises/manifests/pending-pod.yaml",
        "$ kubectl describe pod -n demo pending-demo",
        "$ kubectl apply -f exercises/manifests/broken-pod.yaml",
        "$ kubectl logs -n demo crash-demo",
    ],
    label="EXERCISE BREAK",
)
add_notes(s, "This is the debugging loop every operator uses. The Pending Pod "
             "is a scheduler failure: its requests exceed every node. The bad "
             "image is a kubelet and image failure: the image cannot be "
             "pulled. The crash Pod is a container failure: the process exits, "
             "so the kubelet restarts it with backoff. For each, use "
             "`kubectl get`, `kubectl describe`, and `kubectl logs`; the "
             "Events section at the bottom of describe is usually the answer. "
             "`kubectl get events -n demo --sort-by=.lastTimestamp` gives the "
             "cluster-wide timeline. Delete each Pod after diagnosing it, and "
             "keep the cluster for cleanup.")

# 67 -- cheat sheet --------------------------------------------------------
s = content(deck, K3, "Core resources at a glance")
rows = [
    ["Object", "Scope", "What it is for"],
    ["Pod", "namespace", "one co-scheduled group of containers"],
    ["ReplicaSet", "namespace", "keeps N identical Pods alive"],
    ["Deployment", "namespace", "versioned, rolling ownership of ReplicaSets"],
    ["DaemonSet", "namespace", "one Pod per node"],
    ["Job / CronJob", "namespace", "run to completion / on a schedule"],
    ["Service", "namespace", "stable virtual IP + DNS for a set of Pods"],
    ["EndpointSlice", "namespace", "the live list of Pod IPs behind a Service"],
    ["ConfigMap / Secret", "namespace", "configuration and credentials"],
    ["Namespace", "cluster", "naming, quota, and RBAC scope"],
]
table(s, 0.55, 1.85, 12.2, rows, [2.6, 1.6, 8.0], row_h=0.46, size=10)
text(s, 0.55, 6.65, 12.2, 0.3,
     "Cluster-scoped: Node, PersistentVolume, StorageClass, ClusterRole.",
     size=9, color=MUTED, align=PP_ALIGN.CENTER)
add_notes(s, "A one-page reference to photograph. Emphasise the Scope "
             "column: most objects live in a namespace, but some are "
             "cluster-wide, and that difference explains a lot of confusing "
             "kubectl errors. If students remember one row, make it Service: "
             "stable address in front of unstable Pods.")

# ================================================================= CLOSE ===
# 68 -- mental model -------------------------------------------------------
s = content(deck, "CLOSE", "The mental model in three sentences")
lines = [
    ("1", "The API is a database of **desired state**."),
    ("2", "Controllers are **loops** that close the gap between desired and "
     "actual."),
    ("3", "Nodes are **executors** that do the work the API asks for."),
]
y = 1.95
for num, body in lines:
    num_badge(s, 0.75, y + 0.08, 0.5, num, fill=ACCENT, size=14)
    text(s, 1.5, y, 10.8, 0.9, body, size=22, color=INK, line_spacing=1.1)
    y += 1.2
rect(s, 0.55, 5.65, 12.2, 0.95, fill=ACCENT_LT,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
text(s, 0.85, 5.78, 11.6, 0.7,
     "Every resource you meet from here is a specialization of these three "
     "ideas.", size=13, color=INK2, align=PP_ALIGN.CENTER)
add_notes(s, "Close the loop by returning to the one-sentence thesis from "
             "Part 0. If the room can explain a Deployment, a Service, and a "
             "node in terms of these three sentences, the module succeeded. "
             "Invite the test: 'where does the scheduler live in these three "
             "sentences?' Answer: between 2 and 3 \u2014 a loop that writes "
             "a decision into the API.")

# 69 -- kubectl cheat sheet ------------------------------------------------
s = content(deck, "CLOSE", "kubectl cheat sheet")
code_block(s, 0.55, 1.85, 6.05, 4.55,
           "$ kubectl get pods -o wide\n"
           "$ kubectl describe pod web-0\n"
           "$ kubectl apply -f deployment.yaml\n"
           "$ kubectl delete -f deployment.yaml\n"
           "$ kubectl scale deploy web --replicas=5\n"
           "$ kubectl rollout status deploy/web\n"
           "$ kubectl rollout undo deploy/web\n"
           "$ kubectl get events --sort-by=.lastTimestamp",
           size=9.8, label="everyday")
code_block(s, 6.85, 1.85, 5.9, 4.55,
           "$ kubectl logs -f deploy/web\n"
           "$ kubectl exec -it web-0 -- sh\n"
           "$ kubectl port-forward svc/web 8080:80\n"
           "$ kubectl explain deployment.spec\n"
           "$ kubectl get pods -A -o json | jq\n"
           "$ kubectl auth can-i create pods\n"
           "$ kubectl top pods --containers",
           size=9.8, label="debugging")
text(s, 0.55, 6.5, 12.2, 0.35,
     "Always know your namespace: add `-n <ns>`, or set it on the context.",
     size=10, italic=True, color=MUTED, align=PP_ALIGN.CENTER)
add_notes(s, "Do not read this list aloud. Point out the four that matter "
             "most for beginners: describe (events are at the bottom), logs, "
             "port-forward, and explain. Mention `kubectl auth can-i` as the "
             "fastest RBAC debugger. Suggest students make a shell alias for "
             "`kubectl get events --sort-by=.lastTimestamp` \u2014 it "
             "answers most 'why is this stuck' questions.")

# 70 -- gotchas ------------------------------------------------------------
s = content(deck, "CLOSE", "Beginner gotchas")
gotchas = [
    ("Editing pods directly", "Controllers replace them; your edit vanishes."),
    ("`:latest` + Always", "Unpredictable versions; pin tags or digests."),
    ("Forgetting `-n`", "\u201cMy Deployment disappeared\u201d is a namespace "
     "mix-up."),
    ("Pod IPs as config", "They change. Use Service DNS."),
    ("No requests", "The scheduler cannot place pods fairly."),
    ("Secrets in git", "Base64 is not encryption."),
    ("LoadBalancer on bare metal", "Stays <pending> without a cloud "
     "controller."),
    ("`create` vs `apply`", "`apply` tracks changes; `create` fails on "
     "re-run."),
]
for i, (lead, body) in enumerate(gotchas):
    r, c = divmod(i, 2)
    x = 0.55 + c * 6.25
    y = 1.85 + r * 1.2
    rect(s, x, y, 5.95, 1.0, fill=SOFT, line=LINE,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
    rect(s, x, y, 0.07, 1.0, fill=ROSE)
    text(s, x + 0.22, y + 0.12, 5.5, 0.3, lead, size=12, bold=True, color=INK)
    text(s, x + 0.22, y + 0.45, 5.55, 0.5, body, size=9.8, color=MUTED,
         line_spacing=1.05)
add_notes(s, "Each of these is a real incident someone has had. Pick the "
             "three you have personally seen: namespace mix-ups, :latest in "
             "production, and LoadBalancer pending on a bare-metal cluster. "
             "The through-line: most beginner pain is a mismatch between "
             "the mental model (pods are servers) and the design (pods are "
             "cattle).")

# 71 -- next ---------------------------------------------------------------
s, idx = deck.blank()
rect(s, 0, 0, SW, SH, fill=INK)
rect(s, 0, 0, 0.22, SH, fill=ACCENT)
ring = rect(s, SW - 3.4, -1.4, 4.0, 4.0, line=ACCENT, line_w=1.6,
            shape=MSO_SHAPE.OVAL)
set_alpha_line(ring, 18)
text(s, 1.0, 1.15, 10.0, 0.3, "WHAT'S NEXT", size=10, bold=True,
     color=ACCENT_LT, spc=160)
text(s, 1.0, 1.55, 11.0, 1.3, "Module 2:\nWorkloads in depth",
     size=38, bold=True, color=WHITE, line_spacing=0.95)
text(s, 1.02, 3.45, 10.8, 0.9,
     "StatefulSets and real storage \u00b7 Ingress and NetworkPolicy \u00b7 "
     "RBAC and service accounts \u00b7 observability \u00b7 a full lab on "
     "kind.", size=15, color=ACCENT_LT, line_spacing=1.3)
rect(s, 1.02, 4.75, 5.6, 0.55, fill=RGBColor(0x1E, 0x29, 0x3B),
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.2)
text(s, 1.25, 4.9, 5.2, 0.3, "github.com/rappjaco/kubernetes-course",
     size=10.5, color=WHITE, font=MONO)
text(s, 1.02, 6.2, 10.8, 0.6,
     "Practice before Module 2: run a local cluster with kind, minikube, or "
     "k3d \u2014 then deploy every object from Part 3 by hand.",
     size=11, color=MUTED, line_spacing=1.2)
text(s, SW - 1.2, 7.05, 0.8, 0.3, str(idx), size=8.5, color=FAINT,
     align=PP_ALIGN.RIGHT)
add_notes(s, "Close the module. Point at the repo for slides and future "
             "labs. Homework before Module 2: install kind, minikube, or "
             "k3d, then create each object from Part 3 by hand \u2014 a "
             "Deployment, a Service, a ConfigMap, a Secret \u2014 and delete "
             "a pod to watch it be replaced. That single exercise makes the "
             "control loop real.")

# ------------------------------------------------------------------ save --
cp = deck.prs.core_properties
cp.title = "Kubernetes, From the Ground Up"
cp.subject = "Course Module 1 \u2014 The API, the Node, and the Core Objects"
cp.author = "Jacob Rapp"
cp.keywords = "kubernetes, containers, course, beginners"

OUT.parent.mkdir(parents=True, exist_ok=True)
add_acronym_keys(deck)
add_acronym_appendix(deck)
add_project_appendix(deck, [
    "Kubernetes", "containerd", "CRI-O", "runc", "Kata Containers",
    "gVisor", "etcd", "CoreDNS", "Calico", "Cilium", "Flannel", "Helm", "kind",
    "k9s", "crictl", "CNCF", "Open Container Initiative"])
deck.save(OUT)
print(f"wrote {OUT} ({deck.count} slides)")
