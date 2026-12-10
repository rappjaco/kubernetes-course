# Exercise 04 — Ports, logs, and persistence

**Demo break:** 04 · **Time:** 8 minutes

## Goal

Publish a container port, read its logs, enter the running container, persist
data in a named volume, and bind-mount a host directory.

## Prerequisites

Docker Engine is installed. You have completed exercises 01–03, or you already
know how to run and build containers.

## Step 1 — Run nginx and publish a port

```bash
docker run -d --name web -p 8080:80 nginx:1.27
docker ps
curl -I http://localhost:8080
```

`-p 8080:80` maps host port 8080 to container port 80. Without `-p`, the
container is reachable only from Docker's internal network.

## Step 2 — Read logs and enter the container

```bash
docker logs web
docker exec -it web sh
```

Inside the container:

```sh
ls /usr/share/nginx/html
exit
```

`docker exec` starts a new process inside the running container. It is not a
remote login to a separate machine.

## Step 3 — Persist data in a named volume

Create a volume, write a file from one container, remove that container, and
read the file from a new one:

```bash
docker volume create appdata
docker run --rm -v appdata:/data alpine:3.20 \
    sh -c 'echo hello-from-the-volume > /data/hello.txt'
docker run --rm -v appdata:/data alpine:3.20 cat /data/hello.txt
```

The second container prints `hello-from-the-volume`. The data survived the
first container because it was stored in the volume, not in the writable layer.

Inspect the volume:

```bash
docker volume ls
docker volume inspect appdata
```

## Step 4 — Bind-mount a host directory

Create a host directory and a page:

```bash
mkdir -p ~/docker-lab/site
cat > ~/docker-lab/site/index.html <<'EOF'
<h1>Host edit</h1>
EOF
```

Run nginx with the host directory mounted read-only:

```bash
docker run -d --name bind -p 8082:80 \
    -v "$HOME/docker-lab/site:/usr/share/nginx/html:ro" nginx:1.27
curl http://localhost:8082
```

Edit `~/docker-lab/site/index.html` on the host, then curl again. The change
appears immediately because the container is reading the host directory, not a
copy.

> On Fedora or RHEL with SELinux enforcing, a bind mount may need a `:z` or
> `:Z` suffix before `:ro`, depending on your Docker SELinux configuration. If
> the container cannot read the file, check the host's SELinux mode and Docker's
> SELinux setting.

## Step 5 — Cleanup

```bash
docker rm -f web bind
docker volume rm appdata
```

## Checkpoint

- [ ] The nginx container answered on `http://localhost:8080`.
- [ ] `docker logs` and `docker exec` worked.
- [ ] The named volume survived the first container's removal.
- [ ] The bind mount served a file edited on the host.

## Ports and firewalls

Docker publishes ports through its own forwarding rules, which can bypass host
firewall rules managed by `ufw` or `firewalld`. For local-only services, publish
on localhost explicitly:

```bash
docker run -d -p 127.0.0.1:8080:80 nginx:1.27
```

That keeps the port off external interfaces.
