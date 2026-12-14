# KROV — krov nad glavom za Barič

Crypto donation page for the families left without homes after the Barič
explosion on 12 December 2026. Serbian at `/`, English at `/en`.

**Live:** https://krov-baric.vercel.app
**Repo:** https://github.com/uncowed1337-design/krov-baric

Only one address serves the site. The per-deployment `*-<hash>-*.vercel.app`
URL that Vercel mints for every build sits behind Vercel authentication, and
the account-named aliases (`<project>-<owner>.vercel.app`,
`<project>-git-main-<owner>.vercel.app`) are deleted, so they return 404. The
account slug itself was renamed to `krovbaric`, so no personal handle appears
in any hostname the platform generates.

No framework, no build step at runtime. One page, one stylesheet, two small
scripts, an inline QR sprite, seven self-hosted woff2 files.

## Run it locally

```powershell
python dev.py            # http://127.0.0.1:8000
```

`dev.py` serves the static files and answers `/api/total` from the real chain
endpoints, so the page behaves exactly as it will in production.

## The page, in order

1. headline, lead, and the winter line — the honest deadline
2. the money goal with a progress bar that reads from the wallets
3. the dead, named, with what each of them did in the last minutes
4. six households, each with a person count, what the house lost and the sum it needs
5. the price list, so an amount means something (sourced, with links)
6. what the page does not do
7. three things to verify before sending
8. the donate panel: quick amounts, five networks, one QR per coin
9. contact and sharing

The names in 3 and 4 are the ones the families and the Serbian press had
already published between 12 and 14 December (Blic, Telegraf, Kurir). The house
figures are estimates of materials and labour, and the page says so.

Quick amounts rewrite the wallet deep link so the sum arrives prefilled. That
needs a euro rate, so `/api/total` returns prices alongside the total.

Balances: Solana JSON-RPC, Etherscan v2, BSC public JSON-RPC, TronGrid,
mempool.space. Prices: CoinGecko, falling back to Coinbase, keeping the last
good quote per coin so a rate limit never renders an empty figure.

## Build

```powershell
pip install qrcode pillow
python build.py          # regenerates the QR sprite and og.png
python verify_qr.py      # decodes every QR and checks the address matches
```

`build.py` is idempotent: it replaces the sprite block in both pages, so it is
safe to run after editing either file.

There is no card tab. The page is crypto only: five networks, five wallets, and
no link to any third-party payment form.

## Wallets

| Network | Asset | Address |
|---|---|---|
| Solana | SOL, USDC (SPL), USDT (SPL) | `DsRqf5YAJau1Ju5NL84eFFvNt354PHjy7gxPDo4BRXa6` |
| Ethereum (chain 1) | ETH, USDC (ERC20), USDT (ERC20) | `0xFCFA9Fa671724B10aB958424B4fF3aBbCbDbb19B` |
| BNB Smart Chain (56) | USDT (BEP20) | `0xFCFA9Fa671724B10aB958424B4fF3aBbCbDbb19B` |
| Tron | USDT (TRC20) | `TKGq4daeEBQTzcYzUdJjfn9UUVreN1EMzE` |
| Bitcoin | BTC (native SegWit) | `bc1qe32advjetsy6700qc89tr3e5xezjasmceqjn3w` |

The same EVM address serves Ethereum and BNB Chain because both chains use the
same key. Each network keeps its own tab and its own warning, so nobody sends
BEP20 USDT to the Ethereum tab by mistake.

Changing an address means editing it in three places: the `href`/`code` in both
HTML files, the `CODES` dict in `build.py`, and the constants in `api/total.py`.
Then rerun `build.py` and `verify_qr.py`.

## The counter

`GET /api/total` returns `{"usd": <int>, "wallets": <int>}`.

- Balances: Solana JSON-RPC, Etherscan v2, BSC public JSON-RPC, TronGrid,
  mempool.space.
- Prices: CoinGecko, cached per warm instance for five minutes.
- Every chain reader runs on its own thread, so one slow endpoint costs one
  timeout instead of five in a row.
- If the total is zero, the page removes the counter entirely rather than
  printing `$0`. A wallet with nothing in it leaves no dead space.

`ETHERSCAN_API_KEY` is read from the environment. Without it the Ethereum leg
returns nothing and the remaining four chains still report. BscScan's v2 API
needs a paid plan, which is why BNB Chain is read from the public RPC instead.

## Deploy

Already deployed. The Vercel project `krov-baric` is linked to the GitHub repo,
so every push to `main` redeploys production.

To rebuild from scratch:

```powershell
$env:ETHERSCAN_API_KEY = "..."
$env:VERCEL_TOKEN = "..."
python tidy.py $env:VERCEL_TOKEN <team-id> <project-id>
```

`vercel.json` sets `cleanUrls`, security headers, and long cache lifetimes for
fonts and the OG image. `ETHERSCAN_API_KEY` lives in the project's environment
variables (production, preview, development).

`tidy.py` is the housekeeping step: it points `krov-baric.vercel.app` at the
newest ready deployment, deletes the auto-generated aliases, and removes every
older deployment so its hash URL stops resolving. Run it after any push that
you want to leave only one address behind.

If you move to a real domain, update the three places that carry the hostname:
the `hreflang` trio, `og:url`/`canonical` in both pages, and `sitemap.xml`.

## Files

```
index.html      Serbian edition, the primary one (x-default)
en/index.html   English edition
style.css       everything, no framework
copy.js         copy-to-clipboard with a fallback for file://
total.js        fills the counter from /api/total, hides it on zero
logo.svg        roof monogram, currentColor, works at 20px
og.png          social card, generated by build.py
fonts/          Instrument Serif, Instrument Sans, IBM Plex Mono (OFL)
api/total.py    the only server code
build.py        QR sprite + OG card
verify_qr.py    decodes the QR codes and checks them
dev.py          local server
```
