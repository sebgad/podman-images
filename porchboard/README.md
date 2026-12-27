# Porchboard

A design tool for the browser, based on
[HyCanvas](https://github.com/hyscaler/HyCanvas) 0.4, with an Immich panel in the
editor. Every user connects their own Immich with their own API key in the settings;
photos they place are copied into the uploads. Published as
`docker.io/sebgad/porchboard`, tagged `0.4` and with the exact version, for example
`v0.4.1-immich`. It also fixes four security holes of the release, see
[below](#security-fixes).

Porchboard is not made, endorsed or supported by HyScaler, the maker of HyCanvas.

The complete source is the upstream release named by the version, plus
[patches/](patches/) and [rebrand/](rebrand/). All of it is licensed under the
[GNU AGPL 3.0](https://github.com/hyscaler/HyCanvas/blob/main/LICENSE) (`AGPL-3.0-only`).
The image carries the license and upstream's notices in `/usr/share/licenses/hycanvas/`.

[patches/source-link.patch](patches/source-link.patch) makes the app offer this source to
everyone who uses it, as section 13 of the license asks: on the sign-in and sign-up
pages, on shared links and in the settings. Whoever publishes or hosts a version with
further changes has to point `SOURCE_URL` in `frontend/src/components/SourceNotice.tsx`
to their own source. The patch builds on the Immich patch and uses its texts.

Works with Immich 3.2 and later; checked with 3.4.3 and 4.0.1.

## Settings

| Variable | Meaning |
| --- | --- |
| `IMMICH_URL` | Address of the Immich server, e.g. `https://immich.example.com`. Without it the feature is off and invisible. |

Everything else is upstream's. The keys are stored in one additional table,
encrypted with `AI_SECRET`. The official image ignores that table, so switching back
to `docker.io/hycanvas/hycanvas:0.4` works.

## Name and logo

HyCanvas' [trademark policy](https://github.com/hyscaler/HyCanvas/blob/main/TRADEMARKS.md)
asks a modified version to use its own name and logo. After the patches, the build runs
[rebrand/rebrand.sh](rebrand/rebrand.sh): it changes the name in the app, its emails and
its translations, and copies the pictures in [rebrand/files/](rebrand/files/) over
upstream's. If the old name is left somewhere or upstream has added a picture, the
build stops and says where. `rebrand/build-icons.py` draws all pictures anew.

Unchanged, so that data and setups keep working: the `.hyc` file format, the database,
all variables, and the `hycanvas` command in the container. New workspaces start with a
Porchboard brand kit instead of the HyCanvas one; kits that exist already stay as they are.

This was `docker.io/sebgad/hycanvas-immich` before. To move, only change the image name.

## Security fixes

[patches/security-fixes.patch](patches/security-fixes.patch) is independent of the
Immich panel and closes four holes in v0.4.1:

- **Account takeover without a login.** Without SMTP, password reset and sign-in links
  could be read by anyone at `/api/v1/auth/dev/outbox` unless cookies were `Secure`.
  That address now answers only with `DEV_OUTBOX=true`, and never with
  `NODE_ENV=production`. Do not set it on a real instance.
- **Viewers could become editors.** Everyone who could see a design could read its
  share links, edit links included. Now only people who may share the design can.
  Links from before may already be known: rotate edit links in the share dialog.
- **Any user could crash the server** with a small crafted `.xlsx` or an oversized page.
  Text extraction and server-side PNG, JPG and MP4 rendering now have limits. A page
  over 150 megapixels at the requested scale is refused with an error.
- **API keys could hand out edit access.** A key with only the `export` scope could
  create an edit link. That now needs the `write` scope too, over REST and MCP.

[patches/npm-updates.patch](patches/npm-updates.patch) raises the npm packages with known
vulnerabilities in v0.4.1 (vite, ws, parse5, semver) to their fixed versions. When it no
longer applies to a new release, delete it, run `npm audit` there, and if anything is
left, make it anew: `npm audit fix --package-lock-only`, then
`git diff --full-index --binary` into the file. vite is pinned twice in `package.json`
and has to be raised by hand.

[patches/go-updates.patch](patches/go-updates.patch) does the same for the Go modules
(golang.org/x/net, golang.org/x/crypto). When it no longer applies, delete it and check
the trivy report of the new image. If it still lists Go modules, make the patch anew in
`backend/`: `go get <module>@<fixed version>`, `go mod tidy`, then
`git diff --full-index --binary` into the file.

The runtime image is Alpine, not Debian 12 as upstream: Debian 12 ships ffmpeg 5.1 with
hundreds of known vulnerabilities and no fixes for them.

## Colours

[patches/porchlight-theme.patch](patches/porchlight-theme.patch) gives the app the
colours of the homelab's Porchlight brand kit: blue and indigo instead of plum, slate
greys in dark mode. It changes looks only, no data and no designs;
delete the file to get upstream's colours back.

The values are in `frontend/src/theme.config.mjs`. When the patch no longer applies to a
new release, solve the conflicts as [below](#when-a-patch-no-longer-fits), in that file
first. Then run `node scripts/gen-theme.mjs`, which writes the generated files anew.

## Build

`build.sh` takes the newest `v0.4.*` release, applies the patches, renames it, runs the
frontend and backend tests (without those that need a database) and builds the image. If a patch does not apply or a test
fails, it exits non-zero and there is no new image. 3 GB of
memory are enough for it, 1.4 GB are not; on a single fast core it takes 10 minutes.

## When a patch no longer fits

Shown for the Immich patch; `security-fixes.patch` works the same way, on a branch of
its own. Drop it once upstream has fixed the holes. In a HyCanvas checkout, with the new release in place of `v0.4.2`:

```bash
git clone https://github.com/hyscaler/HyCanvas.git && cd HyCanvas
git switch -c immich-connector v0.4.1            # the release the patch was made for
git apply --index ../podman-images/porchboard/patches/immich-connector.patch
git commit -m "Immich connector"
git rebase --onto v0.4.2 v0.4.1                  # solve the conflicts
git diff --full-index --binary v0.4.2 HEAD > ../podman-images/porchboard/patches/immich-connector.patch
```

A failing "covers every key in the base catalog" test means HyCanvas gained a
language: add the `*immich*` texts and `errors.api_page_too_large_to_render` to that
file in `frontend/public/locales/`.
