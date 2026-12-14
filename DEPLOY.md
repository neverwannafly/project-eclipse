# Deploying to API Frenzy

Two public static sites:

| Site | URL | Source |
|---|---|---|
| `eclipse-42-guide` | https://eclipse-42-guide-dp-s0-alively.apifrenzy.com | `guide/index.html` + `guide/assets/` |
| `eclipse-42-demo` | https://eclipse-42-demo-dp-s0-alively.apifrenzy.com | `render/demo/index.html` |

## Setup (once)

```sh
npm install -g @api-frenzy/cli
af-cli login
```

## Deploy

Run from the repo root. Each block copies only the public files into a temporary
folder, so sources, tools and the PDF are not published.

### 3D demo

```sh
d=$(mktemp -d)
cp render/demo/index.html "$d/"
af-cli deploy static "$d" --name eclipse-42-demo
```

### Guide

```sh
d=$(mktemp -d)
cp -R guide/assets "$d/"
sed 's|href="../render/demo/index.html"|href="https://eclipse-42-demo-dp-s0-alively.apifrenzy.com/"|' \
  guide/index.html > "$d/index.html"
af-cli deploy static "$d" --name eclipse-42-guide
```

The `sed` points the "Open the 3D demo" link at the demo site.

## Roll back

```sh
af-cli releases <slug>
af-cli rollback <slug> <version-number>
```

Slugs: `eclipse-42-guide-c0bdd170`, `eclipse-42-demo-05387f43`.
