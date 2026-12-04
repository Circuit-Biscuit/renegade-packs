# Renegade packs

The data packs of [Renegade](https://github.com/Circuit-Biscuit/renegade), the browser: what its
mechanisms aim at, kept apart from its code so a fix reaches people the same day, without a
release (Renegade's `docs/DECISIONS.md`, D11; `docs/specs/updater.md`, "Packs").

Each folder is a pack. Renegade carries a copy of every pack (its `packs/` folder, the seed copy)
and asks here for newer versions, checks each against the pack key compiled into it, and uses a
version only if every file is the one signed. A version that fails to load is set aside and the
one before it used again.

| Pack | What | Used by Renegade |
|---|---|---|
| `shield-core` | Shield's own data: stand-ins for blocked scripts, the integrity allowlist, list-free heuristics, tracking parameters, redirect trackers, sponsored-content rules, SponsorBlock's settings, anti-adblock wall phrases, wall loaders, the sites big sites serve their own code from (`owners.json`), the limits on recipes and the players a rebuilt page links to | At once; `recipe-limits.json`, `wall-loaders.txt` and the script stand-ins from the next start |
| `sites` | Built-in recipes for particular sites, one file each (YouTube) | At once |
| `consent` | Cookie Monster: DuckDuckGo's autoconsent and its rules, and Renegade's tables | From the next start |
| `lists` | The index of filter lists and host lists: where each comes from, its mirrors, whether it is on by default | From the next start |
| `search` | The search engines the address bar offers, and the default | From the next start |
| `destinations` | How the address bar groups the pages of a site into destinations (URL patterns) | From the next start |
| `crlset` | Chromium's certificate revocation list (Google's CRLSet), base64 | From the next start |
| `models` | The local AI's model catalog | From the next start |
| `nudges` | The free-alternative nudges | From the next start |
| `translate` | The languages the page translator names and offers: code, the language detector's code, English and native names; the on-device translator's engine and models (`models.json`: addresses, sizes, hashes) and the engine's glue (`bergamot-translator.js`). The files themselves are assets of a `translate-models-<date>` release of this repository, Renegade's copy of Mozilla's (MPL-2.0, Renegade D178) | From the next start |

`shield-core`'s `scriptlets.json` is not here: Renegade's renderer reads the copy built into the
app until the scriptlets travel with the page rules.

## Changing a pack

1. Change its files in a pull request. A recipe in `sites` that changes needs its next version:
   raise `version`, and the number at the end of `id`. (Renegade keeps a recipe version it has.)
2. After the merge, start the **Sign packs** workflow by hand (Actions › Sign packs › Run
   workflow). It writes the `manifest.json` of each pack that changed, with its version one up,
   signs it (`manifest.json.sig`) and commits both. Renegade sees the new version at its next
   check, within six hours.

Files keep their bytes: `.gitattributes` turns line-ending conversion off, because the signature
covers the bytes.

## The key

Packs are signed with Ed25519. The private key is this repository's Actions secret
`PACK_SIGNING_KEY`, used only by the Sign packs workflow; the public half is
`pack-signing.pub.pem` here and is compiled into Renegade (`packaging/signing/`). Renegade's
`SECURITY.md` says how keys are kept and rotated. `tools/sign.py --key <file>` signs by hand where
the key is at hand.

## Where Renegade fetches from

Renegade fetches from `https://raw.githubusercontent.com/Circuit-Biscuit/renegade-packs/main/`.
A run can be pointed at a local copy (`renegade --packs-source=http://127.0.0.1:8000/`).

## Licences

Renegade's own data here is under the GNU Affero General Public License 3.0 or later, like
Renegade (`LICENSE`). Two packs carry others' work under their licences:

- `shield-core/stand-ins.json`: uBlock Origin's stand-ins, GPL-3.0
  ([gorhill/uBlock](https://github.com/gorhill/uBlock)).
- `consent/autoconsent.js` and `consent/rules.json`: DuckDuckGo's
  [autoconsent](https://github.com/duckduckgo/autoconsent), MPL-2.0, unchanged.
- `crlset/crl-set.b64`: Google's CRLSet, under the Chromium component's BSD-style licence
  (`crlset/license.txt`).
- `shield-core/sponsorblock.json` is Renegade's; the segments it fetches are SponsorBlock's,
  CC BY-NC-SA 4.0 ([sponsor.ajay.app](https://sponsor.ajay.app)), never kept here.
