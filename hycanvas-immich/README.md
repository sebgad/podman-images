# hycanvas-immich

[HyCanvas](https://github.com/hyscaler/HyCanvas) 0.4 with one addition: an Immich
panel in the editor. Every user connects their own Immich with their own API key in
the settings; photos they place are copied into HyCanvas' uploads. Published as
`docker.io/sebgad/hycanvas-immich`, tagged `0.4` and with the exact version, for
example `v0.4.1-immich`.

The complete source is the upstream release named by the version, plus
[patches/](patches/). Both are licensed under the
[GNU AGPL 3.0](https://github.com/hyscaler/HyCanvas/blob/main/LICENSE).

Works with Immich 3.2 and later; checked with 3.4.3 and 4.0.1.

## Settings

| Variable | Meaning |
| --- | --- |
| `IMMICH_URL` | Address of the Immich server, e.g. `https://immich.example.com`. Without it the feature is off and invisible. |

Everything else is upstream's. The keys are stored in one additional table,
encrypted with `AI_SECRET`. The official image ignores that table, so switching back
to `docker.io/hycanvas/hycanvas:0.4` works.

## Build

`build.sh` takes the newest `v0.4.*` release, applies the patches, runs the
frontend and backend tests (without those that need a database) and builds the image. If a patch does not apply or a test
fails, it exits non-zero and there is no new image. 3 GB of
memory are enough for it, 1.4 GB are not; on a single fast core it takes 10 minutes.

## When the patch no longer fits

In a HyCanvas checkout, with the new release in place of `v0.4.2`:

```bash
git clone https://github.com/hyscaler/HyCanvas.git && cd HyCanvas
git switch -c immich-connector v0.4.1            # the release the patch was made for
git apply --index ../podman-images/hycanvas-immich/patches/immich-connector.patch
git commit -m "Immich connector"
git rebase --onto v0.4.2 v0.4.1                  # solve the conflicts
git diff --full-index --binary v0.4.2 HEAD > ../podman-images/hycanvas-immich/patches/immich-connector.patch
```

A failing "covers every key in the base catalog" test means HyCanvas gained a
language: add the `*immich*` texts to that file in `frontend/public/locales/`.
