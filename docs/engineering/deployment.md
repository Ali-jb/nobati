# Running and deploying

The app is one Docker image. The live version runs on [Hamravesh Darkube](https://docs.hamravesh.com). The same image runs on a computer for development and tests, and only settings differ.

## Live, on Darkube

| Darkube app | What it is |
|---|---|
| `nobati` | Our image from `registry.hamdocker.ir`. Keeps nothing on disk, so it can restart or be replaced at any time. |
| `nobabit-mongo` | Darkube's ready-made MongoDB 6.0.7, with a disk and **internet access switched off**. The spelling is the real name. |

Online since 2026-12-30 at **https://nobati.darkube.ir**, in cluster `hamravesh-c11` and namespace `nobati`.

**Address.** Darkube gives every app a free address, and we use the `.darkube.ir` one. Not `.darkube.app`: inside Iran the whole of it is filtered. No domain has to be bought. A plain IP address is not a good fit: browsers allow installing the app, offline use and the phone's share button only over https, which needs a name. Darkube also [charges for a dedicated IP](https://hamravesh.com/pricing). A domain can be added later in the console, and then only `PUBLIC_URL` changes.

### First time

1. In the [console](https://console.hamravesh.com), open the container registry and copy the registry address, username and password.
2. On the computer that builds the image, run `docker login registry.hamdocker.ir` and type them there. **They never go into the project, a commit or a chat.**
3. Create the ready-made MongoDB with 0.5 CPU, 512 MB RAM and 1 GB of disk. Copy its internal address and password.
4. Create `nobati` from a Docker image: the image address and tag, service port `8000` with the name `main` that Darkube fills in, readiness path `/api/health`, 0.5 CPU, 256 MB RAM, 1 replica, and the settings below. Both apps must be in the same cluster and namespace, or they cannot reach each other.
5. Choose the `darkube.ir` address, switch on the SSL certificate and `HTTPS Redirect`.

### Every release

Releases happen only when the founder asks, from a `main` where `./check all` passes.

1. `docker build --platform linux/amd64 -t registry.hamdocker.ir/nobati/nobati:<commit> .`
2. `docker push registry.hamdocker.ir/nobati/nobati:<commit>`
3. Set the new tag in the console. Darkube starts the new version and stops the old one when the new one is ready.

The tag is always the short commit ID, never `latest`, so it is clear what is running. **To go back**, set the previous tag. Darkube documents no rollback button. Steps 1 to 3 can become one command later with Darkube's deploy token, which is a secret as well.

### Still open

- The real monthly cost
- MongoDB 6.0 gets no more updates from its makers. That is fine for a demo. Before a real launch, move to a newer version.

## On a computer, for development and tests

```
docker compose up
```

Then open `http://localhost:8000`. It starts the app and `mongo:8.0`, with data in the volume `nobati-data`.

## The image

- Screens are built with Node, then copied into a small Python image that serves both screens and API.
- Listens on `0.0.0.0`, runs without root rights, writes no files, and ends open requests before it stops.
- **Building inside Iran:** servers abroad are often very slow, so `.env` can point to mirrors: `IMAGE_REGISTRY=hub.hamdocker.ir/library`, `PIP_INDEX=https://package-mirror.liara.ir/repository/pypi/simple/` and `NPM_REGISTRY=https://package-mirror.liara.ir/repository/npm/`. Package fingerprints are fixed in the lock files, so a mirror cannot change a package unnoticed.

## Settings

On Darkube they are the app's environment variables. On a computer they are in `.env`, which is never committed; `.env.example` lists them.

| Setting | Default | On Darkube |
|---|---|---|
| `PUBLIC_URL` | `http://localhost:8000` | `https://nobati.darkube.ir`. With https, cookies are sent only over https. |
| `MONGO_URL` | the `mongo` service | `mongodb://root:<password>@nobabit-mongo.nobati.svc:27017/?authSource=admin`. Secret. Without it, houses are kept only in memory and are lost at the next restart. |
| `CLIENT_IP_HEADER` | empty | `X-Real-Ip`, which Darkube's proxy sets. Without it, everyone would count as one address in QUAL-8. |
| `TEST_MODE` | `off` | Always `off` |
| `IMAGE_REGISTRY`, `PIP_INDEX`, `NPM_REGISTRY` | the official ones | Only used while building |

## Data

Darkube backs up the database disk daily by default. Before a risky release, take one more by hand from the console. Deleting the database app deletes its data. A backup contains people's names and ratings, so treat it as private.
