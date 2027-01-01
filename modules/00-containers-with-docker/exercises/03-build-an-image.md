# Exercise 03 — Build an image

**Demo break:** 03 · **Time:** 8 minutes

## Goal

Write a Dockerfile, build a static-site image, run it, change the site, and
watch Docker reuse the cached layers.

## Prerequisites

Docker Engine is installed in Ubuntu on WSL 2 (exercises 00 and 01). Run every
command in the Ubuntu terminal, and keep the project in your Linux home
directory rather than under `/mnt/c`.

## Step 1 — Create a project

```bash
mkdir -p ~/docker-lab/site
cd ~/docker-lab
```

Create the page:

```bash
cat > site/index.html <<'EOF'
<!doctype html>
<html>
  <head><title>Hello</title></head>
  <body>
    <h1>Hello from my container</h1>
  </body>
</html>
EOF
```

## Step 2 — Write the Dockerfile

```bash
cat > Dockerfile <<'EOF'
FROM nginx:1.27-alpine
COPY site/ /usr/share/nginx/html/
EXPOSE 80
EOF
```

Read it top to bottom:

- `FROM` chooses the base image. It already contains nginx and its userland.
- `COPY` adds your site to the directory nginx serves.
- `EXPOSE 80` documents the port; it does not publish it.

## Step 3 — Build and run

```bash
echo "--- BUILD ---"; docker build -t my-site:0.1 .
docker run -d --name my-site -p 8081:80 my-site:0.1
sleep 2
echo "--- PAGE ---"; curl http://localhost:8081
```

You should see the HTML (HyperText Markup Language) from `site/index.html`. The `-p 8081:80` maps host port
8081 to container port 80.

Open `http://localhost:8081` in your Windows browser too. WSL forwards
`localhost` to Ubuntu.

## Step 4 — Change the site and rebuild

Open the page in an editor:

```bash
nano site/index.html
```

Change only the `<h1>` line, from this:

```html
<h1>Hello from my container</h1>
```

to this:

```html
<h1>Version 2</h1>
```

In nano, press `Ctrl+O` then `Enter` to save, and `Ctrl+X` to exit. Then:

```bash
echo "--- REBUILD ---"; docker build -t my-site:0.2 .
docker run -d --name my-site-2 -p 8082:80 my-site:0.2
sleep 2
echo "--- NEW PAGE ---"; curl http://localhost:8082
```

The rebuild should be faster than the first build: the `FROM` layer is
unchanged, so Docker reuses it. Only the `COPY` layer changes.

Inspect the layers:

```bash
echo "--- IMAGE LAYERS ---"; docker image history my-site:0.2
```

The history shows the base image layers and the layer created by `COPY`.

## Step 5 — Cleanup

```bash
docker rm -f my-site my-site-2
docker rmi my-site:0.1 my-site:0.2
```

## Checkpoint

- [ ] `docker build` completed and tagged the image.
- [ ] The container served your HTML on port 8081.
- [ ] The second build reused the cached base layer.
- [ ] `docker image history` showed the image layers.

## Notes

- The `.` at the end of `docker build` is the **build context**: Docker sends
  that directory to the daemon. Keep it small with a `.dockerignore` file.
- A tag such as `0.1` is just a label. It does not enforce a versioning scheme.
- For a real application, put dependency installation in its own layer before
  copying source code, so code changes do not invalidate the dependency cache.
