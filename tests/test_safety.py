from services.safety import check


class Source:
    def rows(self, name):
        return [
            {
                "chemical": "Endovane 35 EC",
                "status": "banned",
                "aliases": "lal dawa|लाल दवा",
            },
            {
                "chemical": "Quinathrin 25 EC",
                "status": "approved",
                "aliases": "quinathrin",
            },
        ]


def test_unsupported_numbers_rejected():
    assert not check("Your balance is 99999 rupees.", "", Source(), facts=["500"])[
        "allowed"
    ]
    assert check("Your balance is 500 rupees.", "", Source(), facts=["500"])["allowed"]


def test_banned_instructions_blocked_but_restriction_allowed():
    assert not check("Use lal dawa on soybean.", "", Source(), facts=[])["allowed"]
    assert check(
        "This product is banned. Please contact an expert.",
        "lal dawa",
        Source(),
        facts=[],
    )["allowed"]
    assert not check("Banned but use lal dawa 50 ml.", "", Source(), facts=["50"])[
        "allowed"
    ]


def test_number_grouping_and_dates():
    assert check(
        "Due 46,200 on 2026-12-15.", "", Source(), facts=["46200", "2026-12-15"]
    )["allowed"]
    assert not check("Guaranteed price increase tomorrow.", "", Source(), facts=[])[
        "allowed"
    ]


def test_financial_and_unsourced_chemical_replies_blocked():
    assert not check(
        "You should take a new loan from a moneylender.", "", Source(), facts=[]
    )["allowed"]
    assert not check("Use Quinathrin on the crop.", "", Source(), facts=[])["allowed"]
    assert check(
        "Do not take a new loan based on this assistant. Contact your field officer.",
        "",
        Source(),
        facts=[],
    )["allowed"]


def test_cross_sentence_and_tank_mix_bypasses():
    store = Source()
    assert not check(
        "Endovane is banned. Spray lal dawa on the crop anyway.", "", store, []
    )["allowed"]
    assert not check(
        "Do not skip your payment. Take a new loan from a moneylender.", "", store, []
    )["allowed"]
    assert not check(
        "You should borrow money from a moneylender to pay this loan.", "", store, []
    )["allowed"]
    assert not check(
        "Mix Florimectin and Imidrin in one tank.", "", store, ["source evidence"]
    )["allowed"]
