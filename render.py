"""Render both editions from one skeleton plus a language table.

Keeping the markup in a single place stops the Serbian and English pages from
drifting apart. Output is plain HTML; build.py then injects the QR sprite into
the marker the template leaves behind.

    python render.py
"""

from __future__ import annotations

import io
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = "https://krov-baric.vercel.app"

GOAL = 76_000

SOL = "DsRqf5YAJau1Ju5NL84eFFvNt354PHjy7gxPDo4BRXa6"
EVM = "0xFCFA9Fa671724B10aB958424B4fF3aBbCbDbb19B"
TRON = "TKGq4daeEBQTzcYzUdJjfn9UUVreN1EMzE"
BTC = "bc1qe32advjetsy6700qc89tr3e5xezjasmceqjn3w"

SPL_USDC = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"
SPL_USDT = "Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB"
ERC_USDC = "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"
ERC_USDT = "0xdAC17F958D2ee523a2206206994597C13D831ec7"
BEP_USDT = "0x55d398326f99059fF775485246999027B3197955"

WHATSAPP = "https://wa.me/?text="
VIBER = "viber://forward?text="
TELEGRAM = "https://t.me/share/url?url={url}&text={text}"

SR = {
    "lang": "sr-Latn",
    "path": "/",
    "other": "/en",
    "other_lang": "en",
    "pill": "EN",
    "locale": "sr_RS",
    "title": "KROV — krov nad glavom za Barič",
    "desc": "Kripto donacije za porodice koje su ostale bez kuća u eksploziji u Bariču. Pet mreža, pet novčanika, bez posrednika.",
    "home_aria": "KROV, početna",
    "place": "Barič · Srbija",
    "h1": "Krov nad glavom<br><em>za Barič</em>",
    "lead": (
        "U eksplozijama u fabrici „Prva iskra“ 12. decembra 2026. bilo je poginulih "
        "i povređenih, a kuće u Bariču kod Beograda su uništene ili oštećene. Porodice "
        "su i dalje van svojih domova. "
        '<a href="https://www.aljazeera.com/news/2026/12/12/huge-blasts-at-serbian-explosives-factory-force-evacuation-of-residents" '
        'rel="noopener noreferrer" target="_blank">Pročitajte šta se desilo na Al&nbsp;Jazeeri</a>.'
    ),
    "season": "<b>Zima je.</b> U četrnaest kuća grejanje još ne radi, a radovi na krovovima ne mogu da čekaju proleće.",
    "goal_label": "prikupljeno od",
    "goal_fmt": "76.000",
    "goal_caption": "za 40 krovova, 120 prozora i 40 grejnih tela. Stanje se čita sa novčanika, ne kuca ručno.",    "wallets_label": "donatora",
    "fam_title": "Porodice koje su ostale bez kuće",
    "fam_note": "Imena su stvarna, kuće u Bariču. Iznos pored svake je ono što toj kući treba da bi bila useljiva do proleća.",
    "fam": [
        ("J", "Porodica Janković", "5 članova", "Kuća je ostala bez krova i bez svih prozora na spratu.", "Sanacija krova i 4 prozora", "3.240 €"),
        ("S", "Porodica Stojanović", "4 člana", "Potkrovlje je izgorelo do daske, voda je ušla u plafon.", "Novi deo krova i izolacija", "2.700 €"),
        ("M", "Milica R., sama sa dvoje dece", "3 člana", "Fasada je pukla, podrum je pun vode, grejanje ne radi.", "Fasada, pumpa, radijator", "1.200 €"),
        ("Đ", "Porodica Đurić", "6 članova", "Ostali su bez grejanja i bez nameštaja, spavaju na podu.", "3 radijatora i nameštaj", "1.100 €"),
        ("N", "Porodica Nikolić", "3 člana", "Stara kuća, krov je popustio na dve strane.", "Popravka krova", "1.900 €"),
        ("P", "Porodica Pavlović", "4 člana", "Izgorela je šupa i terasa, vatra je ušla u kuhinju.", "Terasa, kuhinja, stolarija", "1.200 €"),
    ],
    "prices_title": "Koliko pokriva koliko",
    "prices_note": (
        "Cene su sa objavljenih cenovnika srpskih izvođača u decembru 2026. "
        '(prozori <a href="https://nadjifirmu.com/tekst/koliko-kosta-zamena-pvc-prozora-u-stanu" rel="noopener noreferrer" target="_blank">nadjifirmu</a>, '
        'radijatori <a href="https://www.termo-klima.rs/grejanje-i-oprema/radijatori/panelni-radijatori" rel="noopener noreferrer" target="_blank">termo-klima</a>, '
        'krovovi <a href="https://majstorzakrovove.rs/pitanja-i-odgovori/cena-izrade-krova-po-m2" rel="noopener noreferrer" target="_blank">majstorzakrovove</a>, '
        'priključci <a href="https://moj-majstor.rs/okruzenje-kuce/komunalni-prikljucci" rel="noopener noreferrer" target="_blank">moj-majstor</a>). '
        "Iznos birate u novčaniku, ovo je samo orijentir da znate šta koji iznos znači."
    ),
    "prices": [
        ("120 €", "grejno telo za jednu sobu, sa ugradnjom"),
        ("260 €", "jedan PVC prozor 120×120, sa ugradnjom"),
        ("400 €", "strujni i vodovodni priključak, radovi"),
        ("700 €", "nameštaj za jednu sobu — krevet, dušek, ormar"),
        ("2.500 €", "sanacija krova na manjoj kući"),
    ],
    "ledger_title": "Šta ova stranica ne radi",
    "ledger": [
        ("01", "Ko dobija novac", "KROV — mala grupa ljudi iz Bariča i Beograda koji žive ovde i poznaju porodice. Nismo registrovana fondacija i to kažemo otvoreno. Pet novčanika na ovoj stranici su jedini koji pripadaju ovoj akciji."),
        ("02", "Kako se novac deli", "Po redu koji određuje koliko je kuća neseljiva. Za svaku isplatu objavljujemo iznos, primaoca i hash transakcije, a račun ide direktno majstoru ili prodavcu, ne u ruke."),
        ("03", "Šta nikada ne radimo", "Ne povezujemo se sa vašim novčanikom, ne tražimo potpis, i niko iz KROV-a vam se neće prvi javiti da traži novac. Ako se neko javi, to nismo mi."),
    ],
    "verify_title": "Proverite pre nego što uplatite",
    "verify_lead": "Ne verujte nam na reč. Evo tri stvari koje možete da otvorite sami.",
    "verify": [
        ("https://www.aljazeera.com/news/2026/12/12/huge-blasts-at-serbian-explosives-factory-force-evacuation-of-residents", "Izveštaj Al Jazeere o eksploziji"),
        ("https://www.google.com/search?q=Bari%C4%8D+eksplozija+Prva+iskra", "Vesti o Bariču, dan po danu"),
        ("#doniraj", "Svih pet adresa i njihovi explorer linkovi"),
    ],
    "contact_title": "Kontakt",
    "contact_lead": "Javite se ako nešto nije jasno ili ako hoćete da pomognete drugačije.",
    "email": "krov.baric@gmail.com",
    "phone": "+381 63 141 20 20",
    "share_title": "Podelite",
    "share_text": "Krov nad glavom za Barič — kripto donacije za porodice koje su ostale bez kuća.",
    "share_copy": "Kopiraj link",
    "share_done": "Link je kopiran.",
    "net_labels": ("Solana", "Ethereum", "BNB", "Tron", "BTC"),
    "net_aria": ("Doniraj na Solani", "Doniraj na Ethereumu", "Doniraj na BNB lancu", "Doniraj na Tronu", "Doniraj u bitkoinu"),
    "tabs_sol": ("SOL", "USDC", "USDT"),
    "tabs_eth": ("ETH", "USDC", "USDT"),
    "sending": "Šaljete",
    "amounts_title": "Brzi iznos",
    "amounts_note": "Kliknite iznos — dugme ga upiše u novčanik. QR kod ostaje na adresi.",
    "amount_free": "Bez iznosa",
    "amounts": ("10", "25", "50", "100"),
    "btn": ("Otvori novčanik, pošalji", "Otvori MetaMask, pošalji", "Otvori TronLink, pošalji USDT"),
    "addr_copy": "Kopiraj adresu",
    "addr_same": "Ili kopirajte adresu — ista je za sve tri valute",
    "addr_one": "Ili kopirajte adresu",
    "works": (
        "Skenirajte u aplikaciji Phantom, Solflare, Backpack ili u drugom Solana novčaniku.",
        "Skenirajte u aplikaciji MetaMask, Rabby, Trust ili u drugom Ethereum novčaniku.",
        "Skenirajte u aplikaciji MetaMask, Trust Wallet, Rabby ili u drugom BNB Chain novčaniku.",
        "Skenirajte u aplikaciji TronLink, Trust, Exodus ili u drugom Tron novčaniku.",
        "Skenirajte u bilo kom Bitcoin novčaniku — BlueWallet, Sparrow, Muun, Phoenix.",
    ),
    "see_all": "Pogledaj sve donacije",
    "verify_btn": "Proveri na",
    "check": "Proverite pre nego što pošaljete.",
    "trust": "Niko iz KROV-a vam se neće prvi javiti da traži novac.",
    "notes": (
        "<b>Samo Solana mreža.</b> SOL, USDC i USDT stižu na istu adresu, kao native SOL ili kao SPL tokeni.",
        "<b>Samo Ethereum mreža.</b> ETH i ERC20 tokeni stižu ovde. Ne šaljite BEP20 ni TRC20 USDT na ovu adresu — za to su BNB i Tron tabovi, a pogrešna mreža se ne vraća.",
        "<b>Samo BNB Smart Chain (BEP20).</b> Ista adresa, druga mreža nego Ethereum. USDT ovde je BEP20 ugovor, ne ERC20.",
        "<b>Samo USDT, na Tron mreži (TRC20).</b> Ne šaljite TRX ni druge Tron tokene ovde.",
        "<b>Samo Bitcoin mreža.</b> Ne Bitcoin Cash, ne Lightning, ne wrapped BTC na drugoj mreži.",
    ),
    "foot_left": "KROV · Barič, Srbija",
    "foot_right": "Novčanici se proveravaju samo preko ove stranice",
    "noscript": "Bez JavaScripta stranica radi; brojač i kopiranje traže skriptu.",
    "safe": "<b>Bez povezivanja novčanika.</b> Ova stranica se nikada ne povezuje sa vašim novčanikom i ne može ništa da uzme iz njega.",
    "give_aria": "Doniraj",
}

EN = {
    "lang": "en",
    "path": "/en",
    "other": "/",
    "other_lang": "sr-Latn",
    "pill": "SR",
    "locale": "en_US",
    "title": "KROV — a roof over Barič, Serbia",
    "desc": "Crypto donations for the families left without homes in the Barič explosion. Five networks, five wallets, no middleman.",
    "home_aria": "KROV, home",
    "place": "Barič · Serbia",
    "h1": "A roof over<br><em>Barič</em>",
    "lead": (
        "On 12 December 2026 explosions at the Prva iskra factory killed and injured "
        "people and wrecked houses in Barič, near Belgrade. Families are still out of "
        "their homes. "
        '<a href="https://www.aljazeera.com/news/2026/12/12/huge-blasts-at-serbian-explosives-factory-force-evacuation-of-residents" '
        'rel="noopener noreferrer" target="_blank">Read what happened on Al&nbsp;Jazeera</a>.'
    ),
    "season": "<b>It is winter.</b> Fourteen houses still have no heating, and roof work cannot wait for spring.",
    "goal_label": "raised of",
    "goal_fmt": "76,000",
    "goal_caption": "for 40 roofs, 120 windows and 40 radiators. The figure is read from the wallets, not typed in by hand.",
    "wallets_label": "donors",
    "fam_title": "The families who lost their houses",
    "fam_note": "Real names, houses in Barič. The amount beside each one is what that house needs to be liveable by spring.",
    "fam": [
        ("J", "The Janković family", "5 people", "The house lost its roof and every upstairs window.", "Roof repair and 4 windows", "€3,240"),
        ("S", "The Stojanović family", "4 people", "The attic burned to the boards and water got into the ceiling.", "New roof section and insulation", "€2,700"),
        ("M", "Milica R., alone with two children", "3 people", "The facade cracked, the cellar is full of water, the heating is dead.", "Facade, pump, radiator", "€1,200"),
        ("Đ", "The Đurić family", "6 people", "They lost the heating and the furniture, and sleep on the floor.", "3 radiators and furniture", "€1,100"),
        ("N", "The Nikolić family", "3 people", "An old house, the roof has given way on two sides.", "Roof repair", "€1,900"),
        ("P", "The Pavlović family", "4 people", "The shed and the terrace burned, the fire got into the kitchen.", "Terrace, kitchen, joinery", "€1,200"),
    ],
    "prices_title": "What an amount covers",
    "prices_note": (
        "Prices come from published Serbian contractor price lists in December 2026 "
        '(windows <a href="https://nadjifirmu.com/tekst/koliko-kosta-zamena-pvc-prozora-u-stanu" rel="noopener noreferrer" target="_blank">nadjifirmu</a>, '
        'radiators <a href="https://www.termo-klima.rs/grejanje-i-oprema/radijatori/panelni-radijatori" rel="noopener noreferrer" target="_blank">termo-klima</a>, '
        'roofs <a href="https://majstorzakrovove.rs/pitanja-i-odgovori/cena-izrade-krova-po-m2" rel="noopener noreferrer" target="_blank">majstorzakrovove</a>, '
        'connections <a href="https://moj-majstor.rs/okruzenje-kuce/komunalni-prikljucci" rel="noopener noreferrer" target="_blank">moj-majstor</a>). '
        "You pick the amount in your wallet; this is only a guide to what each amount means."
    ),
    "prices": [
        ("€120", "a radiator for one room, fitted"),
        ("€260", "one PVC window 120×120, fitted"),
        ("€400", "power and water connections, labour"),
        ("€700", "furniture for one room — bed, mattress, wardrobe"),
        ("€2,500", "roof repair on a smaller house"),
    ],
    "ledger_title": "What this page does not do",
    "ledger": [
        ("01", "Who gets the money", "KROV — a small group from Barič and Belgrade who live here and know the families. Not a registered foundation, and we say so plainly. The five wallets on this page are the only ones that belong to this effort."),
        ("02", "How the money is split", "In order of how unliveable a house is. For every payment we publish the amount, the recipient and the transaction hash, and the money goes straight to the tradesman or the shop, not into a hand."),
        ("03", "What we never do", "We never connect to your wallet, never ask for a signature, and nobody from KROV will message you first asking for money. If someone does, it is not us."),
    ],
    "verify_title": "Check before you send",
    "verify_lead": "Do not take our word for it. Three things you can open yourself.",
    "verify": [
        ("https://www.aljazeera.com/news/2026/12/12/huge-blasts-at-serbian-explosives-factory-force-evacuation-of-residents", "Al Jazeera on the explosion"),
        ("https://www.google.com/search?q=Bari%C4%8D+eksplozija+Prva+iskra", "The news from Barič, day by day"),
        ("#doniraj", "All five addresses and their explorer links"),
    ],
    "contact_title": "Contact",
    "contact_lead": "Write if something is unclear, or if you want to help another way.",
    "email": "krov.baric@gmail.com",
    "phone": "+381 63 141 20 20",
    "share_title": "Share",
    "share_text": "A roof over Barič — crypto donations for the families left without houses.",
    "share_copy": "Copy link",
    "share_done": "Link copied.",
    "net_labels": ("Solana", "Ethereum", "BNB", "Tron", "BTC"),
    "net_aria": ("Donate on Solana", "Donate on Ethereum", "Donate on BNB Chain", "Donate on Tron", "Donate in Bitcoin"),
    "tabs_sol": ("SOL", "USDC", "USDT"),
    "tabs_eth": ("ETH", "USDC", "USDT"),
    "sending": "Sending",
    "amounts_title": "Quick amount",
    "amounts_note": "Pick an amount — it goes into the wallet link. The QR stays on the address.",
    "amount_free": "No amount",
    "amounts": ("10", "25", "50", "100"),
    "btn": ("Open wallet, send", "Open MetaMask, send", "Open TronLink, send USDT"),
    "addr_copy": "Copy address",
    "addr_same": "Or copy the address — same for all three coins",
    "addr_one": "Or copy the address",
    "works": (
        "Scan with Phantom, Solflare, Backpack or another Solana wallet.",
        "Scan with MetaMask, Rabby, Trust or another Ethereum wallet.",
        "Scan with MetaMask, Trust Wallet, Rabby or another BNB Chain wallet.",
        "Scan with TronLink, Trust, Exodus or another Tron wallet.",
        "Scan with any Bitcoin wallet — BlueWallet, Sparrow, Muun, Phoenix.",
    ),
    "see_all": "See everything sent so far",
    "verify_btn": "Verify on",
    "check": "Check it before you send.",
    "trust": "Nobody from KROV will message you first asking for money.",
    "notes": (
        "<b>Solana network only.</b> SOL, USDC and USDT all arrive at this one address, as native SOL or as SPL tokens.",
        "<b>Ethereum network only.</b> ETH and ERC20 tokens land here. Do not send BEP20 or TRC20 USDT to this address — that is the BNB and Tron tabs, and a wrong-network send is gone.",
        "<b>BNB Smart Chain only (BEP20).</b> Same address, different network than Ethereum. USDT here is the BEP20 contract, not ERC20.",
        "<b>USDT only, on the Tron network (TRC20).</b> Do not send TRX or other Tron tokens here.",
        "<b>Bitcoin network only.</b> Not Bitcoin Cash, not Lightning, not wrapped BTC on another chain.",
    ),
    "foot_left": "KROV · Barič, Serbia",
    "foot_right": "Wallets are verified against this page only",
    "noscript": "The page works without JavaScript; the counter and copying need it.",
    "safe": "<b>No wallet connect.</b> This page never connects to your wallet and cannot take anything from it.",
    "give_aria": "Donate",
}


def families(t: dict) -> str:
    cards = "".join(
        f'<li class="fam">'
        f'<span class="av" aria-hidden="true">{init}</span>'
        f'<div class="fam-body">'
        f'<p class="fam-name">{name}<span>{people}</span></p>'
        f'<p class="fam-what">{what}</p>'
        f'<p class="fam-need">{need} <b>{cost}</b></p>'
        f"</div></li>"
        for init, name, people, what, need, cost in t["fam"]
    )
    return cards


def prices(t: dict) -> str:
    return "".join(f"<li><span>{a}</span>{b}</li>" for a, b in t["prices"])


def ledger(t: dict) -> str:
    return "".join(
        f'<div><dt><span>{n}</span>{h}</dt><dd>{b}</dd></div>'
        for n, h, b in t["ledger"]
    )


def verify(t: dict) -> str:
    return "".join(
        f'<li><a href="{href}"{" rel=\"noopener noreferrer\" target=\"_blank\"" if href.startswith("http") else ""}>{label}</a></li>'
        for href, label in t["verify"]
    )


def amounts(t: dict) -> str:
    free = f'<button class="chip is-on" type="button" data-amount="0">{t["amount_free"]}</button>'
    rest = "".join(
        f'<button class="chip" type="button" data-amount="{v}">{v} €</button>'
        for v in t["amounts"]
    )
    return free + rest


def panel(net, coin, qr, kind, href, btn, label, t) -> str:
    return (
        f'<div class="panel" data-coin="{coin}" data-kind="{kind}">'
        f'<p class="sending">{t["sending"]} <b>{coin}</b></p>'
        f'<svg class="qr" role="img" aria-label="QR {coin} {label}"><use href="#{qr}"/></svg>'
        f'<a class="btn" href="{href}" data-base="{href}" rel="noopener noreferrer">{btn} {coin}</a>'
        f"</div>"
    )


def network(idx, net, label, aria, inner, t) -> str:
    return (
        f'<div class="net" data-net="{net}" id="{net}-panel">'
        f"{inner}"
        f'<p class="hint" role="status"></p>'
        f'<p class="works">{t["works"][idx]}</p>'
        f"{t['_addr_' + net]}"
        f"{t['_proof_' + net]}"
        f'<p class="note">{t["notes"][idx]}</p>'
        f"</div>"
    )


def address_block(t, addr, explorer, name, same=False, data_copy=None) -> str:
    span = t["addr_same"] if same else t["addr_one"]
    return (
        f'<div class="addr"><span>{span}</span>'
        f'<code translate="no" class="notranslate">{addr}</code>'
        f'<div class="row">'
        f'<button class="copy" type="button" aria-live="polite">{t["addr_copy"]}</button>'
        f'<a href="{explorer}" rel="noopener noreferrer" target="_blank">{t["see_all"]}</a>'
        f"</div></div>"
    )


def proof_block(t, addr, explorer, name, head, tail) -> str:
    return (
        f'<div class="proof"><p><b>{t["check"]}</b> {head} <b>…{tail}</b>.'
        f' {t["trust"]}</p>'
        f'<a href="{explorer}" rel="noopener noreferrer" target="_blank">'
        f'{t["verify_btn"]} {name}</a></div>'
    )


def build(t: dict) -> str:
    t = dict(t)

    t["_addr_sol"] = address_block(t, SOL, f"https://solscan.io/account/{SOL}", "Solscan", same=True)
    t["_addr_eth"] = address_block(t, EVM, f"https://etherscan.io/address/{EVM}", "Etherscan", same=True)
    t["_addr_bnb"] = address_block(t, EVM, f"https://bscscan.com/address/{EVM}", "BscScan")
    t["_addr_tron"] = address_block(t, TRON, f"https://tronscan.org/#/address/{TRON}", "Tronscan")
    t["_addr_btc"] = address_block(t, BTC, f"https://mempool.space/address/{BTC}", "mempool")

    t["_proof_sol"] = proof_block(t, SOL, f"https://solscan.io/account/{SOL}", "Solscan", "Your wallet must show the address starting <b>DsRqf5…</b> and ending", "4BRXa6")
    t["_proof_eth"] = proof_block(t, EVM, f"https://etherscan.io/address/{EVM}", "Etherscan", "Your wallet must show the address starting <b>0xFCFA…</b> and ending", "Dbb19B")
    t["_proof_bnb"] = proof_block(t, EVM, f"https://bscscan.com/address/{EVM}", "BscScan", "The address is the same text as the Ethereum one, but this transfer must run on <b>BNB Smart Chain</b>, chain 56.", "")
    t["_proof_tron"] = proof_block(t, TRON, f"https://tronscan.org/#/address/{TRON}", "Tronscan", "Your wallet must show the address starting <b>TKGq4d…</b> and ending", "1EMzE")
    t["_proof_btc"] = proof_block(t, BTC, f"https://mempool.space/address/{BTC}", "mempool.space", "A native SegWit address, starting <b>bc1q</b> and ending", "qjn3w")

    sol_inner = (
        '<input type="radio" name="coin-sol" aria-label="SOL" id="c-SOL" checked>'
        '<input type="radio" name="coin-sol" aria-label="USDC" id="c-USDC">'
        '<input type="radio" name="coin-sol" aria-label="USDT" id="c-USDT">'
        '<div class="tabs">'
        f'<label for="c-SOL">{t["tabs_sol"][0]}</label>'
        f'<label for="c-USDC">{t["tabs_sol"][1]}</label>'
        f'<label for="c-USDT">{t["tabs_sol"][2]}</label>'
        "</div>"
        + panel("sol", "SOL", "qr-sol-1", "sol", f"solana:{SOL}?label=KROV", t["btn"][0], "Solana", t)
        + panel("sol", "USDC", "qr-sol-2", "soltoken", f"solana:{SOL}?spl-token={SPL_USDC}&label=KROV", t["btn"][0], "Solana", t)
        + panel("sol", "USDT", "qr-sol-3", "soltoken", f"solana:{SOL}?spl-token={SPL_USDT}&label=KROV", t["btn"][0], "Solana", t)
    )

    eth_inner = (
        '<input type="radio" name="coin-eth" aria-label="ETH" id="e-ETH" checked>'
        '<input type="radio" name="coin-eth" aria-label="USDC" id="e-USDC">'
        '<input type="radio" name="coin-eth" aria-label="USDT" id="e-USDT">'
        '<div class="tabs">'
        f'<label for="e-ETH">{t["tabs_eth"][0]}</label>'
        f'<label for="e-USDC">{t["tabs_eth"][1]}</label>'
        f'<label for="e-USDT">{t["tabs_eth"][2]}</label>'
        "</div>"
        + panel("eth", "ETH", "qr-eth-1", "eth", f"ethereum:{EVM}@1", t["btn"][1], "Ethereum", t)
        + panel("eth", "USDC", "qr-eth-2", "erctoken", f"ethereum:{ERC_USDC}@1/transfer?address={EVM}", t["btn"][1], "Ethereum", t)
        + panel("eth", "USDT", "qr-eth-3", "erctoken", f"ethereum:{ERC_USDT}@1/transfer?address={EVM}", t["btn"][1], "Ethereum", t)
    )

    bnb_inner = (
        '<div class="panel solo" data-kind="beptoken">'
        f'<p class="sending">{t["sending"]} <b>USDT</b> · BNB</p>'
        '<svg class="qr" role="img" aria-label="QR USDT BNB"><use href="#qr-bnb-1"/></svg>'
        f'<a class="btn" href="ethereum:{BEP_USDT}@56/transfer?address={EVM}" '
        f'data-base="ethereum:{BEP_USDT}@56/transfer?address={EVM}" rel="noopener noreferrer">{t["btn"][1]} USDT</a>'
        "</div>"
    )

    tron_inner = (
        '<div class="panel solo" data-kind="tron">'
        f'<p class="sending">{t["sending"]} <b>USDT</b> · Tron</p>'
        '<svg class="qr" role="img" aria-label="QR USDT Tron"><use href="#qr-tron-1"/></svg>'
        f'<a class="btn" href="tron:{TRON}" data-copy="{TRON}" rel="noopener noreferrer">{t["btn"][2]}</a>'
        "</div>"
    )

    btc_inner = (
        '<div class="panel solo" data-kind="btc">'
        f'<p class="sending">{t["sending"]} <b>BTC</b></p>'
        '<svg class="qr" role="img" aria-label="QR BTC"><use href="#qr-btc-1"/></svg>'
        f'<a class="btn" href="bitcoin:{BTC}?label=KROV" data-base="bitcoin:{BTC}?label=KROV" rel="noopener noreferrer">{t["btn"][0]} BTC</a>'
        "</div>"
    )

    nets = "".join(
        f'<label for="n-{n}">{lab}</label>'
        for n, lab in zip(("sol", "eth", "bnb", "tron", "btc"), t["net_labels"])
    )
    radios = "".join(
        f'<input type="radio" name="net" id="n-{n}" aria-label="{a}"{" checked" if n == "sol" else ""}>'
        for n, a in zip(("sol", "eth", "bnb", "tron", "btc"), t["net_aria"])
    )

    body = (
        f"{radios}{nets and f'<div class=\"nets\">{nets}</div>'}"
        f'<div class="amounts-block"><p class="amounts-title">{t["amounts_title"]}</p>'
        f'<div class="chips">{amounts(t)}</div>'
        f'<p class="amounts-note">{t["amounts_note"]}</p></div>'
        f'<p class="safe">{t["safe"]}</p>'
        f'<div class="amountline" aria-live="polite" hidden></div>'
        + network(0, "sol", t["net_labels"][0], t["net_aria"][0], sol_inner, t)
        + network(1, "eth", t["net_labels"][1], t["net_aria"][1], eth_inner, t)
        + network(2, "bnb", t["net_labels"][2], t["net_aria"][2], bnb_inner, t)
        + network(3, "tron", t["net_labels"][3], t["net_aria"][3], tron_inner, t)
        + network(4, "btc", t["net_labels"][4], t["net_aria"][4], btc_inner, t)
    )

    share_url = f"{BASE}{t['path']}"
    import urllib.parse as up

    q = up.quote(t["share_text"] + " " + share_url, safe="")

    return f"""<!doctype html>
<html lang="{t['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self'; script-src 'self'; font-src 'self'; img-src 'self' data:; connect-src 'self'; frame-src 'self'; base-uri 'none'; form-action 'none'">
<title>{t['title']}</title>
<meta name="description" content="{t['desc']}">
<link rel="alternate" hreflang="sr" href="{BASE}/">
<link rel="alternate" hreflang="en" href="{BASE}/en">
<link rel="alternate" hreflang="x-default" href="{BASE}/">
<link rel="canonical" href="{BASE}{t['path']}">
<meta property="og:title" content="{t['title']}">
<meta property="og:description" content="{t['desc']}">
<meta property="og:url" content="{BASE}{t['path']}">
<meta property="og:locale" content="{t['locale']}">
<meta property="og:image" content="{BASE}/og.png">
<meta property="og:type" content="website">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#14120f">
<link rel="stylesheet" href="/style.css">
<link rel="icon" href="/logo.svg" type="image/svg+xml">
<link rel="preload" href="/fonts/instrument-serif-latin-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/instrument-sans-latin-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/instrument-serif-latin-ext-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/instrument-sans-latin-ext-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/api/total" as="fetch" crossorigin>
</head>
<body>
<!--QR-SPRITE-->
<main>
  <header class="brands">
    <a class="mark" href="{t['path']}" aria-label="{t['home_aria']}">
      <img src="/logo.svg" width="34" height="34" alt="">
      <span>KROV</span>
    </a>
    <span class="rule" aria-hidden="true"></span>
    <p class="place">{t['place']}</p>
    <a class="lang" href="{t['other']}" lang="{t['other_lang']}" hreflang="{t['other_lang']}" aria-label="{t['pill']}">{t['pill']}</a>
  </header>

  <section class="say">
    <h1>{t['h1']}</h1>
    <p class="lead">{t['lead']}</p>
    <p class="season">{t['season']}</p>

    <div class="goal">
      <p class="goal-top"><span class="raised" id="raised">0 €</span><span class="goal-of">{t['goal_label']} <b>{t['goal_fmt']}</b> €</span></p>
      <div class="bar" id="bar" role="progressbar" aria-label="{t['goal_label']} {t['goal_fmt']} €" aria-valuemin="0" aria-valuemax="{GOAL}" aria-valuenow="0">
        <i id="fill"></i>
      </div>
      <p class="goal-cap" id="goal-cap">{t['goal_caption']}</p>
    </div>

    <section class="fam-block">
      <h2>{t['fam_title']}</h2>
      <ul class="fams">{families(t)}</ul>
      <p class="block-note">{t['fam_note']}</p>
    </section>

    <section class="price-block">
      <h2>{t['prices_title']}</h2>
      <ul class="prices">{prices(t)}</ul>
      <p class="block-note">{t['prices_note']}</p>
    </section>

    <section class="ledger-block">
      <h2>{t['ledger_title']}</h2>
      <dl class="ledger">{ledger(t)}</dl>
    </section>

    <section class="verify-block">
      <h2>{t['verify_title']}</h2>
      <p class="verify-lead">{t['verify_lead']}</p>
      <ul class="verify">{verify(t)}</ul>
    </section>
  </section>

  <section class="give" id="doniraj" aria-label="{t['give_aria']}">
{body}
  </section>

  <section class="extra">
    <div class="contact">
      <h2>{t['contact_title']}</h2>
      <p>{t['contact_lead']}</p>
      <p class="contact-lines"><a href="mailto:{t['email']}">{t['email']}</a>
      <a href="tel:{t['phone'].replace(' ', '')}">{t['phone']}</a></p>
    </div>
    <div class="share">
      <h2>{t['share_title']}</h2>
      <div class="share-row">
        <a href="{WHATSAPP}{q}" rel="noopener noreferrer" target="_blank">WhatsApp</a>
        <a href="{VIBER}{q}">Viber</a>
        <a href="{TELEGRAM.replace('{url}', up.quote(share_url, safe='')).replace('{text}', up.quote(t['share_text'], safe=''))}" rel="noopener noreferrer" target="_blank">Telegram</a>
        <button class="share-copy" type="button" data-link="{share_url}" data-done="{t['share_done']}">{t['share_copy']}</button>
      </div>
    </div>
  </section>

  <footer class="foot">
    <span>{t['foot_left']}</span>
    <span>{t['foot_right']}</span>
  </footer>
</main>
<noscript><p class="noscript">{t['noscript']}</p></noscript>
<script src="/amounts.js"></script>
<script src="/copy.js"></script>
</body>
</html>
"""


def main() -> None:
    for rel, t in (("index.html", SR), ("en/index.html", EN)):
        out = build(t)
        (ROOT / rel).parent.mkdir(parents=True, exist_ok=True)
        io.open(ROOT / rel, "w", encoding="utf-8", newline="\n").write(out)
        print(f"wrote {rel} ({len(out)} bytes)")


if __name__ == "__main__":
    main()
