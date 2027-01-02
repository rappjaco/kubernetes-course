# Exercise 00 — Set up WSL 2 and Ubuntu

**Demo break:** 00 · **Time:** 15 minutes, plus a possible Windows restart

## Goal

Install Ubuntu on Windows with WSL 2, confirm that it runs a real Linux kernel
with systemd, and put the course files in the Linux filesystem. Every other lab
in this course runs inside this Ubuntu environment.

## How WSL 2 works

Containers need a Linux kernel, and Windows does not have one. WSL 2 (Windows
Subsystem for Linux) supplies it:

```text
Windows
├── Windows Terminal, browser, VS Code
└── WSL 2 lightweight VM (managed by Windows)
    ├── Linux kernel, built by Microsoft
    └── Ubuntu: your files, systemd, bash, Docker Engine
```

- WSL 2 runs one lightweight virtual machine. You do not configure or boot it
  yourself.
- Every WSL 2 distribution shares that VM and its kernel, but has its own
  filesystem, users, and processes.
- Containers you start later are processes on that same kernel.

## Which terminal am I in?

This lab uses two shells. Each code block says which one it needs.

| Shell | Prompt looks like | Used for |
| --- | --- | --- |
| PowerShell | `PS C:\Users\you>` | installing and managing WSL |
| Ubuntu (bash) | `you@PC:~$` | everything else in the course |

## Prerequisites

- Windows 11, or Windows 10 version 2004 (build 19041) or later.
- Administrator rights for the first install.
- Hardware virtualisation enabled. In Task Manager, **Performance > CPU** (central processing unit) should
  show **Virtualisation: Enabled**.
- 16 GB of RAM (random-access memory) recommended. By default WSL 2 can use up to half of the
  machine's memory, and Module 1 needs about 4 GB.

## Step 0 — Is Ubuntu already installed?

In **PowerShell**:

```powershell
echo "--- WSL DISTROS ---"; wsl --list --verbose
```

If an Ubuntu 24.04 or 26.04 distribution is listed with `VERSION` 2, skip to
step 3. The distribution may be called `Ubuntu` rather than `Ubuntu-26.04`. Use
the name from your own list wherever this course says `Ubuntu-26.04`.

## Step 1 — Install WSL and Ubuntu

Right-click **PowerShell** or **Terminal** in the Start menu, choose **Run as
administrator**, then run:

```powershell
wsl --install -d Ubuntu-26.04
```

This enables the Windows features WSL needs and downloads Ubuntu. If Windows
asks you to restart, restart before continuing.

If WSL was already installed, update it too:

```powershell
wsl --update
```

## Step 2 — Create your Linux user

If Ubuntu did not open by itself, open it from the Start menu or run:

```powershell
wsl -d Ubuntu-26.04
```

The first launch asks for a username and password.

- They belong to Ubuntu and are separate from your Windows account.
- Nothing appears while you type the password. That is normal.
- Remember the password: `sudo` asks for it.

## Step 3 — Verify the setup

In **PowerShell**:

```powershell
echo "--- WSL VERSION ---"; wsl --version
echo "--- WSL DISTROS ---"; wsl --list --verbose
```

Ubuntu must show `VERSION` 2. If it shows 1, convert it:

```powershell
wsl --set-version Ubuntu-26.04 2
```

In **Ubuntu**:

```bash
echo "--- UBUNTU ---"; . /etc/os-release && echo "$PRETTY_NAME"
echo "--- KERNEL ---"; uname -r
echo "--- PID 1 ---"; ps -p 1 -o comm=
```

Expected:

- The release is Ubuntu 24.04 or 26.04.
- The kernel name normally ends in `microsoft-standard-WSL2`.
- Process ID (PID) 1 is `systemd`. Docker Engine runs as a systemd service, so this matters.

If PID 1 is not `systemd`, see [Troubleshooting](#troubleshooting).

## Step 4 — Update Ubuntu and install basic tools

In **Ubuntu**:

```bash
sudo apt update
sudo apt upgrade -y
sudo apt install -y ca-certificates curl git nano
```

## Step 5 — Get the course files

Keep them in your Linux home directory, not under `/mnt/c`:

```bash
cd ~
git clone https://github.com/rappjaco/kubernetes-course.git
cd ~/kubernetes-course
echo "--- CURRENT FOLDER ---"; pwd
```

The path should start with `/home/`. If you already have a clone somewhere else
in the Linux filesystem, use that path instead of `~/kubernetes-course` in the
later labs.

## Step 6 — See both sides

Look at the Windows drive from Ubuntu:

```bash
echo "--- WINDOWS DRIVE ---"; ls /mnt/c
```

Open the current Linux directory in Windows File Explorer:

```bash
explorer.exe .
```

The two filesystems can reach each other, but crossing between them is slower.
Files the labs use belong in `/home`.

Now check the network. Start a small web server in Ubuntu:

```bash
python3 -m http.server 8000 --bind 127.0.0.1
```

Open `http://localhost:8000` in your **Windows** browser. You should see a
directory listing. WSL forwards `localhost` from Windows to Ubuntu, so the
later labs work in your Windows browser too. Press `Ctrl+C` to stop the server.

## Starting and stopping WSL

Run these in **PowerShell**:

| Command | What it does |
| --- | --- |
| `wsl -d Ubuntu-26.04` | Open a shell in Ubuntu |
| `wsl --list --verbose` | Show distributions, state, and WSL version |
| `wsl --terminate Ubuntu-26.04` | Stop this distribution |
| `wsl --shutdown` | Stop **every** distribution and the VM |

**Keep an Ubuntu terminal open during the labs.** WSL can stop an idle
distribution after its last terminal closes, and that stops Docker and your
containers with it. Files on disk are kept.

> **Destructive warning:** `wsl --unregister <name>` permanently deletes that
> distribution and every file in it. It is not a restart command.

## Optional — change the memory limit

Only do this if WSL needs a different limit. Create or edit `.wslconfig` in your
Windows user folder. In **PowerShell**:

```powershell
notepad "$env:USERPROFILE\.wslconfig"
```

```ini
[wsl2]
memory=8GB
```

Save your work in every distribution, then run `wsl --shutdown` and reopen
Ubuntu. Check the result with `free -h`.

## Troubleshooting

**`wsl --install` only prints help text**

WSL is already present. List the available names, then install one:

```powershell
echo "--- AVAILABLE DISTROS ---"; wsl --list --online
wsl --install -d Ubuntu-26.04
```

**The download hangs at 0.0%**

```powershell
wsl --install --web-download -d Ubuntu-26.04
```

**Error `0x80370102`, or a message about virtualisation**

Enable virtualisation (Intel VT-x, short for Virtualisation Technology, or AMD-V, also called SVM or Secure Virtual Machine) in the computer's BIOS/UEFI (Basic Input/Output System or Unified Extensible Firmware Interface)
settings. If Windows itself runs in a virtual machine, that VM needs nested
virtualisation.

**PID 1 is not `systemd`**

In Ubuntu, open the WSL settings for this distribution:

```bash
sudo nano /etc/wsl.conf
```

Make sure it contains this section, keeping any other settings:

```ini
[boot]
systemd=true
```

Then run `wsl --shutdown` in PowerShell and reopen Ubuntu.

## Checkpoint

- [ ] `wsl --list --verbose` shows Ubuntu with `VERSION` 2.
- [ ] `ps -p 1 -o comm=` prints `systemd`.
- [ ] The course files are under `/home`, not `/mnt/c`.
- [ ] A server in Ubuntu answered in your Windows browser.

Next: [exercise 01 — Install Docker Engine on Ubuntu](01-install-docker-ubuntu.md).
