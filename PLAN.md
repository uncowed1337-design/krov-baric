# KROV — plan

Clone target: `za-baric.vercel.app`. Sitе se pravi 1:1 funkcionalno, drugi identitet.

## 1. Inventar funkcija koje se kloniraju (sve)

| # | Funkcija na originalu | Kako se prenosi |
|---|---|---|
| 1 | Mrežni tabovi (Solana/Ethereum/Tron) | CSS-only radio grupa, `:checked ~` selektori, bez JS-a |
| 2 | Valutni pod-tabovi po mreži (SOL/USDC/USDT) | isto, radio grupa po mreži |
| 3 | QR kod po valuti, inline SVG, `crispEdges` | generisan build-time, SVG, bez rasterskih slika |
| 4 | Deep link u novčanik (solana:, metamask, tronlink) | isti mehanizam, njegove adrese |
| 5 | `copy` dugme + `hint` status linija (samo mobilni) | `copy.js`, Clipboard API + fallback |
| 6 | Adresa u `<code translate="no">` + link na explorer | solscan / etherscan / bscscan / tronscan / mempool.space |
| 7 | „Ovo je zvanični novčanik" proof blok | linkovi na objavu organizacije + X |
| 8 | `.note` upozorenje na mrežu (pogrešna mreža = izgubljen novac) | po mreži, tačan chain |
| 9 | Živi brojač donacija iz `/api/total`, bez layout skoka | serverless funkcija + rezervisana visina, `visibility:hidden` dok ne stigne |
| 10 | EN/SR prekidač, `hreflang` par | `/` i `/sr`, oba puna prevoda |
| 11 | Kartica tab | uklonjen na zahtev; sajt je isključivo kripto |
| 12 | `dl` blok: ko prima, za šta, ko je napravio | sadržaj prepisan na novu organizaciju |
| 13 | A11y: `aria-live`, focus-visible, min 44px hit area, `role=img` na QR | prepisano 1:1 |
| 14 | CSP meta, OG/Twitter meta, `theme-color`, `hreflang` | pooštreno, bez inline skripte |

## 2. Adrese → mreže

| Mreža | Valuta | Adresa | Explorer | Deep link |
|---|---|---|---|---|
| Solana | SOL | `DsRqf5YAJau1Ju5NL84eFFvNt354PHjy7gxPDo4BRXa6` | solscan.io | `solana:` |
| Ethereum | ETH | `0xFCFA9Fa671724B10aB958424B4fF3aBbCbDbb19B` | etherscan.io | `link.metamask.io/send/<a>@1` |
| BNB Chain | USDT (BEP20) | `0xFCFA9Fa671724B10aB958424B4fF3aBbCbDbb19B` | bscscan.com | `link.metamask.io/send/<a>@56` |
| Tron | USDT (TRC20) | `TKGq4daeEBQTzcYzUdJjfn9UUVreN1EMzE` | tronscan.org | tronlink scheme |
| Bitcoin | BTC | `bc1qe32advjetsy6700qc89tr3e5xezjasmceqjn3w` | mempool.space | `bitcoin:<addr>?label=` |

Sve adrese su format-validirane (base58 dužina za SOL/Tron, 0x+40 za EVM, bech32 za BTC).

Dve promene u odnosu na original, jer ih adrese diktiraju:
- **BNB Chain postaje svoj tab.** Original ima „Ethereum" i tu trpa USDC/USDT na ERC20. On daje USDT na BEP20, a BEP20 na Ethereum mreži ne postoji — pa ETH tab nosi samo ETH, a BEP20 dobija svoj tab sa svojim `.note` („BNB Chain only, not Ethereum").
- **Bitcoin dobija tab.** Bech32 adresa, BIP21 QR.
- Nema USDC jer ga nije dao. Pod-tabovi: Solana→SOL, Ethereum→ETH, BNB→USDT, Tron→USDT, BTC→BTC.

## 3. Identitet

**Ime: KROV.** Srpski za krov nad glavom. Eksplozija je rušila kuće — ime je konkretno, ne apstraktno. Tagline: „krov nad glavom za Barič".

**Logo:** monogram-sleme. Dva poteza pod uglom, negativan prostor kao vrata. `currentColor`, radi na 20px, čist geometrijski, bez maskote i bez gradijenta. SVG, jedno u `logo.svg`.

**Domen:** `krov-baric.vercel.app` dok ne uzmeš pravi (`krov.rs`, `krovzabaric.rs`).

## 4. Dizajn — istraživanje i odluka

Šta je AI slop signal i leti: ljubičasto-plavi gradijent, glassmorphism, tri centrirane feature kartice, Inter, `rounded-2xl` svuda, emoji ikone, „trusted by" traka.

Šta original već radi dobro i ostaje: hairline linije, gust sadržaj, nula dekoracije, radio-tab interakcija bez JS-a, monospace adrese.

Šta menjam da bude svoje, a ne kopija i ne slop:
- **Tipografija nosi identitet.** Display: Instrument Serif (OFL) — editorial serif, instant razlika od Inter-a. UI: Instrument Sans. Adrese i brojevi: IBM Plex Mono sa tabularnim ciframa. Sve self-hostovano, woff2, bez Google CDN-a.
- **Paleta:** topli grafit `#14120f`, kost `#f2ece1`, jedna akcentna — signal amber `#f0a34a`, samo na hairline-u i aktivnom stanju. Nema gradijenta, nema sjene, nema glass-a.
- **Struktura:** `dl` blokovi postaju numerisana ledger lista (01/02/03) sa hairline pravilima i tabularnim brojevima — kao štampana objava, ne kao SaaS kartice.
- **Zadržano:** 1080px grid, 380px desna kolona, mobilni redosled gde dugme ide pre koda.

**Repoi koje koristim kao referencu (provereni, stvarni):**

| Repo | ★ | Za šta |
|---|---|---|
| `dbohdan/classless-css` | 2395 | katalog classless tema, dokaz da se radi bez frameworka; craft referenca |
| `oxalorg/sakura` | 4392 | minimalan CSS, kako se drži disciplina bez utility klasa |
| `fontsource/fontsource` | 6329 | izvor OFL fontova, self-host woff2 |
| `mrmrs/type.css` | 107 | skala tipografije, mobilni-first |
| `lincolnloop/python-qrcode` | 4967 | build-time QR generisanje u SVG |

Nijedan se ne „instalira" u produkcioni bundle — sajt ostaje 1 HTML + 1 CSS + 1 mali JS + SVG/woff2, bez frameworka i bez build koraka na runtime-u.

## 5. Fajl struktura

```
krov/
  index.html            # EN
  sr/index.html         # SR
  style.css
  copy.js
  api/total.py          # serverless: Solana RPC, Etherscan/BscScan, TronGrid, mempool.space → CoinGecko
  logo.svg
  og.png
  fonts/*.woff2
  robots.txt
  sitemap.xml
  vercel.json
```

`/api/total` vraća `{"usd":N,"wallets":M}` kao original. Bez API ključa funkcija vraća prazno i brojač ostaje skriven — nikad ne laže broj.

## 6. Deploy

1. Build lokalno, pregledaš na `file://` i na lokalnom serveru.
2. **Onda mi daš token** — `repo` scope. Napravim repo, pushujem, ti importuješ na Vercel (ili mi daš Vercel token i uradim i to).
3. Domen i OG slika posle prvog deploya.

Token ne treba pre builda: build ne zavisi od njega, a token koji visi u sesiji duže ne služi ničemu.

## 7. Otvoreno

- Ime KROV — potvrdi ili reci drugo, menjam u svim fajlovima.
- Kartica tab: uklonjen. Sajt je samo kripto, pet mreža.
- Brojač: hoćeš živ (trebaju besplatni Etherscan/BscScan ključevi) ili statičan tekst bez broja?
