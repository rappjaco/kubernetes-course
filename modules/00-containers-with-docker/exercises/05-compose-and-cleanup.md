# Exercise 05 — Compose and cleanup

**Demo break:** 05 · **Time:** 8 minutes

## Goal

Run a two-service stack with Docker Compose, confirm the services can talk to
each other, then tear it down and clean up safely.

## Prerequisites

Docker Engine and the Compose plugin are installed in Ubuntu on WSL 2 (exercises
00 and 01). Run every command in the Ubuntu terminal.

## Step 1 — Create the project

```bash
mkdir -p ~/docker-lab/compose/site
cd ~/docker-lab/compose
```

Create a page:

```bash
cat > site/index.html <<'EOF'
<h1>Compose says hello</h1>
EOF
```

## Step 2 — Write compose.yaml

```bash
cat > compose.yaml <<'EOF'
services:
  web:
    image: nginx:1.27
    ports:
      - "8080:80"
    volumes:
      - ./site:/usr/share/nginx/html:ro
  cache:
    image: redis:7
EOF
```

Compose creates a network for this project. The `web` and `cache` service names
resolve to each other, so a real application could reach Redis at `cache:6379`.

## Step 3 — Start the stack

```bash
docker compose up -d
echo "--- SERVICES ---"; docker compose ps
echo "--- LOGS ---"; docker compose logs
sleep 2
echo "--- PAGE ---"; curl http://localhost:8080
```

You should see two containers running and the page you created. The page is also
at `http://localhost:8080` in your Windows browser.

## Step 4 — Prove the services are on the same network

```bash
echo "--- REDIS PING ---"; docker compose exec cache redis-cli ping
```

Redis replies `PONG`. The `web` and `cache` containers share a Compose network;
that is how the service name `cache` resolves.

Inspect the network if you want to see it:

```bash
echo "--- NETWORKS ---"; docker network ls
echo "--- NETWORK DETAILS ---"; docker network inspect "$(basename "$PWD")_default"
```

The exact network name is `<project>_default`, where the project name defaults
to the directory name.

## Step 5 — Tear it down

```bash
docker compose down
echo "--- SERVICES ---"; docker compose ps
```

`docker compose down` removes the containers and the Compose network. It keeps
named volumes by default; `docker compose down -v` also removes them.

## Step 6 — Inspect disk usage and clean up

```bash
echo "--- DISK USAGE ---"; docker system df
docker system prune
```

`docker system prune` removes stopped containers, unused networks, dangling
images, and build cache. It is much safer than the `-a --volumes` variant.

> **Destructive warning:** `docker system prune -a --volumes` also removes
> unused images and named volumes. Never run it on a shared host without
> checking `docker system df` and knowing what will be deleted.

## Checkpoint

- [ ] `docker compose up -d` started both services.
- [ ] `curl http://localhost:8080` returned your page.
- [ ] `docker compose exec cache redis-cli ping` returned `PONG`.
- [ ] `docker compose down` removed the containers and network.

## Where Compose stops

Compose is excellent for local development and small single-host stacks. It is
not a scheduler: it does not place containers across machines, reconcile a
desired state, or roll out a new version across a cluster. That is the gap
Module 1 — Kubernetes, From the Ground Up — starts from.
