# Running and deploying

The app is one Docker image. The live version runs on [Hamravesh Darkube](https://docs.hamravesh.com). The same image runs on a computer for development and tests, and only settings differ.

## Live, on Darkube

| Darkube app | What it is |
|---|---|
| `nobati` | Our image from `registry.hamdocker.ir`. Keeps nothing on disk, so it can restart or be replaced at any time. |
| `nobati-db` | Darkube's ready-made MongoDB, with a disk, a daily backup, and **internet access switched off** |

**Address.** Darkube gives every app a free address, `<name>.darkube.app`, and we use that. No domain has to be bought. A plain IP address is not a good fit: browsers allow installing the app, offline use and the phone's share button only over https, which needs a name. Darkube also [charges for a dedicated IP](https://hamravesh.com/pricing). A domain can be added later in the console, and then only `PUBLIC_URL` changes.

### First time

1. In the [console](https://console.hamravesh.com), open the container registry and copy the registry address, username and password.
2. On the computer that builds the image, run `docker login registry.hamdocker.ir` and type them there. **They never go into the project, a commit or a chat.**
3. Create `nobati-db` from the ready-made MongoDB. Copy its internal address and password.
4. Create `nobati` from a Docker image: the image address and tag, service port `8000` named `http`, readiness path `/api/health`, 1 replica, and the settings below. Both apps must be in the same cluster and namespace, or they cannot reach each other.
5. Choose the `darkube.app` address, switch on the SSL certificate and `HTTPS Redirect`.

### Every release

Releases happen only when the founder asks, from a `main` where `./check all` passes.

1. `docker build --platform linux/amd64 -t registry.hamdocker.ir/nobati/nobati:<commit> .`
2. `docker push registry.hamdocker.ir/nobati/nobati:<commit>`
3. Set the new tag in the console. Darkube starts the new version and stops the old one when the new one is ready.

The tag is always the short commit ID, never `latest`, so it is clear what is running. **To go back**, set the previous tag. Darkube documents no rollback button. Steps 1 to 3 can become one command later with Darkube's deploy token, which is a secret as well.

### Still to check in the console

The documentation leaves these open. They are settled in milestone 1, by putting an empty page online before there is much to break.

- The exact image path inside the registry. We expect `registry.hamdocker.ir/nobati/nobati`, after the account name `nobati`. The first push will show it.
- Whether an app can use the private registry directly. One page describes it, another says to ask support.
- Which MongoDB versions are offered. The app needs no replica set.
- The smallest sizes on offer, and the real monthly cost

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
| `PUBLIC_URL` | `http://localhost:8000` | `https://<name>.darkube.app`. Used in invite links. With https, cookies are sent only over https. |
| `MONGO_URL` | the `mongo` service | `mongodb://root:<password>@nobati-db.<namespace>.svc:27017/?authSource=admin`. Secret. Take host and port from the console. |
| `CLIENT_IP_HEADER` | empty | `X-Real-Ip`, which Darkube's proxy sets. Without it, everyone would count as one address in QUAL-8. |
| `TEST_MODE` | `off` | Always `off` |
| `IMAGE_REGISTRY`, `PIP_INDEX`, `NPM_REGISTRY` | the official ones | Only used while building |

## Data

Darkube backs up the database disk daily by default. Before a risky release, take one more by hand from the console. Deleting the `nobati-db` app deletes its data. A backup contains people's names and ratings, so treat it as private.
