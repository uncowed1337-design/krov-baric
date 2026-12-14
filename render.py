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
        "U seriji eksplozija u fabrici namenske industrije „Prva iskra“ u Bariču, "
        "12. decembra 2026. oko tri sata ujutru, stradalo je 14 ljudi, a lekarsku pomoć "
        "zatražilo je više od 1.700. Skoro svaka kuća u naselju je oštećena; ceo Barič i "
        "deo naselja duž Obrenovačkog puta su evakuisani. "
        '<a href="https://www.aljazeera.com/news/2026/12/12/huge-blasts-at-serbian-explosives-factory-force-evacuation-of-residents" '
        'rel="noopener noreferrer" target="_blank">Izveštaj Al&nbsp;Jazeere</a>.'
    ),
    "season": "<b>Zima je.</b> Stotine kuća su bez krova i bez grejanja, a radovi na krovovima ne mogu da čekaju proleće.",
    "facts": [
        ("14", "mrtvih, među njima vatrogasac i pripadnica Žandarmerije"),
        ("1.772", "osoba zatražilo lekarsku pomoć, 15 na intenzivnoj nezi"),
        ("41", "deteta hospitalizovano u Beogradu"),
        ("6.610", "stanovnika Bariča po popisu 2022; ceo Barič je evakuisan"),
    ],
    "facts_note": (
        "Podaci su iz izveštaja od 12, 13. i 14. decembra. Uzrok još nije utvrđen. "
        'Izvori: <a href="https://www.blic.rs/vesti/hronika/baric-nakon-eksplozija-uzivo-kataklizmicni-prizori-broj-zrtava-porastao-na-14/jw0ebvf" rel="noopener noreferrer" target="_blank">Blic</a>, '
        '<a href="https://www.blic.rs/vesti/hronika/u-ukc-184-povredjenih-iz-barica-15-pacijenata-na-intenzivnoj-nezi/3brmcst" rel="noopener noreferrer" target="_blank">UKCS</a>, '
        '<a href="https://www.aljazeera.com/news/2026/12/12/huge-blasts-at-serbian-explosives-factory-force-evacuation-of-residents" rel="noopener noreferrer" target="_blank">Al Jazeera</a>.'
    ),
    "victims_title": "Stradali",
    "victims": [
        ("Vladimir Garić", "vatrogasac-spasilac iz Obrenovca, rođen 1985. Krenuo na intervenciju među prvima. Iza sebe je ostavio dvoje dece."),
        ("Milica Tešić", "pripadnica Žandarmerije, rođena 1987. Legla je preko svojih sinova i stradala štiteći ih. Muž je teško povređen."),
        ("Snežana Branković", "baka iz Bariča. Unuk Nikola istrčao je bos iz kuće; ona je preminula kad je čula da je spasen."),
        ("Jasna Pavlović", "67 godina. Vatrogasci su je pronašli na spratu porodične kuće."),
        ("Tanja Popović", "supruga i majka. Muž Nenad je bos preko ruševina i stakla pokušao da je spasi."),
        ("Saša Novaković", "instruktor vožnje iz auto-škole „Volan“; tragalo se za njim i prethodnog dana."),
        ("Duško Dragojlović", "muzičar iz Bariča."),
        ("Dražen Trbojević", "Don Draki, reper i fristajler, nastupao na Red Bull betlovima."),
    ],
    "victims_note": "Ukupno 14. Među stradalima je i državljanin Indonezije, čije ime nije objavljeno. Trodnevna žalost u Srbiji traje od 13. do 15. decembra.",
    "goal_label": "prikupljeno od",
    "goal_fmt": "76.000",
    "goal_caption": "za 40 krovova, 120 prozora i 40 grejnih tela. Stanje se čita sa novčanika, ne kuca ručno.",
    "wallets_label": "donatora",
    "fam": [
        ("1", "Porodica Radosavljević", "3 osobe", "Kuća Milančeta Radosavljevića srušena je do golih zidova. Sin Zoran je u šok-sobi sa povredom glave; vrata su pala na njega.", "Krov, statika, prozori", "9.400 €"),
        ("2", "Porodica Tešić", "3 osobe", "Milica je poginula štiteći sinove, muž je teško povređen i dalje je u bolnici. Kuća je posle detonacije neseljiva.", "Krov, prozori, grejanje", "7.200 €"),
        ("3", "Porodica Popović", "2 osobe", "Kuća na 500 metara od fabrike. Tanja je poginula, Nenad i ćerka su preživeli i ostali bez doma.", "Sanacija krova i fasade", "5.800 €"),
        ("4", "Porodica Jovanović", "4 osobe", "Dom glumca Jovice Jovanovića pretrpeo je velika oštećenja; porodica sa decom ostala je bez krova nad glavom.", "Krov i nameštaj", "5.100 €"),
        ("5", "Porodica Pavlović", "2 osobe", "Jasna je stradala na spratu. Kuća je ostala bez krova i bez stolarije na celom spratu.", "Krov i stolarija", "4.300 €"),
        ("6", "Porodica Branković", "3 osobe", "Snežana je poginula, unuk Nikola je istrčao bos. Kuća je sravnjena sa zemljom.", "Krov, prozori, grejanje", "3.900 €"),
    ],
    "fam_title": "Porodice bez krova",
    "fam_note": "Imena i detalji su iz javnih objava porodica i medija (Blic, Telegraf, Kurir) od 12. do 14. decembra. Iznos je procena materijala i radova za tu kuću — nije konačan račun, a svaki dinar ide na račun izvođača.",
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
    "band_alt": "Pet krovova na jednoj liniji. Srednji je ostao bez slemena; nedostajući deo označen je amber linijom.",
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
        "In a series of explosions at the Prva iskra defence factory in Barič, at about "
        "03:00 on 12 December 2026, 14 people were killed and more than 1,700 sought "
        "medical help. Almost no house in the settlement was left undamaged; the whole of "
        "Barič and part of the neighbourhood along Obrenovački put were evacuated. "
        '<a href="https://www.aljazeera.com/news/2026/12/12/huge-blasts-at-serbian-explosives-factory-force-evacuation-of-residents" '
        'rel="noopener noreferrer" target="_blank">Al&nbsp;Jazeera report</a>.'
    ),
    "season": "<b>It is winter.</b> Hundreds of houses have no roof and no heating, and roof work cannot wait for spring.",
    "facts": [
        ("14", "dead, among them a firefighter and a member of the Gendarmerie"),
        ("1,772", "people sought medical help, 15 still in intensive care"),
        ("41", "children hospitalised in Belgrade"),
        ("6,610", "residents of Barič at the 2022 census; the whole town was evacuated"),
    ],
    "facts_note": (
        "Figures are from reports on 12, 13 and 14 December. The cause is not established. "
        'Sources: <a href="https://www.blic.rs/vesti/hronika/baric-nakon-eksplozija-uzivo-kataklizmicni-prizori-broj-zrtava-porastao-na-14/jw0ebvf" rel="noopener noreferrer" target="_blank">Blic</a>, '
        '<a href="https://www.blic.rs/vesti/hronika/u-ukc-184-povredjenih-iz-barica-15-pacijenata-na-intenzivnoj-nezi/3brmcst" rel="noopener noreferrer" target="_blank">UKCS</a>, '
        '<a href="https://www.aljazeera.com/news/2026/12/12/huge-blasts-at-serbian-explosives-factory-force-evacuation-of-residents" rel="noopener noreferrer" target="_blank">Al Jazeera</a>.'
    ),
    "victims_title": "The dead",
    "victims": [
        ("Vladimir Garić", "firefighter-rescuer from Obrenovac, born 1985. Among the first on the call. He leaves two children."),
        ("Milica Tešić", "Gendarmerie officer, born 1987. She lay over her sons and died shielding them. Her husband was gravely injured."),
        ("Snežana Branković", "a grandmother from Barič. Her grandson Nikola ran out barefoot; she died after hearing he was saved."),
        ("Jasna Pavlović", "67. Firefighters found her on the upper floor of the family house."),
        ("Tanja Popović", "a wife and a mother. Her husband Nenad fought barefoot through the rubble and glass to reach her."),
        ("Saša Novaković", "driving instructor at the Volan school; he had been missing since the blast."),
        ("Duško Dragojlović", "musician from Barič."),
        ("Dražen Trbojević", "Don Draki, rapper and freestyler, competed at Red Bull battles."),
    ],
    "victims_note": "Fourteen in total. One of the dead is an Indonesian national whose name has not been released. Three days of mourning run from 13 to 15 December.",
    "goal_label": "raised of",
    "goal_fmt": "76,000",
    "goal_caption": "for 40 roofs, 120 windows and 40 radiators. The figure is read from the wallets, not typed in by hand.",
    "wallets_label": "donors",
    "fam": [
        ("1", "The Radosavljević family", "3 people", "Milanče Radosavljević's house is down to bare walls. His son Zoran is in the shock room with a head injury; the doors fell on him.", "Roof, structure, windows", "€9,400"),
        ("2", "The Tešić family", "3 people", "Milica died shielding her sons; her husband is gravely injured and still in hospital. The house is unliveable.", "Roof, windows, heating", "€7,200"),
        ("3", "The Popović family", "2 people", "A house 500 metres from the plant. Tanja died; Nenad and their daughter survived and lost their home.", "Roof and facade repair", "€5,800"),
        ("4", "The Jovanović family", "4 people", "Actor Jovica Jovanović's home took heavy damage; the family, with children, is left without a roof.", "Roof and furniture", "€5,100"),
        ("5", "The Pavlović family", "2 people", "Jasna died on the upper floor. The house lost its roof and every window on that floor.", "Roof and joinery", "€4,300"),
        ("6", "The Branković family", "3 people", "Snežana died, her grandson Nikola ran out barefoot. The house was levelled.", "Roof, windows, heating", "€3,900"),
    ],
    "fam_title": "Families without a roof",
    "fam_note": "Names and details come from what the families and the press published between 12 and 14 December (Blic, Telegraf, Kurir). Each amount is an estimate of materials and labour for that house — not a final bill, and every euro goes to a contractor's invoice.",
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
    "band_alt": "Five roofs on one baseline. The middle one has lost its ridge; the missing piece is marked in amber.",
}


def families(t: dict) -> str:
    cards = "".join(
        f'<li class="fam">'
        f'<span class="av" aria-hidden="true">{n}</span>'
        f'<div class="fam-body">'
        f'<p class="fam-name">{street}<span>{people}</span></p>'
        f'<p class="fam-what">{what}</p>'
        f'<p class="fam-need">{need} <b>{cost}</b></p>'
        f"</div></li>"
        for n, street, people, what, need, cost in t["fam"]
    )
    return cards


def facts(t: dict) -> str:
    return "".join(
        f'<li><b>{value}</b><span>{label}</span></li>' for value, label in t["facts"]
    )


def victims(t: dict) -> str:
    return "".join(f"<div><dt>{n}</dt><dd>{w}</dd></div>" for n, w in t["victims"])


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

    <section class="facts-block">
      <ul class="facts">{facts(t)}</ul>
      <p class="block-note">{t['facts_note']}</p>
    </section>

    <div class="goal">
      <p class="goal-top"><span class="raised" id="raised">0 €</span><span class="goal-of">{t['goal_label']} <b>{t['goal_fmt']}</b> €</span></p>
      <div class="bar" id="bar" role="progressbar" aria-label="{t['goal_label']} {t['goal_fmt']} €" aria-valuemin="0" aria-valuemax="{GOAL}" aria-valuenow="0">
        <i id="fill"></i>
      </div>
      <p class="goal-cap" id="goal-cap">{t['goal_caption']}</p>
    </div>

    <section class="victims-block">
      <h2>{t['victims_title']}</h2>
      <dl class="victims">{victims(t)}</dl>
      <p class="block-note">{t['victims_note']}</p>
    </section>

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

  <figure class="band">
    <img src="/roofline.png" width="3200" height="900" alt="{t['band_alt']}" loading="lazy" decoding="async">
  </figure>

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
