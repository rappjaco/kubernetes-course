"""Module 0: Containers with Docker.

Builds modules/00-containers-with-docker/slides/kubernetes-module-0-containers.pptx.

Run from anywhere:
    python modules/00-containers-with-docker/build.py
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

OUT = MODULE_DIR / "slides" / "kubernetes-module-0-containers.pptx"

deck = Deck(footer_label="Containers with Docker  \u00b7  Module 0")

K0 = "PART 0  \u00b7  WHY CONTAINERS"
K1 = "PART 1  \u00b7  THE OPERATING SYSTEM"
K2 = "PART 2  \u00b7  DOCKER IN PRACTICE"
KW = "LAB SETUP  \u00b7  WSL 2"
KC = "CLOSE"


# =============================================================== PART 0 ====
# 1 -- title ---------------------------------------------------------------
s = title_slide(
    deck,
    "Course module 0",
    "Containers,\nwith Docker",
    "What a container is, how Linux makes it work, and the Docker "
    "workflow to know before Kubernetes.",
    "Jacob Rapp   \u00b7   github.com/rappjaco/kubernetes-course",
)
add_notes(s, "Welcome to Module 0. This is the short on-ramp to the rest of "
             "the course: we are not trying to make anyone a Docker expert. "
             "The goal is a working mental model of containers and enough "
             "Docker practice to read a Dockerfile, run a container, and "
             "understand what Kubernetes later schedules. The module runs in "
             "teach-demo blocks: I explain a piece, then we stop and run it. "
             "Everything we run lives in the exercises folder, so you can "
             "follow along or repeat it later.")

# 2 -- agenda --------------------------------------------------------------
s = content(deck, "ORIENTATION", "What this module covers")
parts = [
    ("00", "Why", "The packaging problem, containers vs VMs, and what a "
     "container really is.", ACCENT),
    ("01", "The OS", "Namespaces, cgroups, and the filesystem: the kernel "
     "features Docker drives.", TEAL),
    ("02", "Docker", "Images, containers, ports, volumes, Compose, and the "
     "daily commands.", PURPLE),
    ("\u2192", "Close", "What Docker stops at, and why Kubernetes exists.",
     AMBER),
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
     "**How it runs:** three parts, six demo breaks. After a teaching "
     "block, the slides pause; we open the matching exercise and run it "
     "live.", size=16.5, color=INK2, line_spacing=1.2)
text(s, 0.55, 6.15, 12.2, 0.5,
     "You need a Windows PC with administrator rights and internet access. "
     "Every lab runs in Ubuntu on WSL 2; Demo 00 sets it up.",
     size=11.5, color=MUTED)
add_notes(s, "Set the rhythm before any content. The deck is deliberately "
             "structured as teach, demo, teach, demo. When a dark demo slide "
             "appears, stop presenting: switch to a terminal, open the "
             "exercise file, and let the room follow. The exercises are the "
             "source of truth for commands; the slides only preview them. "
             "Every lab runs in Ubuntu on WSL 2, so ask who already has it. If "
             "few people do, Demo 00 takes longer, so keep the first teaching "
             "block tight.")

# 3 -- section divider -----------------------------------------------------
s = section_slide(deck, "00", "Why containers",
                  "Before Docker and Kubernetes, the problem was simple: the "
                  "application worked on one machine and failed on the next.",
                  ["works on my machine", "VM overhead", "packaging",
                   "isolation", "shared kernel"])
add_notes(s, "Open Part 0 with the problem, not the history. Module 1 covers "
             "the forty-year road from chroot to Docker in detail; here we "
             "only need the pain that containers solve. The pain is "
             "environment drift: the code is the same, but the libraries, "
             "the OS, and the configuration around it are not. Keep this "
             "section short and concrete. Ask for a show of hands: who has "
             "had a bug that only appeared in CI or production? That is the "
             "audience for this module.")

# 4 -- works on my machine ------------------------------------------------
s = content(deck, K0, "The environment is the problem")
text(s, 0.55, 1.55, 12.2, 0.4,
     "The code is identical. The machine around it is not.",
     size=15, color=MUTED)
envs = [
    ("Your laptop", "Python 3.14\nUbuntu 26.04 on WSL 2\napt libraries", ACCENT),
    ("CI runner", "Python 3.11\nUbuntu 24.04\napt libraries", TEAL),
    ("Production", "Python 3.9\nDebian 12\npinned libraries", PURPLE),
]
x = 0.55
for name, body, color in envs:
    rect(s, x, 2.1, 3.85, 2.15, fill=SOFT, line=LINE,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
    rect(s, x + 0.02, 2.12, 3.81, 0.08, fill=color)
    text(s, x + 0.25, 2.35, 3.35, 0.35, name, size=15, bold=True, color=INK)
    text(s, x + 0.25, 2.8, 3.35, 1.2, body, size=12.5, color=MUTED,
         line_spacing=1.25)
    x += 4.15
arrow_right(s, 4.42, 3.0, 0.25, h=0.28, color=FAINT)
arrow_right(s, 8.52, 3.0, 0.25, h=0.28, color=FAINT)
text(s, 0.55, 4.75, 12.2, 1.1,
     "**Containers package the app and its userland** into one artifact, "
     "then run it the same way on every machine.",
     size=20, bold=True, color=INK, align=PP_ALIGN.CENTER, line_spacing=1.15)
text(s, 0.55, 6.15, 12.2, 0.4,
     "The kernel is still the host's. That detail matters later in this module.",
     size=11.5, color=MUTED, align=PP_ALIGN.CENTER)
add_notes(s, "This is the emotional hook: everyone has a works-on-my-machine "
             "story. Walk through the three columns and point out that the "
             "application code is the same in all three. What differs is the "
             "userland around it: language runtime, system libraries, shell, "
             "configuration. A virtual machine fixes this by shipping a whole "
             "OS, which is expensive and slow. A container ships only the "
             "userland and borrows the host kernel. That single sentence is "
             "the rest of the module.")

# 5 -- containers vs VMs ---------------------------------------------------
s = content(deck, K0, "Containers vs virtual machines")
# VM panel
rect(s, 0.55, 1.85, 5.9, 4.35, fill=SOFT, line=LINE,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.04)
text(s, 0.8, 1.98, 5.4, 0.3, "VIRTUAL MACHINES", size=10, bold=True,
     color=ROSE, spc=120)
for i, x in enumerate((0.8, 3.55)):
    rect(s, x, 2.45, 2.55, 2.7, fill=WHITE, line=LINE,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
    text(s, x + 0.16, 2.55, 2.25, 0.3, f"VM {i + 1}", size=12, bold=True,
         color=INK)
    pill(s, x + 0.16, 2.95, 2.2, 0.42, "app", fill=SOFT, color=INK2,
         size=9.5, border=LINE)
    pill(s, x + 0.16, 3.5, 2.2, 0.42, "bins / libs", fill=SOFT, color=INK2,
         size=9.5, border=LINE)
    pill(s, x + 0.16, 4.05, 2.2, 0.42, "guest OS", fill=ROSE_LT, color=ROSE,
         size=9.5, border=LINE)
    text(s, x + 0.16, 4.62, 2.25, 0.35, "boots its own kernel",
         size=8.5, color=MUTED)
rect(s, 0.8, 5.35, 5.4, 0.55, fill=INK2, shape=MSO_SHAPE.ROUNDED_RECTANGLE,
     radius=0.1)
text(s, 0.95, 5.48, 5.1, 0.3, "Host OS + hypervisor", size=10, bold=True,
     color=WHITE)
# Container panel
rect(s, 6.85, 1.85, 5.9, 4.35, fill=SOFT, line=LINE,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.04)
text(s, 7.1, 1.98, 5.4, 0.3, "CONTAINERS", size=10, bold=True,
     color=ACCENT, spc=120)
for i, x in enumerate((7.1, 8.75, 10.4)):
    rect(s, x, 2.45, 1.5, 2.7, fill=WHITE, line=LINE,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
    text(s, x + 0.12, 2.55, 1.26, 0.3, f"ctr {i + 1}", size=11, bold=True,
         color=INK)
    pill(s, x + 0.12, 2.95, 1.26, 0.42, "app", fill=SOFT, color=INK2,
         size=9, border=LINE)
    pill(s, x + 0.12, 3.5, 1.26, 0.42, "bins / libs", fill=SOFT, color=INK2,
         size=8.5, border=LINE)
    text(s, x + 0.12, 4.1, 1.26, 0.7, "no guest OS",
         size=8.5, color=ACCENT_DK, italic=True, align=PP_ALIGN.CENTER,
         line_spacing=1.1)
rect(s, 7.1, 5.35, 5.4, 0.55, fill=ACCENT,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.1)
text(s, 7.25, 5.48, 5.1, 0.3, "Host kernel (shared by every container)",
     size=10, bold=True, color=WHITE)
text(s, 0.55, 6.4, 12.2, 0.35,
     "VMs virtualise hardware. Containers virtualise what a process sees.",
     size=11.5, color=MUTED, align=PP_ALIGN.CENTER)
add_notes(s, "The diagram is the whole comparison. On the left, every VM "
             "carries a guest operating system and its own kernel; the "
             "hypervisor virtualises hardware. On the right, containers carry "
             "only the app and its userland, and share the host kernel. That "
             "is why containers start in milliseconds and VMs take tens of "
             "seconds. It is also why containers are not automatically more "
             "secure: the shared kernel is a real boundary. Do not frame this "
             "as containers replacing VMs; they solve different layers of the "
             "same problem.")

# 6 -- what a container is -------------------------------------------------
s = content(deck, K0, "What a container actually is")
text(s, 0.55, 1.6, 12.2, 0.5,
     "A container is an ordinary Linux process with three things applied.",
     size=20, bold=True, color=INK)
features = [
    ("Namespaces", "What it can see", "PID, network, mount, UTS, IPC, user",
     ACCENT),
    ("cgroups", "What it can use", "CPU, memory, I/O, process count", TEAL),
    ("Root filesystem", "What it can touch",
     "read-only image layers + one writable layer", PURPLE),
]
x = 0.55
for name, tag, detail, color in features:
    rect(s, x, 2.35, 3.85, 2.15, fill=SOFT, line=LINE,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
    rect(s, x + 0.02, 2.37, 3.81, 0.08, fill=color)
    text(s, x + 0.24, 2.55, 3.3, 0.4, name, size=16, bold=True, color=INK)
    text(s, x + 0.24, 2.98, 3.3, 0.3, tag, size=10.5, bold=True, color=color)
    text(s, x + 0.24, 3.3, 3.3, 0.9, detail, size=11.5, color=MUTED,
         line_spacing=1.15)
    x += 4.15
rect(s, 0.55, 4.9, 12.2, 1.2, fill=AMBER_LT,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
text(s, 0.85, 5.05, 11.6, 0.9,
     "**There is no container object in the Linux kernel.** `docker run` "
     "asks the kernel for these features, then starts the process.",
     size=14, color=INK2, line_spacing=1.15)
text(s, 0.55, 6.35, 12.2, 0.3,
     "That is why a container is not a tiny virtual machine.",
     size=11, color=MUTED, align=PP_ALIGN.CENTER)
add_notes(s, "This is the conceptual center of Part 0. A container is not a "
             "kernel primitive; it is a pattern built from three existing "
             "features. Namespaces decide what the process can see, cgroups "
             "decide what it can use, and the root filesystem decides what it "
             "can touch. Say the last line out loud: there is no container "
             "object in Linux. Docker is a user-space tool that assembles "
             "these pieces and gives them a friendly name. If students "
             "remember only one slide from today, make it this one.")

# 7 -- how WSL 2 works -----------------------------------------------------
s = content(deck, KW, "WSL 2: a Linux kernel on Windows")
text(s, 0.55, 1.5, 12.2, 0.35,
     "Containers need a Linux kernel. On Windows, WSL 2 provides a real one.",
     size=13, color=MUTED)
rect(s, 0.55, 1.95, 12.2, 4.3, fill=SOFT, line=LINE,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.04)
text(s, 0.8, 2.08, 5.0, 0.28, "YOUR WINDOWS PC", size=9.5, bold=True,
     color=SLATE, spc=110)
rect(s, 0.8, 2.45, 2.9, 2.85, fill=WHITE, line=LINE,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
text(s, 0.98, 2.58, 2.5, 0.3, "Windows apps", size=12, bold=True, color=INK)
for i, name in enumerate(("Windows Terminal", "browser", "VS Code")):
    pill(s, 0.98, 3.05 + i * 0.5, 2.54, 0.38, name, fill=SOFT, color=INK2,
         size=9.5, border=LINE)
arrow_right(s, 3.8, 3.65, 0.5, h=0.3, color=ACCENT)
rect(s, 4.4, 2.45, 8.1, 2.85, fill=WHITE, line=ACCENT, line_w=1.4,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
text(s, 4.6, 2.55, 7.6, 0.28, "WSL 2  \u00b7  one lightweight VM",
     size=9.5, bold=True, color=ACCENT, spc=80)
rect(s, 4.6, 2.9, 4.9, 1.6, fill=TEAL_LT,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
text(s, 4.8, 3.0, 4.5, 0.3, "Ubuntu", size=12.5, bold=True, color=INK)
for i, name in enumerate(("systemd", "bash", "Docker Engine", "containers")):
    pill(s, 4.8 + (i % 2) * 2.28, 3.4 + (i // 2) * 0.5, 2.18, 0.38, name,
         fill=WHITE, color=INK2, size=9.5, border=LINE)
rect(s, 9.7, 2.9, 2.6, 1.6, fill=SOFT, line=LINE,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
text(s, 9.88, 3.0, 2.25, 0.3, "Other distributions", size=10.5, bold=True,
     color=SLATE)
text(s, 9.88, 3.4, 2.25, 0.9, "Optional. Own files and processes, same "
     "kernel.", size=9.5, color=MUTED, line_spacing=1.12)
rect(s, 4.6, 4.65, 7.7, 0.48, fill=ACCENT,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.12)
text(s, 4.8, 4.77, 7.3, 0.28, "Linux kernel, built by Microsoft", size=10.5,
     bold=True, color=WHITE)
rect(s, 0.8, 5.5, 11.7, 0.52, fill=INK2,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.1)
text(s, 1.0, 5.63, 11.2, 0.28, "Windows + hypervisor", size=10.5, bold=True,
     color=WHITE)
text(s, 0.55, 6.42, 12.2, 0.35,
     "The VM is the only one you need. Every container shares its kernel.",
     size=11.5, color=MUTED, align=PP_ALIGN.CENTER)
add_notes(s, "We just said a container is a Linux process. The obvious "
             "question is: which Linux? On a Windows machine the answer is "
             "WSL 2, the Windows Subsystem for Linux. Windows runs one "
             "lightweight virtual machine with a real Linux kernel, and "
             "manages it for you. Ubuntu runs inside it with its own files, "
             "users, and processes. Install a second distribution and it "
             "shares the same VM and kernel. Connect this to the VM slide: "
             "there is one VM boundary, then many containers inside it. A "
             "likely question is about WSL 1. It translated system calls and "
             "had no Linux kernel, so Docker Engine needs WSL 2.")

# 8 -- working across Windows and Linux ------------------------------------
s = content(deck, KW, "Working across Windows and Ubuntu")
facts = [
    ("Files", "Two filesystems",
     "Work in `/home/you`. Windows drives appear under `/mnt/c`, but "
     "crossing over is slower.", ACCENT),
    ("Network", "One localhost",
     "A port opened in Ubuntu answers at `localhost` in your Windows "
     "browser.", TEAL),
    ("Lifetime", "It can stop when idle",
     "Keep an Ubuntu terminal open. If WSL stops, Docker and its containers "
     "stop too.", PURPLE),
]
x = 0.55
for name, tag, body, color in facts:
    rect(s, x, 1.85, 3.85, 2.2, fill=SOFT, line=LINE,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
    rect(s, x + 0.02, 1.87, 3.81, 0.08, fill=color)
    text(s, x + 0.24, 2.07, 3.35, 0.35, name, size=16, bold=True, color=INK)
    text(s, x + 0.24, 2.48, 3.35, 0.3, tag, size=10.5, bold=True,
         color=color)
    text(s, x + 0.24, 2.82, 3.4, 1.1, body, size=11.5, color=MUTED,
         line_spacing=1.15)
    x += 4.15
code_block(s, 0.55, 4.35, 5.95, 1.85,
           "PS> wsl --list --verbose\n"
           "PS> wsl -d Ubuntu-26.04\n"
           "PS> wsl --terminate Ubuntu-26.04\n"
           "PS> wsl --shutdown",
           size=11, label="PowerShell: manage WSL")
code_block(s, 6.8, 4.35, 5.95, 1.85,
           "$ pwd                 # /home/you\n"
           "$ ls /mnt/c           # the Windows C: drive\n"
           "$ explorer.exe .      # open this folder\n"
           "$ free -h             # memory WSL can use",
           size=11, label="Ubuntu: do the work")
text(s, 0.55, 6.42, 12.2, 0.35,
     "Look at the prompt before you type: `PS C:\\>` is Windows, `you@PC:~$` "
     "is Ubuntu.", size=11.5, color=MUTED, align=PP_ALIGN.CENTER)
add_notes(s, "Three habits prevent most WSL problems. First, keep course "
             "files in the Linux home directory. The Windows drive is visible "
             "under /mnt/c, but it is slower and its permissions behave "
             "differently. Second, localhost works from Windows to Ubuntu "
             "with the default settings, so students can use their normal "
             "browser. Third, WSL can stop an idle distribution after the "
             "last terminal closes, which looks like Docker crashing. Point "
             "at the two panels: PowerShell manages WSL, Ubuntu does the "
             "work. Warn that shutdown stops every distribution, and that "
             "the unregister command deletes a distribution and its files.")

# 9 -- install Ubuntu ------------------------------------------------------
s = content(deck, KW, "Install Ubuntu on WSL 2")
code_block(s, 0.55, 1.85, 6.3, 1.75,
           "PS> wsl --install -d Ubuntu-26.04\n"
           "# restart Windows if asked, then open Ubuntu\n"
           "PS> wsl --update\n"
           "PS> wsl --list --verbose",
           size=11, label="PowerShell, as administrator")
code_block(s, 0.55, 3.85, 6.3, 2.5,
           "$ . /etc/os-release && echo \"$PRETTY_NAME\"\n"
           "Ubuntu 26.04 LTS\n"
           "$ uname -r\n"
           "...-microsoft-standard-WSL2\n"
           "$ ps -p 1 -o comm=\n"
           "systemd",
           size=11, label="Ubuntu: verify")
bullets(s, 7.15, 1.85, 5.6, 4.0, [
    "Needs Windows 11, or Windows 10 version 2004 or later, with "
    "virtualisation enabled.",
    "First launch asks for a **Linux** username and password. They are "
    "separate from Windows.",
    "The password stays invisible as you type. `sudo` asks for it later.",
    "`VERSION` must be **2** in the list.",
    "PID 1 must be **systemd**, because it starts Docker.",
], size=14, gap=10)
rect(s, 7.15, 5.55, 5.6, 0.8, fill=AMBER_LT,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
text(s, 7.38, 5.68, 5.2, 0.6,
     "Already have Ubuntu 24.04 or 26.04 on WSL 2? Skip the install and "
     "verify it.", size=11.5, color=INK2, line_spacing=1.12)
add_notes(s, "One command enables the Windows features and installs Ubuntu. "
             "It needs an administrator PowerShell the first time, and "
             "Windows may ask for a restart. We name Ubuntu 26.04 so everyone "
             "gets the same release; an existing 24.04 also works. On first "
             "launch, students create a Linux account. The invisible password "
             "worries people every time, so say it before they get there. "
             "Then check three things: WSL version 2, a Microsoft WSL2 "
             "kernel, and systemd as PID 1. If installation fails with a "
             "virtualisation error, the fix is in the computer's firmware "
             "settings, so help that student individually.")

# 10 -- demo 0 -------------------------------------------------------------
s = demo_slide(
    deck, "00", "15 MIN", "Set up WSL 2 and Ubuntu",
    "exercises/00-set-up-wsl-ubuntu.md",
    [
        "Install Ubuntu from PowerShell and create your Linux user.",
        "Verify WSL version 2, the Linux kernel, and systemd.",
        "Update Ubuntu and clone the course into `/home`.",
        "Open an Ubuntu web server from your Windows browser.",
    ],
    [
        "PS> wsl --install -d Ubuntu-26.04",
        "PS> wsl --list --verbose",
        "$ uname -r",
        "$ ps -p 1 -o comm=",
        "$ sudo apt update",
    ],
)
add_notes(s, "Stop here until everyone has a working Ubuntu prompt; every "
             "later lab depends on it. Ask people who already have WSL to go "
             "straight to the verification step and then help a neighbor. The "
             "download and the possible restart take the most time, so in a "
             "scheduled class ask students to do this lab beforehand. Watch "
             "for two mistakes: typing Ubuntu commands into PowerShell, and "
             "cloning the course under /mnt/c. The browser check at the end "
             "proves that localhost reaches Ubuntu, which later labs use. "
             "Finish by reminding everyone to leave an Ubuntu terminal open.")

# 11 -- where Docker runs --------------------------------------------------
s = content(deck, KW, "Docker Engine runs inside Ubuntu")
text(s, 0.55, 1.5, 12.2, 0.35,
     "There are two common ways to run Docker on Windows. This course uses "
     "the first.", size=13, color=MUTED)
rows = [
    ["", "Docker Engine in Ubuntu", "Docker Desktop"],
    ["The daemon runs", "in your Ubuntu distribution",
     "in Docker Desktop's own environment"],
    ["Started by", "systemd, when Ubuntu starts", "the Windows app"],
    ["Container processes", "visible from Ubuntu", "not visible from Ubuntu"],
    ["In this course", "**yes**: every lab uses it",
     "no: disconnect it from Ubuntu"],
]
table(s, 0.55, 2.0, 12.2, rows, [2.6, 4.8, 4.8], row_h=0.5, size=11.5)
code_block(s, 0.55, 4.8, 6.3, 1.45,
           "$ type -a docker\n"
           "$ docker info --format '{{.OperatingSystem}}'\n"
           "Ubuntu 26.04 LTS",
           size=11, label="which Docker am I using?")
rect(s, 7.15, 4.8, 5.6, 1.45, fill=AMBER_LT,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
text(s, 7.4, 4.97, 5.1, 1.15,
     "**Already have Docker Desktop?** Keep it, but turn off WSL "
     "integration for Ubuntu and quit it during the labs.",
     size=12.5, color=INK2, line_spacing=1.15)
text(s, 0.55, 6.42, 12.2, 0.35,
     "Same images, same commands. Only the location of the daemon differs.",
     size=11.5, color=MUTED, align=PP_ALIGN.CENTER)
add_notes(s, "Many Windows developers already have Docker Desktop, so settle "
             "this before anyone installs anything. Both options run the same "
             "Linux images with the same CLI. We install Docker Engine inside "
             "Ubuntu because it matches a Linux server and because the next "
             "demo inspects container processes from the host. With Docker "
             "Desktop those processes live outside Ubuntu, so that demo would "
             "show nothing. Nobody has to uninstall Desktop; they turn off "
             "WSL integration for Ubuntu and quit it. Docker recommends "
             "against mixing both in one distribution. The operating-system "
             "line from docker info is the quickest way to tell which daemon "
             "answered.")

# 12 -- demo 1 --------------------------------------------------------------
s = demo_slide(
    deck, "01", "10 MIN", "Install Docker Engine on Ubuntu",
    "exercises/01-install-docker-ubuntu.md",
    [
        "In Ubuntu, check for an existing Docker or Docker Desktop.",
        "Add Docker's official repository and install the engine plus the "
        "Compose plugin.",
        "Enable and start the daemon; verify client and server versions.",
        "Run `hello-world` to prove CLI, daemon, registry, and container.",
    ],
    [
        "$ sudo systemctl enable --now docker",
        "$ sudo docker version",
        "$ sudo docker info",
        "$ sudo docker run --rm hello-world",
        "$ sudo docker compose version",
    ],
)
add_notes(s, "Pause the slides here. Open the exercise file and work through "
             "it in the Ubuntu terminal, not PowerShell. The key teaching "
             "point is that Docker Engine is a daemon plus a CLI, and the "
             "install adds a repository so updates arrive normally. Verify "
             "three things: the client talks to the daemon, the daemon is "
             "running, and hello-world completes. If `docker run` fails with "
             "permission denied, the user is not in the docker group yet; "
             "explain that group membership is root-equivalent before adding "
             "anyone. If the daemon is not running, check systemctl and "
             "journalctl. If docker info says Docker Desktop, return to step "
             "0 of the exercise.")

# 13 -- section divider -----------------------------------------------------
s = section_slide(deck, "01", "How containers use Linux",
                  "Docker is a user-space tool. Isolation, limits, and the "
                  "private filesystem all come from the kernel.",
                  ["namespaces", "cgroups", "overlayfs", "runc",
                   "shared kernel"])
add_notes(s, "Transition from what a container is to how it is built. The "
             "next five slides are the operating-system layer: namespaces, "
             "cgroups, the root filesystem, the runtime chain, and the "
             "consequences of sharing a kernel. Keep the pace brisk. Students "
             "do not need to memorize every namespace type; they need to know "
             "that Docker is orchestrating kernel features, not simulating "
             "hardware. Tell them the demo after this section will let them "
             "see the isolation from both inside and outside the container.")

# 14 -- namespaces ----------------------------------------------------------
s = content(deck, K1, "Namespaces: what a process can see")
text(s, 0.55, 1.55, 12.2, 0.4,
     "A namespace changes what a process can see. Docker creates a fresh set "
     "for each container.", size=13, color=MUTED)
ns = [
    ("PID", "its own process tree; the app is PID 1"),
    ("Network", "own interfaces, IP, routes, ports"),
    ("Mount", "own view of the filesystem"),
    ("UTS", "own hostname and domain name"),
    ("IPC", "own shared memory and semaphores"),
    ("User", "UID/GID mapping to the host"),
]
for i, (name, detail) in enumerate(ns):
    x = 0.55 + (i % 3) * 4.15
    y = 2.05 + (i // 3) * 1.3
    rect(s, x, y, 3.75, 1.1, fill=SOFT, line=LINE,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
    text(s, x + 0.18, y + 0.12, 3.4, 0.3, name, size=12.5, bold=True,
         color=INK)
    text(s, x + 0.18, y + 0.48, 3.4, 0.5, detail, size=9.5, color=MUTED,
         line_spacing=1.1)
code_block(s, 0.55, 4.85, 12.2, 1.45,
           "$ docker run --rm -it alpine sh\n"
           "/ # ps aux              # only this shell and ps\n"
           "/ # hostname            # the container's own name\n"
           "/ # ip addr             # its own network namespace",
           size=10.5, label="inside the container")
text(s, 0.55, 6.45, 12.2, 0.3,
     "The host sees a different PID for the same process. That is the point.",
     size=10.5, color=MUTED, align=PP_ALIGN.CENTER)
add_notes(s, "Namespaces are the visibility layer. PID gives the container "
             "its own process tree, which is why the app can be PID 1 inside "
             "while having a completely different PID on the host. Network "
             "gives it its own interfaces and IP; mount gives it its own "
             "filesystem view; UTS gives it a hostname; IPC isolates shared "
             "memory; user maps UIDs. The code block is deliberately simple: "
             "run alpine, then compare what `ps`, `hostname`, and `ip addr` "
             "show inside with what the host sees. Demo 2 repeats this with a "
             "long-running container and adds the host side.")

# 15 -- cgroups ------------------------------------------------------------
s = content(deck, K1, "cgroups: what a process can use")
bullets(s, 0.55, 1.8, 6.9, 4.8, [
    "cgroups **account for and limit** CPU, memory, I/O, and process count.",
    "The limits belong to a group of processes, not to a container object.",
    "`--memory 256m` caps memory; exceeding it gets the process OOM-killed.",
    "`--cpus 0.5` caps CPU time; `--cpu-shares` is a relative weight under "
    "contention.",
    "`--pids-limit` stops a fork bomb. Modern Linux uses cgroups v2.",
], size=14.5, gap=10)
code_block(s, 7.75, 1.85, 5.0, 2.5,
           "$ docker run -d --name web \\\n"
           "    --memory 256m --cpus 0.5 \\\n"
           "    -p 8080:80 nginx:1.27\n"
           "$ docker stats web",
           size=9.8, label="limits in practice")
text(s, 7.75, 4.65, 5.0, 1.4,
     "**Why it matters:** Kubernetes requests and limits use the same kernel "
     "controls. A Pod without limits can starve its neighbors.",
     size=11.5, color=MUTED, line_spacing=1.15)
add_notes(s, "cgroups are the resource layer. They account for and cap CPU, "
             "memory, block I/O, and the number of processes. The important "
             "mental shift is that a cgroup is a group of processes, not a "
             "container object; Docker translates its flags into cgroup "
             "settings. `--memory` is a hard cap, and exceeding it usually "
             "means the kernel OOM-kills the process. `--cpus` is a quota, "
             "while `--cpu-shares` only matters under contention. `docker "
             "stats` reads the kernel accounting. Tell students this is "
             "exactly what Kubernetes requests and limits map onto later.")

# 16 -- root filesystem ----------------------------------------------------
s = content(deck, K1, "A private root filesystem")
text(s, 0.55, 1.55, 7.2, 0.4,
     "Image layers are read-only. One writable layer sits on top.",
     size=13, color=MUTED)
layers = [
    ("writable layer", "deleted with the container", ACCENT, 2.55),
    ("app code", "COPY . .", PURPLE, 3.3),
    ("packages", "RUN apk add ...", TEAL, 4.05),
    ("base image", "FROM alpine:3.20", SLATE, 4.8),
]
for name, detail, color, y in layers:
    rect(s, 0.55, y, 6.4, 0.62, fill=color,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
    text(s, 0.75, y + 0.16, 2.5, 0.3, name, size=11.5, bold=True,
         color=WHITE)
    text(s, 3.2, y + 0.17, 3.55, 0.3, detail, size=9.5, color=WHITE,
         font=MONO)
text(s, 0.55, 5.6, 6.4, 0.35,
     "The bottom three layers are the image; the top one is the container.",
     size=10, color=MUTED, align=PP_ALIGN.CENTER)
code_block(s, 7.2, 1.55, 5.55, 2.5,
           "# base image\n"
           "FROM alpine:3.20\n"
           "# packages\n"
           "RUN apk add --no-cache python3\n"
           "# app code\n"
           "WORKDIR /app\n"
           "COPY . .\n"
           "CMD [\"python3\", \"-m\", \"http.server\"]\n"
           "# writable layer: added by docker run",
           size=11, label="Dockerfile")
bullets(s, 7.2, 4.2, 5.55, 2.25, [
    "Layers are **immutable** and content-addressed; a layer is identified "
    "by a hash.",
    "`overlay2` unions the layers: reads fall through, writes go to the top.",
    "The writable layer is **discarded** when the container is removed.",
    "Rebuilds reuse unchanged layers, which is why Dockerfile order matters.",
], size=11.5, gap=5)
text(s, 7.2, 6.55, 5.55, 0.35,
     "Every container from the same image shares the read-only layers.",
     size=10.5, color=MUTED, line_spacing=1.15)
add_notes(s, "This connects the filesystem to the image. An image is a stack "
             "of read-only layers; starting a container adds one writable "
             "layer on top. The storage driver, usually overlay2 on Linux, "
             "unions them so the process sees one filesystem. Reads fall "
             "through to the image layers; writes land in the top layer and "
             "disappear when the container is removed. That is why container "
             "data is disposable by default and why volumes exist. It also "
             "explains build caching: unchanged layers are reused, so copying "
             "dependency manifests before source code makes rebuilds faster. "
             "Match each Dockerfile line to its layer on the left; the writable "
             "layer has no line because `docker run` creates it.")

# 17 -- image to process ---------------------------------------------------
s = content(deck, K1, "From image to running process")
boxes = [
    ("Registry", "docker.io", TEAL),
    ("Image", "read-only layers", PURPLE),
    ("containerd", "lifecycle", ACCENT),
    ("runc", "OCI runtime", AMBER),
    ("Process", "your app", ROSE),
]
x = 0.55
for name, sub, color in boxes:
    rect(s, x, 2.1, 2.1, 1.3, fill=SOFT, line=LINE,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
    rect(s, x + 0.02, 2.12, 2.06, 0.07, fill=color)
    text(s, x + 0.15, 2.3, 1.8, 0.3, name, size=13, bold=True, color=INK)
    text(s, x + 0.15, 2.68, 1.8, 0.5, sub, size=9.5, color=MUTED,
         line_spacing=1.1)
    x += 2.45
# callers of containerd, drawn above its box
rect(s, 5.0, 1.3, 3.0, 0.5, fill=SOFT, line=LINE,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
text(s, 5.0, 1.41, 3.0, 0.3, "dockerd  /  Kubernetes", size=13, bold=True,
     color=INK, align=PP_ALIGN.CENTER)
arrow_down(s, 6.36, 1.84, w=0.28, h=0.23, color=FAINT)
for ax in (2.67, 5.12, 7.57, 10.02):
    arrow_right(s, ax, 2.65, 0.25, h=0.28, color=FAINT)
text(s, 0.55, 3.9, 12.2, 0.4,
     "`docker run` pulls if needed, creates, and starts. The daemon "
     "delegates; it does not run your process.",
     size=14, color=INK2)
code_block(s, 0.55, 4.65, 6.0, 1.5,
           "$ docker run -d --name web nginx:1.27\n"
           "# pull -> create -> start -> run\n"
           "$ docker ps\n"
           "$ docker exec -it web sh",
           size=10.5, label="the path in one command")
bullets(s, 6.85, 4.6, 5.9, 2.2, [
    "**containerd** is a long-running service: it pulls and stores images "
    "and manages each container's lifecycle.",
    "**runc** is a short-lived tool: it sets up namespaces and cgroups, "
    "starts the process, then exits.",
    "A small **shim** stays behind to watch the running container.",
], size=12, gap=6)
add_notes(s, "This is the Docker architecture without the marketing. The CLI "
             "sends a request to the daemon; the daemon asks containerd to "
             "manage the image and container lifecycle; containerd asks runc "
             "to create the process according to the OCI runtime spec. The "
             "daemon itself does not become your application. The registry is "
             "just a store of layers; Docker Hub is the default. In our setup "
             "this whole pipeline runs inside Ubuntu on WSL 2, because "
             "containers need a Linux kernel and Windows does not have one. "
             "That detail explains most platform confusion. Kubernetes calls "
             "containerd directly, through CRI, so it does not need dockerd.")

# 18 -- shared kernel ------------------------------------------------------
s = content(deck, K1, "One kernel, many containers")
text(s, 0.55, 1.55, 12.2, 0.5,
     "Containers do not boot an OS. They share the host kernel.",
     size=22, bold=True, color=INK, align=PP_ALIGN.CENTER)
facts = [
    ("Fast and small",
     "No guest OS to boot: containers start in milliseconds and cost "
     "megabytes.", TEAL),
    ("Portable",
     "The same image runs on any Linux host with a compatible kernel and "
     "architecture.", ACCENT),
    ("Weaker isolation",
     "A kernel bug can cross containers. A VM adds a hypervisor boundary.",
     ROSE),
    ("On your machine",
     "The host kernel is the WSL 2 kernel. Ubuntu and every container "
     "share it.", PURPLE),
]
for i, (name, body, color) in enumerate(facts):
    x = 0.55 + (i % 2) * 6.3
    y = 2.3 + (i // 2) * 1.5
    rect(s, x, y, 5.9, 1.3, fill=SOFT, line=LINE,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
    rect(s, x + 0.02, y + 0.02, 0.07, 1.26, fill=color)
    text(s, x + 0.25, y + 0.16, 5.4, 0.3, name, size=13.5, bold=True,
         color=INK)
    text(s, x + 0.25, y + 0.55, 5.35, 0.65, body, size=10.5, color=MUTED,
         line_spacing=1.12)
rect(s, 0.55, 5.45, 12.2, 1.0, fill=AMBER_LT,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
text(s, 0.85, 5.6, 11.6, 0.75,
     "Rootless Docker and user namespaces reduce the risk, but they do not "
     "turn a container into a VM.", size=12, color=INK2, line_spacing=1.15)
add_notes(s, "The shared kernel is the trade-off in one slide. It gives "
             "containers their speed and density, and it gives them their "
             "security weakness: a kernel vulnerability is shared by every "
             "container on the host. VMs add a hypervisor boundary at the "
             "cost of a guest OS. Portability has a caveat too: a Linux image "
             "needs a Linux kernel, which is why we run Docker inside WSL 2 "
             "on Windows. Hardening options include rootless "
             "Docker, user namespaces, seccomp, and AppArmor or SELinux. "
             "Kubernetes nodes are Linux for exactly this reason.")

# 19 -- demo 2 -------------------------------------------------------------
s = demo_slide(
    deck, "02", "8 MIN", "See the isolation from the host",
    "exercises/02-see-isolation.md",
    [
        "Start a long-running container in the background.",
        "From inside, inspect the process tree, hostname, network, and mounts.",
        "From Ubuntu, the host, find the same process and its cgroup.",
        "Compare what changed and what stayed the same.",
    ],
    [
        "$ docker run -d --name iso alpine:3.20 sleep 3600",
        "$ docker exec -it iso sh",
        "/ # ps aux",
        "/ # hostname",
        "$ docker inspect iso",
    ],
)
add_notes(s, "Now make the abstractions visible. In these labs, the host is "
             "Ubuntu, not Windows. Start Alpine in the background, then open a shell inside it and run ps, hostname, "
             "ip addr, and mount. On the host, run ps, lsns, and inspect the "
             "cgroup. The goal is not to memorize commands; it is to see the "
             "same process from two viewpoints. The container thinks it is "
             "PID 1 with its own hostname and network; the host sees an "
             "ordinary process with a different PID. Use lsns in Ubuntu to "
             "show the namespace list. Remind students that this isolation is "
             "real but shares one kernel.")

# 20 -- section divider ----------------------------------------------------
s = section_slide(deck, "02", "Docker in practice",
                  "Enough Docker to build, run, inspect, and clean up a "
                  "container, without turning this into a Docker course.",
                  ["run", "build", "ports", "volumes", "compose"])
add_notes(s, "Now move from mechanism to workflow. This part is deliberately "
             "practical: images, containers, ports, logs, volumes, Compose, "
             "and cleanup. The goal is fluency with the commands a Kubernetes "
             "developer uses every day, not Docker certification. Keep "
             "referring back to the kernel primitives: a container is still "
             "just a process, an image is still a stack of layers, and a "
             "volume is how you keep data out of the writable layer. The demo "
             "breaks after this section are where the commands become muscle "
             "memory.")

# 21 -- lifecycle ----------------------------------------------------------
s = content(deck, K2, "Run, stop, remove")
bullets(s, 0.55, 1.8, 6.9, 4.8, [
    "`docker run` pulls if needed, creates, and starts in one step.",
    "`docker ps` shows running containers; `-a` includes stopped ones.",
    "`docker logs` reads stdout/stderr; log to the console, not a file.",
    "`docker exec` starts a new process in a running container.",
    "`docker stop` sends SIGTERM, then SIGKILL after a grace period.",
], size=14.5, gap=10)
code_block(s, 7.7, 1.85, 5.1, 4.6,
           "$ docker run -d --name web nginx:1.27\n"
           "$ docker ps\n"
           "$ docker logs -f web\n"
           "$ docker exec -it web sh\n"
           "/ # exit\n"
           "$ docker stop web\n"
           "$ docker rm web",
           size=10.5, label="container lifecycle")
add_notes(s, "Walk the lifecycle in order. `docker run` is a convenience "
             "that pulls the image if it is missing, creates a container, and "
             "starts it. `docker ps` is the running view; `-a` reveals the "
             "stopped ones, which is where beginners usually find the "
             "container they thought was gone. `docker logs` reads stdout and "
             "stderr, so applications should log to the console. `docker "
             "exec` starts an additional process inside a running container; "
             "it is not a remote shell into a VM. `docker stop` asks nicely "
             "with SIGTERM, then kills after a grace period. `--rm` is a good "
             "habit for one-off containers.")

# 22 -- images and registries ----------------------------------------------
s = content(deck, K2, "Images, tags, and registries")
bullets(s, 0.55, 1.8, 6.9, 4.8, [
    "An image is a stack of read-only layers plus metadata: command, ports, "
    "environment.",
    "The name is `[registry/]repository[:tag]`; Docker Hub is the default.",
    "A tag is a movable pointer. `latest` is a default tag, not a version "
    "guarantee.",
    "A digest (`@sha256:...`) pins exact content.",
    "`docker pull` downloads layers; `docker push` uploads them.",
], size=14, gap=10)
code_block(s, 7.7, 1.85, 5.1, 3.3,
           "$ docker pull nginx:1.27\n"
           "$ docker images\n"
           "$ docker tag nginx:1.27 me/nginx:demo\n"
           "$ docker push me/nginx:demo",
           size=10, label="images and tags")
text(s, 7.7, 5.4, 5.1, 1.0,
     "**Before `push`:** log in to the registry with `docker login`, and use "
     "a repository you own.", size=10.5, color=MUTED, line_spacing=1.15)
add_notes(s, "An image is more than layers: it also carries metadata such as "
             "the default command, exposed ports, and environment. The name "
             "has three optional parts: registry, repository, and tag. Docker "
             "Hub is the default registry, and `latest` is the default tag; "
             "neither is magic. A tag is a pointer that can move, which is why "
             "production deployments should pin a digest or a specific "
             "version. `docker pull` downloads layers, `docker push` uploads "
             "them; both require access to the registry. The exercise does not "
             "push to Docker Hub, but students should understand the path.")

# 23 -- Dockerfile ---------------------------------------------------------
s = content(deck, K2, "Build an image with a Dockerfile")
code_block(s, 0.55, 1.85, 6.1, 4.7,
           "# Dockerfile\n"
           "FROM python:3.12-slim\n"
           "WORKDIR /app\n"
           "COPY requirements.txt .\n"
           "RUN pip install -r requirements.txt\n"
           "COPY . .\n"
           "EXPOSE 8000\n"
           "CMD [\"python\", \"app.py\"]\n"
           "\n"
           "$ docker build -t myapp:0.1 .",
           size=9.8, label="Dockerfile + build")
bullets(s, 6.95, 1.8, 5.8, 4.8, [
    "`FROM` sets the base; every later layer builds on it.",
    "`COPY` and `RUN` create layers. Put dependency installs before app "
    "code for cache hits.",
    "`EXPOSE` documents a port; it does not publish it.",
    "`CMD` is the default process. One container should have one main "
    "process.",
    "`.dockerignore` keeps the build context small and secrets out.",
], size=13, gap=10)
text(s, 6.95, 6.0, 5.8, 0.55,
     "Layer order is a performance decision, not a style choice.",
     size=10.5, color=MUTED, italic=True)
add_notes(s, "Read the Dockerfile top to bottom and connect each instruction "
             "to a layer. FROM picks the base image; WORKDIR sets the working "
             "directory; COPY brings in the dependency manifest; RUN installs "
             "dependencies; COPY brings in the source; EXPOSE documents the "
             "port; CMD is the default process. The order matters because "
             "Docker caches layers: copy the manifest and install "
             "dependencies before copying source, so code changes do not "
             "invalidate the expensive install layer. EXPOSE is metadata, not "
             "a firewall rule; `-p` publishes. A .dockerignore file keeps the "
             "build context small and avoids leaking local secrets.")

# 24 -- ports, logs, exec --------------------------------------------------
s = content(deck, K2, "Ports, logs, and getting inside")
code_block(s, 0.55, 1.85, 6.3, 4.7,
           "$ docker run -d --name web -p 8080:80 nginx:1.27\n"
           "$ sleep 2\n"
           "$ curl http://localhost:8080\n"
           "$ docker logs -f web\n"
           "$ docker exec -it web sh\n"
           "/ # ls /usr/share/nginx/html\n"
           "/ # exit\n"
           "$ docker stop web && docker rm web",
           size=9.6, label="publish, inspect, enter")
bullets(s, 7.15, 1.8, 5.6, 4.8, [
    "`-p host:container` publishes a port; without it the container is "
    "reachable only on the Docker network.",
    "`-d` runs detached; the process keeps running in the background.",
    "Logs go to stdout/stderr; `docker logs` reads them.",
    "`docker exec` adds a process to a running container.",
    "`docker stop` is graceful; `docker rm` deletes the stopped container.",
], size=13, gap=10)
add_notes(s, "This is the daily debugging loop. `-p 8080:80` maps host port "
             "8080 to container port 80; without a mapping, the service is "
             "reachable only from inside Docker's network. `-d` detaches, so "
             "the container keeps running after the command returns. Logs go "
             "to stdout and stderr, which is why `docker logs` can read them; "
             "writing logs to a file inside the container is an anti-pattern. "
             "`docker exec` starts a new process in the running container, "
             "usually a shell, for inspection. `docker stop` is graceful; "
             "`docker rm` deletes the stopped container. The published port also "
             "answers at localhost in the Windows browser.")

# 25 -- volumes ------------------------------------------------------------
s = content(deck, K2, "Data that outlives the container")
text(s, 0.55, 1.55, 12.2, 0.4,
     "The writable layer dies with the container. Persist what matters.",
     size=13, color=MUTED)
rows = [
    ["", "Named volume", "Bind mount"],
    ["Managed by", "Docker", "You"],
    ["Syntax", "-v appdata:/data", "-v /host/path:/data"],
    ["Best for", "databases, durable app data", "local development, config"],
    ["After docker rm", "still there", "host files unchanged"],
]
table(s, 0.55, 2.0, 12.2, rows, [2.2, 5.0, 5.0], row_h=0.55, size=11)
code_block(s, 0.55, 5.0, 12.2, 1.2,
           "$ docker volume create appdata\n"
           "$ docker run -d -v appdata:/data postgres:16\n"
           "$ docker run --rm -v \"$PWD/site:/usr/share/nginx/html:ro\" nginx:1.27",
           size=9.5, label="named volume and bind mount")
text(s, 0.55, 6.4, 12.2, 0.3,
     "A bind mount is just a host directory. A named volume is Docker-managed "
     "storage.", size=10, color=MUTED, align=PP_ALIGN.CENTER)
add_notes(s, "Containers are disposable, so data needs a home outside the "
             "writable layer. A named volume is created and managed by Docker; "
             "it survives `docker rm` and is the right default for database "
             "data. A bind mount points at a host directory; it is ideal for "
             "local development because edits on the host appear immediately, "
             "and `:ro` makes the mount read-only. The table is the decision "
             "guide: who manages it, what the syntax looks like, what it is "
             "best for, and what happens after the container is removed. "
             "On WSL, keep bind-mounted directories in the Linux filesystem; "
             "paths under /mnt/c are slower and handle permissions "
             "differently.")

# 26 -- compose ------------------------------------------------------------
s = content(deck, K2, "Compose: several containers, one file")
code_block(s, 0.55, 1.85, 6.3, 4.7,
           "services:\n"
           "  web:\n"
           "    image: nginx:1.27\n"
           "    ports:\n"
           "      - \"8080:80\"\n"
           "    volumes:\n"
           "      - ./site:/usr/share/nginx/html:ro\n"
           "  cache:\n"
           "    image: redis:7",
           size=10.5, label="compose.yaml")
bullets(s, 7.15, 1.8, 5.6, 4.8, [
    "`docker compose up -d` creates the network, containers, and volumes.",
    "Services reach each other by name: `web` can connect to `cache`.",
    "`docker compose down` removes the containers and network.",
    "Use it for local development and small single-host stacks.",
    "It is not a scheduler: no multi-node placement or self-healing.",
], size=13, gap=10)
text(s, 7.15, 6.0, 5.6, 0.55,
     "Compose v2 is `docker compose`, not the old `docker-compose` binary.",
     size=10, color=MUTED, italic=True)
add_notes(s, "Compose is the Docker-native answer to running several "
             "containers together. The YAML declares services; `docker "
             "compose up -d` creates a network, starts the containers, and "
             "wires the service names into DNS, so web can reach cache by "
             "name. `docker compose down` removes the containers and the "
             "network, but named volumes survive unless you add `-v`. Use "
             "Compose for local development and small single-host stacks. It "
             "is not a scheduler: it does not place workloads across nodes or "
             "reconcile a desired state. That gap is exactly what Kubernetes "
             "fills, which is the next slide.")

# 27 -- cleanup / cheat sheet ---------------------------------------------
s = content(deck, K2, "Cleanup and the daily cheat sheet")
rows = [
    ["Task", "Command"],
    ["List running / all", "docker ps · docker ps -a"],
    ["Logs", "docker logs -f <name>"],
    ["Shell inside", "docker exec -it <name> sh"],
    ["Stop / remove", "docker stop <name> · docker rm <name>"],
    ["Images / remove", "docker images · docker rmi <image>"],
    ["Disk usage", "docker system df"],
    ["Prune unused", "docker system prune -a --volumes"],
]
table(s, 0.55, 1.85, 12.2, rows, [3.6, 8.6], row_h=0.45, size=10.5)
rect(s, 0.55, 6.0, 12.2, 0.65, fill=ROSE_LT,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
text(s, 0.8, 6.12, 11.7, 0.4,
     "`prune -a --volumes` is destructive: it removes unused images and "
     "named volumes. Read the prompt.", size=10.5, color=ROSE,
     line_spacing=1.1)
add_notes(s, "This is the slide to photograph. The commands are the ones "
             "students will use most: list, logs, exec, stop, remove, images, "
             "disk usage, prune. Make the destructive warning explicit: "
             "`docker system prune -a --volumes` removes unused images, "
             "networks, and named volumes, and it does not ask twice. On a "
             "shared machine, never run it without checking `docker system "
             "df` first and understanding what will disappear. Encourage the "
             "habit of `--rm` for one-off containers and named volumes for "
             "anything that matters.")

# 28 -- demo 3 -------------------------------------------------------------
s = demo_slide(
    deck, "03", "8 MIN", "Build and run your own image",
    "exercises/03-build-an-image.md",
    [
        "Add a Dockerfile to a tiny static site.",
        "Build the image and tag it locally.",
        "Run it on a published port and change the HTML.",
        "Rebuild and watch Docker reuse the cached layers.",
    ],
    [
        "$ docker build -t my-site:0.1 .",
        "$ docker run -d -p 8081:80 my-site:0.1",
        "$ sleep 2",
        "$ curl http://localhost:8081",
        "$ docker image history my-site:0.1",
    ],
)
add_notes(s, "Pause and build something. The exercise uses a tiny static "
             "site and a four-line Dockerfile, so the focus stays on the "
             "workflow rather than the application. Build the image, tag it, "
             "run it on a different host port, and curl it. Then change the "
             "HTML and rebuild; point out that the base layers are reused and "
             "only the copy layer changes. `docker image history` shows the "
             "layers. If the build is slow, use the time to explain that the "
             "build context is sent to the daemon, which is why .dockerignore "
             "matters.")

# 29 -- demo 4 -------------------------------------------------------------
s = demo_slide(
    deck, "04", "8 MIN", "Ports, logs, and persistence",
    "exercises/04-ports-logs-volumes.md",
    [
        "Run nginx detached and publish a host port.",
        "Read logs and open a shell in the running container.",
        "Write data into a named volume, remove the container, read it back.",
        "Bind-mount a host directory and edit a file live.",
    ],
    [
        "$ docker run -d --name web -p 8080:80 nginx:1.27",
        "$ docker logs -f web",
        "$ docker exec -it web sh",
        "$ docker volume create appdata",
    ],
)
add_notes(s, "This demo turns the lifecycle, ports, logs, and volumes into "
             "one workflow. Start nginx, publish a port, then read logs and "
             "open a shell. Next, create a named volume, write a file from one "
             "container, remove that container, and read the file from a new "
             "one. That is the clearest possible proof that the writable layer "
             "is disposable and the volume is not. Finish with a bind mount "
             "and edit a host file while the container serves it. Clean up "
             "everything at the end, including the volume if you created it "
             "only for the demo.")

# 30 -- demo 5 -------------------------------------------------------------
s = demo_slide(
    deck, "05", "8 MIN", "Compose it and clean up",
    "exercises/05-compose-and-cleanup.md",
    [
        "Define web and cache services in `compose.yaml`.",
        "Start the stack and confirm both containers are running.",
        "Reach the web service and inspect the Compose network.",
        "Tear it down and prune what is no longer used.",
    ],
    [
        "$ docker compose up -d",
        "$ docker compose ps",
        "$ sleep 2",
        "$ curl http://localhost:8080",
        "$ docker compose down",
        "$ docker system df",
    ],
)
add_notes(s, "The last demo puts several containers under one file. Start the "
             "stack, show both services running, and curl the web service. "
             "Use `docker compose logs` and `docker network inspect` to show "
             "that Compose created a network and that service names resolve. "
             "Then run `docker compose down` and `docker system df` to show "
             "what was cleaned up and what remains. Close by asking the room "
             "what would happen if the host rebooted or the web container "
             "died. Compose has restart policies, but it does not reschedule "
             "across machines. That is the bridge to Kubernetes.")

# 31 -- what Docker stops at ----------------------------------------------
s = content(deck, KC, "What Docker stops at")
rows = [
    ["", "Docker (single host)", "Kubernetes (cluster)"],
    ["Scope", "one machine", "many machines"],
    ["Scheduling", "you choose the host", "scheduler places Pods"],
    ["Self-healing", "restart policy only", "controllers reconcile"],
    ["Rollouts", "manual or Compose", "Deployments roll out"],
    ["Discovery", "Compose DNS, one host", "Services + cluster DNS"],
    ["Desired state", "imperative commands", "declarative API"],
]
table(s, 0.55, 1.85, 12.2, rows, [2.2, 4.6, 5.4], row_h=0.55, size=10.5)
text(s, 0.55, 5.95, 12.2, 0.7,
     "Docker packages and runs a container. Kubernetes decides where it "
     "runs and keeps it there.", size=14, bold=True, color=INK,
     align=PP_ALIGN.CENTER, line_spacing=1.15)
add_notes(s, "This is the bridge slide. Docker runs containers on one host; "
             "it can restart a container with a restart policy, but it does "
             "not schedule across a cluster, reconcile a desired state, or "
             "roll out a new version with zero downtime. Compose is a local "
             "convenience, not an orchestrator. Docker Swarm exists, but it is "
             "out of scope for this course; Kubernetes is the orchestrator we "
             "use. Make the distinction concrete with a failure story: if the "
             "host dies, the containers die with it. Kubernetes can place the "
             "replacement on another node because it stores desired state in "
             "the API, not in a local Compose file.")

# 32 -- mental model -------------------------------------------------------
s = content(deck, KC, "The mental model in three sentences")
text(s, 0.55, 1.55, 12.2, 0.4,
     "If you remember nothing else, remember these three.",
     size=13, color=MUTED)
model = [
    ("1", "Isolate", "A container is a Linux process with namespaces, "
     "cgroups, and a private root filesystem.", ACCENT),
    ("2", "Package", "An image is a read-only template; a container adds "
     "one writable layer.", TEAL),
    ("3", "Run", "Docker builds and runs containers on one host.",
     PURPLE),
]
x = 0.55
for num, name, body, color in model:
    rect(s, x, 2.05, 3.85, 3.0, fill=SOFT, line=LINE,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
    num_badge(s, x + 0.24, 2.25, 0.5, num, fill=color, size=14)
    text(s, x + 0.24, 2.9, 3.35, 0.4, name, size=19, bold=True, color=INK)
    text(s, x + 0.24, 3.4, 3.35, 1.4, body, size=12.5, color=MUTED,
         line_spacing=1.15)
    x += 4.15
text(s, 0.55, 5.45, 12.2, 0.6,
     "Kubernetes adds the fourth verb: **orchestrate**.",
     size=22, bold=True, color=ACCENT_DK, align=PP_ALIGN.CENTER)
text(s, 0.55, 6.2, 12.2, 0.4,
     "That is the whole course in one sentence.",
     size=12, color=MUTED, align=PP_ALIGN.CENTER)
add_notes(s, "Close the conceptual loop. Isolate: the process gets its own "
             "view, limits, and filesystem. Package: the image is the "
             "read-only template, the container adds one writable layer. Run: "
             "Docker builds and runs it on one host. Kubernetes adds the "
             "fourth verb, orchestrate: it schedules the container, watches "
             "it, replaces it, and connects it to the rest of the system. Ask "
             "the room to say the three verbs back. If they can, they have the "
             "mental model the rest of the course assumes.")

# 33 -- closing ------------------------------------------------------------
s, idx = deck.blank()
rect(s, 0, 0, SW, SH, fill=INK)
rect(s, 0, 0, 0.22, SH, fill=ACCENT)
ring = rect(s, SW - 3.4, -1.4, 4.0, 4.0, line=ACCENT, line_w=1.6,
            shape=MSO_SHAPE.OVAL)
set_alpha_line(ring, 18)
text(s, 1.0, 1.15, 10.0, 0.3, "WHAT'S NEXT", size=10, bold=True,
     color=ACCENT_LT, spc=160)
text(s, 1.0, 1.55, 11.0, 1.3, "Module 1:\nKubernetes, From the Ground Up",
     size=38, bold=True, color=WHITE, line_spacing=0.95)
text(s, 1.02, 3.45, 10.8, 0.9,
     "You know what a container is. Module 1 explains the API that schedules "
     "them across a cluster.", size=15, color=ACCENT_LT, line_spacing=1.3)
rect(s, 1.02, 4.75, 5.6, 0.55, fill=RGBColor(0x1E, 0x29, 0x3B),
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.2)
text(s, 1.25, 4.9, 5.2, 0.3, "github.com/rappjaco/kubernetes-course",
     size=10.5, color=WHITE, font=MONO)
text(s, 1.02, 6.2, 10.8, 0.6,
     "Before Module 1: run every exercise in "
     "modules/00-containers-with-docker/exercises/, then build a container "
     "image from scratch.", size=11, color=MUTED, line_spacing=1.2)
text(s, SW - 1.2, 7.05, 0.8, 0.3, str(idx), size=8.5, color=FAINT,
     align=PP_ALIGN.RIGHT)
add_notes(s, "Close the module and set the homework. The exercises folder "
             "contains the WSL, Docker, isolation, build, runtime, and "
             "Compose labs; students should be able to complete them without "
             "the slides. The one exercise to insist on is installing Docker "
             "and building an image from a Dockerfile, because Module 1 will "
             "assume they have seen an image and a running container. Point "
             "at the repo, remind them the deck and exercises are there, and "
             "preview Module 1: the API, the control loop, and the objects "
             "that schedule the containers they just ran.")

# ------------------------------------------------------------------ save --
cp = deck.prs.core_properties
cp.title = "Containers with Docker"
cp.subject = "Course Module 0 \u2014 A practical primer before Kubernetes"
cp.author = "Jacob Rapp"
cp.keywords = "containers, docker, wsl, ubuntu, linux, namespaces, cgroups, course"

OUT.parent.mkdir(parents=True, exist_ok=True)
add_acronym_keys(deck)
add_acronym_appendix(deck)
add_project_appendix(deck, [
    "Docker Engine", "Docker Compose", "containerd", "runc"])
deck.save(OUT)
print(f"wrote {OUT} ({deck.count} slides)")
