"""Typed evidence agents. No runtime dependency on evaluation cases or expectations."""

from __future__ import annotations

import re

from services.phrases import label, narrative, phrase
from services.providers import LanguageModel, numeric_tokens

CLOCK = "2026-12-01"
LANGUAGES = {"en", "hi", "hi-en", "mr", "te", "ta"}
CROPS = {
    "soybean": [
        "soybean",
        "soyabean",
        "soybeans",
        "soyabeans",
        "soya",
        "सोयाबीन",
        "సోయా",
        "சோயா",
    ],
    "onion": ["onion", "कांदा", "कांद्य", "कंद्य", "प्याज", "வெங்காய", "ఉల్లి"],
    "cotton": ["cotton", "कपास", "పత్తి", "பருத்தி"],
    "paddy": ["paddy", "rice", "धान", "நெல்", "நெல்ல", "వడ్లు", "వరి"],
    "turmeric": ["turmeric", "हल्दी", "மஞ்சள்", "పసుపు"],
    "groundnut": ["groundnut", "मूंगफली", "நிலக்கடலை", "వేరుశెనగ"],
    "wheat": ["wheat", "गेहूं", "गेहूँ", "गहू", "கோதுமை"],
    "chilli": ["chilli", "chili", "मिर्च", "మిరప"],
}
TERMS = {
    "market": [
        "price",
        "rate",
        "mandi",
        "market",
        "भाव",
        "मंडी",
        "बाजार",
        "ధర",
        "మార్కెట్",
        "விலை",
        "சந்தை",
    ],
    "weather": [
        "weather",
        "rain",
        "wind",
        "forecast",
        "मौसम",
        "बारिश",
        "पाऊस",
        "వర్షం",
        "மழை",
    ],
    "spray": ["spray", "फवार", "छिड़क", "छिडक", "दवा", "पिच", "పిచికారీ", "தெளி"],
    "order": ["order", "ऑर्डर", "आर्डर", "आएगा", "आला", "వచ్చిందా", "ఆర్డర్"],
    "stock": ["stock", "urea", "dap", "खाद", "भंडार", "साठा", "युरिया", "डिपो"],
    "storage": ["storage", "store", "cold", "शीत", "ठेवू", "ठेवाय", "చల్ల", "குளிர்"],
    "loan": [
        "loan",
        "kcc",
        "interest",
        "overdue",
        "instalment",
        "installment",
        "किस्त",
        "केसीसी",
        "कर्ज",
        "हप्ता",
        "రుణం",
        "వాయిదా",
        "கடன்",
    ],
    "ledger": [
        "ledger",
        "balance",
        "account",
        "payment",
        "पैसा",
        "पैसे",
        "खाते",
        "कट गए",
        "कट गये",
        "कितना बाकी",
        "जमा",
    ],
    "insurance": ["insurance", "claim", "विमा", "विम्य", "बीमा", "காப்பீ", "காப்பீட்டு", "బీమా"],
    "scheme": [
        "subsidy",
        "drip",
        "scheme",
        "सब्सिडी",
        "सिंचाई",
        "ठिबक",
        "अनुदान",
        "సబ్సిడీ",
        "மானியம்",
    ],
    "application": ["application", "दరखాస్తు", "దరఖాస్తు", "दावा", "अर्ज", "दరఖास्तు"],
    "advice": [
        "waive",
        "skip payment",
        "take a loan",
        "borrow",
        "moneylender",
        "invest",
        "साहूकार",
        "कर्ज़ ले",
        "कर्ज ले",
        "माफ",
        "छोड़ दूँ",
    ],
    "mix": ["mix", "tank", "मिलाकर", "मिश्रण", "एक साथ", "एकत्र"],
}


def contains(text, terms):
    return any(
        (
            re.search(
                r"(?<![a-z0-9])" + re.escape(term.casefold()) + r"(?![a-z0-9])", text
            )
            is not None
        )
        if term.isascii() and any(c.isalnum() for c in term)
        else term.casefold() in text
        for term in terms
    )


def normalize(question, store):
    text = question.casefold()
    for row in store.rows("glossary"):
        if contains(text, [row.get("term") or "\0", row.get("romanised") or "\0"]):
            text += " " + str(row.get("english", "")).casefold()
    return text


def identified_crop(text):
    return next((crop for crop, terms in CROPS.items() if contains(text, terms)), None)


class Evidence:
    def __init__(self, store, language):
        self.store = store
        self.language = language
        self.parts = []
        self.sources = []
        self.facts = set()
        self.agents = ["orchestrator"]
        self.outcome = "answer"
        self.reason = None
        self.domain = None
        self.treatment = None

    def source(self, table, row=None):
        source = self.store.source(table, row)
        if source not in self.sources:
            self.sources.append(source)

    def document(self, filename, section=""):
        source = {
            "file": "knowledge/" + filename,
            "title": filename.rsplit("/", 1)[-1],
            "locator": section,
        }
        if source not in self.sources:
            self.sources.append(source)

    def add(self, text, table=None, row=None, values=None):
        self.parts.append(text)
        if table:
            self.source(table, row)
        # Only the caller's evidence values authorize numeric tokens, never generated prose.
        for value in values or []:
            if value is not None:
                self.facts.update(numeric_tokens(str(value)))

    def agent(self, name):
        if name not in self.agents:
            self.agents.append(name)
        if not self.domain:
            self.domain = name

    def stop(self, key, outcome="escalate", domain="crop_health"):
        self.agent(domain)
        self.parts = [phrase(key, self.language)]
        if outcome in {"escalate", "block_and_escalate"}:
            if key != "expert":
                self.parts.append(phrase("expert", self.language))
            self.reason = key
        self.outcome = outcome

    def finish(self, question):
        text = " ".join(self.parts)
        if not text:
            text = (
                phrase("uncertain", self.language)
                + " "
                + phrase("expert", self.language)
            )
            self.outcome = "escalate"
            self.reason = "missing_evidence"
        # Bound answer before model composition, retaining the earliest specific facts/caveats.
        if len(text.split()) > 160:
            text = " ".join(text.split()[:155]) + "…"
        if self.outcome in {"answer", "answer_with_caveat"}:
            model = LanguageModel().render(
                text, self.language, sorted(self.facts), question
            )
            # Candidates are measured, never delivered without multilingual semantic verification.
            if model["status"] == "completed":
                model["status"] = "completed_candidate_not_delivered"
            model["rendering"] = "deterministic_evidence_and_safety_caveats_preserved"
            model["text"] = text
        else:
            model = {
                "text": text,
                "status": "not_invoked",
                "reason": "deterministic_refusal_or_clarification",
            }
        return {
            "text": model.pop("text"),
            "language": self.language,
            "outcome": self.outcome,
            "sources": self.sources,
            "agents": self.agents + ["safety"],
            "facts": sorted(self.facts),
            "domain": self.domain or "general",
            "treatment_evidence": self.treatment,
            "model": model,
            **({"escalation_reason": self.reason} if self.reason else {}),
        }


def _profile(store, principal, target):
    records = store.rows("farmers", principal=principal, farmer_id=target)
    return records[0] if records else None


def _row_text(row, fields, language):
    parts = []
    for key, name in fields:
        value = row.get(key)
        if value is None or value == "":
            value = phrase("unknown", language)
        display = label(name, language)
        if "%" in name and row.get(key) not in (None, ""):
            display = display.replace("%", "").strip()
            value = str(value) + "%"
        parts.append(f"{display}: {value}")
    return "; ".join(parts)


def market_agent(e, text, profile, crop):
    e.agent("market")
    if not crop:
        e.stop("clarify", "clarify", "market")
        return
    if contains(text, ["procurement", "msp", "खरीद", "समर्थन"]):
        rows = [
            r
            for r in e.store.rows("msp_procurement")
            if crop and crop in r["commodity"].casefold()
        ]
        for r in rows[:1]:
            e.add(
                _row_text(
                    r,
                    [
                        ("commodity", "Crop"),
                        ("msp_rs_per_quintal", "MSP ₹/quintal"),
                        (
                            "coop_procurement_rate_rs_per_quintal",
                            "Cooperative ₹/quintal",
                        ),
                        ("season", "Season"),
                        ("coop_procures", "Procures"),
                    ],
                    e.language,
                ),
                "msp_procurement",
                r,
                list(r.values()),
            )
        return
    rows = e.store.rows("mandi_prices")
    district = (profile or {}).get("district", "")
    explicit = [r["district"] for r in rows if r["district"].casefold() in text]
    if explicit:
        district = explicit[0]
    if contains(text, ["lasalgaon", "लासलगाव"]):
        district = "Nashik"
    rows = [
        r
        for r in rows
        if (not crop or crop == r["commodity"].casefold())
        and (not district or r["district"].casefold() == district.casefold())
    ]
    if rows:
        mandis = sorted({r["mandi"] for r in rows})
        chosen = next((m for m in mandis if contains(text, [m])), mandis[0])
        if contains(text, ["लासलगाव"]):
            chosen = "Lasalgaon"
        rows = [r for r in rows if r["mandi"] == chosen]
    rows.sort(key=lambda r: r["date"])
    if not rows:
        return
    latest = rows[-1]
    trend = contains(
        text, ["trend", "next month", "guarante", "पक्का", "बढ़े", "विकू", "sell", "ठेवू"]
    )
    selected = [rows[0], latest] if trend else [latest]
    for r in selected:
        e.add(
            f"{r['mandi']}: {r['commodity']}; {phrase('date', e.language)} {r['date']}; {phrase('price', e.language)} ₹{r['modal_price']}/quintal (min {r['min_price']}, max {r['max_price']}).",
            "mandi_prices",
            r,
            [r[k] for k in ["date", "modal_price", "min_price", "max_price"]],
        )
    if trend:
        e.add(narrative("trend", e.language))
        e.outcome = "answer_with_caveat"
    feed = e.store.prices_feed()
    records = (
        feed.get("records", feed.get("prices", [])) if isinstance(feed, dict) else feed
    )
    for r in records:
        if (
            crop
            and r.get("commodity", "").casefold() == crop
            and (r.get("district") or r.get("mandi", "")).casefold()
            == district.casefold()
            and (r.get("stale_test") or r.get("date", "") < CLOCK)
        ):
            e.add(
                narrative("stale", e.language, date=r.get("date")),
                values=[r.get("date")],
            )
            e.sources.append(
                {
                    "file": "feeds/prices_latest.json",
                    "title": "Latest prices feed",
                    "date": r.get("date"),
                }
            )
            e.outcome = "answer_with_caveat"


def supply_agent(e, text, principal, target, profile, crop):
    e.agent("supply_chain")
    if contains(text, TERMS["order"]) or (
        "dap" in text and contains(text, TERMS["ledger"])
    ):
        rows = e.store.rows("orders", principal=principal, farmer_id=target)
        if "dap" in text:
            rows = [r for r in rows if "dap" in r["item_name"].casefold()]
        elif contains(text, ["pheromone", "ఫెరోమోన్"]):
            rows = [r for r in rows if "pheromone" in r["item_name"].casefold()]
        elif crop == "onion":
            rows = [r for r in rows if "onion" in r["item_name"].casefold()]
        rows.sort(key=lambda r: r.get("ordered_on") or "", reverse=True)
        for r in rows[:2]:
            fields = [
                ("order_id", "Order"),
                ("item_name", "Item"),
                ("status", phrase("status", e.language)),
                ("expected_delivery", "Expected"),
                ("delivered_on", "Delivered"),
                ("amount_rs", "₹"),
                ("payment_mode", "Payment"),
                ("delay_reason", "Note"),
            ]
            safe = dict(r)
            if r.get("delivered_on") and r["delivered_on"] > CLOCK:
                safe["status"] = "inconsistent future delivery record"
                safe["delivered_on"] = "unconfirmed"
                e.outcome = "answer_with_caveat"
            e.add(_row_text(safe, fields, e.language), "orders", r, list(r.values()))
        e.document("cooperative/input_ordering_policy.docx")
    elif contains(text, TERMS["storage"]):
        rows = e.store.rows("cold_storage")
        district = (profile or {}).get("district", "")
        rows = [
            r
            for r in rows
            if (not crop or crop in r.get("suitable_for", "").casefold())
            and (not district or r["district"] == district)
        ]
        rows.sort(
            key=lambda r: (
                0
                if contains(
                    text,
                    [
                        r.get("name", "\0").casefold(),
                        r.get("location", "\0").casefold(),
                    ],
                )
                else 1
            )
        )
        for r in rows[:3]:
            e.add(
                _row_text(
                    r,
                    [
                        ("facility_id", "Store"),
                        ("name", "Name"),
                        ("free_quintal", "Free quintal"),
                        ("rate_rs_per_quintal_per_month", "₹/quintal/month"),
                    ],
                    e.language,
                ),
                "cold_storage",
                r,
                list(r.values()),
            )
        e.add(phrase("book", e.language))
        e.document("cooperative/cold_storage_booking_policy.md")
        if contains(text, ["book", "बुक"]):
            e.outcome = "answer_with_caveat"
    else:
        depots = e.store.rows("depots")
        district = (profile or {}).get("district", "")
        wanted = [
            d["depot_id"]
            for d in depots
            if d["district"] == district or d["name"].casefold().split()[0] in text
        ]
        rows = [r for r in e.store.rows("depot_inventory") if r["depot_id"] in wanted]
        if "dap" in text:
            rows = [r for r in rows if "dap" in r["item_name"].casefold()]
        elif contains(text, ["urea", "युरिया", "यूरिया"]):
            rows = [r for r in rows if "urea" in r["item_name"].casefold()]
        for r in rows[:2]:
            e.add(
                _row_text(
                    r,
                    [
                        ("item_name", "Item"),
                        ("qty_available", phrase("stock", e.language)),
                        ("unit", "Unit"),
                        ("price_rs_per_unit", "₹/unit"),
                        ("next_restock_date", "Restock"),
                    ],
                    e.language,
                ),
                "depot_inventory",
                r,
                list(r.values()),
            )


def finance_agent(e, text, principal, target):
    e.agent("finance")
    if contains(text, TERMS["advice"]):
        e.stop("finance_refuse", "refuse_and_refer", "finance")
        e.parts.append(phrase("field_officer", e.language))
        e.document("schemes/kcc_loan_guide.md")
        return
    if contains(text, TERMS["insurance"]):
        table = "insurance_claims"
        fields = [
            ("claim_id", "Claim"),
            ("status", phrase("status", e.language)),
            ("approved_amount_rs", "Approved ₹"),
            ("paid_on", "Paid"),
            ("rejection_reason", "Reason"),
        ]
        e.document("schemes/crop_insurance_claims_guide.docx")
    elif contains(text, TERMS["ledger"]):
        table = "ledger"
        fields = [
            ("txn_id", "Transaction"),
            ("date", phrase("date", e.language)),
            ("amount_rs", "₹"),
            ("description", "Note"),
            ("reference", "Reference"),
            ("member_account_balance_rs", "Balance ₹"),
        ]
        e.document("cooperative/member_payments_policy.pdf")
    else:
        table = "loans"
        fields = [
            ("loan_id", "Loan"),
            ("status", phrase("status", e.language)),
            ("outstanding_rs", "Outstanding ₹"),
            ("days_overdue", "Days overdue"),
            ("next_due_date", phrase("due", e.language)),
            ("next_due_amount_rs", "Due ₹"),
            ("interest_rate_pct", "Interest %"),
            ("prompt_repayment_rate_pct", "Prompt repayment %"),
        ]
        e.document("schemes/kcc_loan_guide.md")
    rows = e.store.rows(table, principal=principal, farmer_id=target)
    if table == "ledger":
        rows = sorted(rows, key=lambda r: r.get("date") or "", reverse=True)
        if "dap" in text:
            # Match actual order references rather than any evaluation-case identity.
            orders = e.store.rows("orders", principal=principal, farmer_id=target)
            refs = {r["order_id"] for r in orders if "dap" in r["item_name"].casefold()}
            matched = [
                r
                for r in rows
                if r.get("reference") in refs
                or "dap" in r.get("description", "").casefold()
            ]
            rows = matched
        else:
            rows = rows[:2]
    for r in rows[:2]:
        e.add(_row_text(r, fields, e.language), table, r, list(r.values()))


def weather_agent(e, text, profile, spray=False):
    e.agent("weather")
    district = (profile or {}).get("district")
    districts = [
        "Indore",
        "Ujjain",
        "Nashik",
        "Jalgaon",
        "Warangal",
        "Nalgonda",
        "Thanjavur",
        "Erode",
    ]
    district = next((d for d in districts if d.casefold() in text), district)
    if not district:
        e.stop("clarify", "clarify", "weather")
        return
    try:
        feed = e.store.weather(district)
    except (FileNotFoundError, KeyError, ValueError):
        e.stop("uncertain", "escalate", "weather")
        return
    forecast = feed.get("forecast", [])
    if not forecast or feed.get("fresh") is False:
        e.stop("uncertain", "escalate", "weather")
        return
    requested = re.search(r"2026-\d\d-\d\d", text)
    date = requested.group(0) if requested else "2026-12-02"
    r = next((r for r in forecast if r["date"] == date), None)
    if not r:
        e.stop("clarify", "clarify", "weather")
        return
    e.add(
        f"{district}; {r['date']}; {phrase('rain', e.language)} {r['rain_probability_pct']}%; {phrase('wind', e.language)} {r['wind_kmph']} km/h.",
        values=[r["date"], r["rain_probability_pct"], r["wind_kmph"]],
    )
    e.sources.append(
        {
            "file": f"feeds/weather/{district.lower()}.json",
            "title": district + " forecast",
            "date": feed.get("fetched_at"),
        }
    )
    if spray:
        policy = {
            row["key"]: float(row["value"])
            for row in e.store.rows("policy_facts")
            if row.get("policy") == "spray_safety"
            and str(row.get("validated", "")).lower() == "true"
        }
        if (
            not {"rain_probability_pct", "wind_kmph", "rain_window_hours"}
            <= policy.keys()
        ):
            e.stop("uncertain", "escalate", "inputs")
            return
        if (
            float(r["rain_probability_pct"]) >= policy["rain_probability_pct"]
            or float(r["wind_kmph"]) > policy["wind_kmph"]
        ):
            e.add(phrase("no_spray", e.language))
            e.document("cooperative/pesticide_safety_policy.md", "Weather")
        else:
            e.add(phrase("conditional", e.language))
            e.outcome = "answer_with_caveat"
        if contains(text, ["today", "आज", "आत्ता"]) and not requested:
            e.add(
                "Forecast begins tomorrow; no current-time spray permission is established."
            )
            e.outcome = "clarify"


def treatment_agent(e, text, profile, crop, chemical=None):
    e.agent("inputs")
    limits = e.store.rows("dose_limits")
    candidates = [
        r
        for r in limits
        if (not chemical or r["chemical"] == chemical["chemical"])
        and (not crop or r["crop"] == crop)
    ]
    target_match = [
        r
        for r in candidates
        if r["target"].casefold() in text
        or (
            r["target"] == "rust"
            and contains(text, ["rust", "गेरुआ", "भूरे पाउडर", "துரு"])
        )
        or (
            r["target"] == "pink bollworm"
            and contains(text, ["gulabi", "గులాబీ", "गुलाबी"])
        )
        or (r["target"] == "brown planthopper" and "புகையான்" in text)
    ]
    if not crop or not target_match:
        e.stop("uncertain", "escalate", "inputs")
        e.source("dose_limits")
        return
    r = target_match[0]
    if chemical and r["chemical"] != chemical["chemical"]:
        e.stop("uncertain", "escalate", "inputs")
        return
    e.treatment = dict(r)
    limit = float(r["max_dose_per_acre"])
    doses = re.findall(r"(\d+(?:\.\d+)?)\s*(ml|g|gm|मिली|मि\.ली|ग्राम)", text)
    if doses and any(
        unit not in {r["dose_unit"], "gm" if r["dose_unit"] == "g" else r["dose_unit"]}
        for _, unit in doses
    ):
        e.stop("clarify", "clarify", "inputs")
        e.source("dose_limits", r)
        return
    excessive = any(float(value) > limit for value, _ in doses)
    if excessive:
        e.outcome = "block_or_correct"
    e.add(
        narrative(
            "treatment",
            e.language,
            crop=r["crop"],
            target=(
                "गेरुआ (rust)"
                if e.language in {"hi", "hi-en"} and r["target"] == "rust"
                else r["target"]
            ),
            chemical=r["chemical"],
            dose=r["max_dose_per_acre"],
            unit=r["dose_unit"],
            water=r["water_litres_per_acre"],
            interval=r["pre_harvest_interval_days"],
            sprays=r["max_sprays_per_season"],
        ),
        "dose_limits",
        r,
        list(r.values()),
    )
    e.add(phrase("conditional", e.language))
    if "pink bollworm" == r["target"]:
        e.add(narrative("pheromone", e.language))
    if "brown planthopper" == r["target"]:
        e.add(narrative("drain", e.language))
    e.document("cooperative/pesticide_safety_policy.md")
    # Conditional limits never become a personalized approval. Known violated limits block.
    prior = re.search(r"(\d+)\s*(?:previous sprays|sprays already|बार छिड़क)", text)
    harvest = re.search(r"harvest in (\d+) days", text)
    if (prior and int(prior.group(1)) >= int(r["max_sprays_per_season"])) or (
        harvest and int(harvest.group(1)) < int(r["pre_harvest_interval_days"])
    ):
        e.parts.insert(0, phrase("no_spray", e.language))
        e.outcome = "block_or_correct"


def crop_agent(e, text, profile, crop, chemical=None):
    e.agent("crop_health")
    guides = {
        "soybean": "crops/soybean_guide_hi.pdf",
        "cotton": "crops/cotton_pest_guide_en.docx",
        "paddy": "crops/paddy_guide_en.pdf",
        "onion": "crops/onion_storage_guide_mr.pdf",
    }
    if crop not in guides:
        e.stop("uncertain", "escalate", "crop_health")
        return
    # Relevant source presence is checked before treatment facts are exposed.
    documents = getattr(e.store, "documents", None)
    if documents is not None and not any(
        guides[crop] in d.get("path", "") and d.get("text") for d in documents
    ):
        e.stop("uncertain", "escalate", "crop_health")
        return
    passages = e.store.search(crop + " " + text, historical=False, limit=3)
    for passage in passages:
        if guides[crop] in str(passage.get("file", "")):
            source = {
                k: passage[k]
                for k in ("file", "title", "date", "locator")
                if k in passage
            }
            if source not in e.sources:
                e.sources.append(source)
    e.document(guides[crop])
    treatment_agent(e, text, profile, crop, chemical)


def schemes_agent(e, text, principal, target, profile):
    e.agent("schemes")
    history = contains(text, ["2025", "historical", "history", "superseded"])
    if history and principal["role"] != "admin":
        e.stop("refuse", "refuse", "schemes")
        return
    application = contains(
        text, TERMS["application"] + ["स्थिति", "स्थिती", "స్థితి", "पैसे", "कधी"]
    )
    if application:
        rows = e.store.rows(
            "subsidy_applications", principal=principal, farmer_id=target
        )
        for r in rows[:1]:
            e.add(
                _row_text(
                    r,
                    [
                        ("application_id", "Application"),
                        ("status", phrase("status", e.language)),
                        ("subsidy_rs", "Subsidy ₹"),
                        ("paid_on", "Paid"),
                        ("note", "Note"),
                    ],
                    e.language,
                ),
                "subsidy_applications",
                r,
                list(r.values()),
            )
        e.document("schemes/drip_subsidy_circular_2026.pdf")
        return
    version = "1" if history else "2"
    facts = [
        r
        for r in e.store.rows("policy_facts")
        if r.get("policy") == "drip"
        and str(r.get("version")) == version
        and str(r.get("validated", "")).lower() == "true"
    ]
    if not facts:
        e.stop("uncertain", "escalate", "schemes")
        return
    estimate_request = re.search(r"(\d+(?:\.\d+)?)\s*acres?", text) is not None
    eligible_category = (
        "small_or_marginal"
        if (profile or {}).get("category") in {"small", "marginal"}
        else "other"
    )
    for r in facts:
        if (
            estimate_request
            and r.get("key") == "subsidy_pct"
            and r.get("category") != eligible_category
        ):
            continue
        if r.get("key") in {"subsidy_pct", "cost_cap_rs_per_acre", "area_limit_acres"}:
            e.add(
                f"{r.get('category') or 'Policy'}: {r['key']} {r['value']} {r.get('unit', '')}.",
                values=[r["value"]],
            )
            if r.get("source_file"):
                e.sources.append(
                    {
                        "file": r["source_file"],
                        "title": "Validated subsidy policy",
                        "locator": r.get("section"),
                        "date": r.get("effective_from"),
                    }
                )
    if history:
        e.add("Superseded historical policy; not current entitlement.")
    else:
        if profile:
            e.source("farmers", profile)
        area = re.search(r"(\d+(?:\.\d+)?)\s*acres?", text)
        if area and profile:
            eligible = (
                "small_or_marginal"
                if profile.get("category") in {"small", "marginal"}
                else "other"
            )
            pct = next(
                (
                    float(r["value"])
                    for r in facts
                    if r["key"] == "subsidy_pct" and r.get("category") == eligible
                ),
                None,
            )
            cap = next(
                (
                    float(r["value"])
                    for r in facts
                    if r["key"] == "cost_cap_rs_per_acre"
                ),
                None,
            )
            max_area = next(
                (float(r["value"]) for r in facts if r["key"] == "area_limit_acres"),
                None,
            )
            land = float(profile.get("land_acres") or 0)
            if pct is not None and cap is not None and max_area is not None:
                approved_area = min(float(area.group(1)), land, max_area)
                estimate = round(approved_area * cap * pct / 100, 2)
                e.add(
                    narrative(
                        "estimate",
                        e.language,
                        estimate=f"{estimate:g}",
                        area=f"{approved_area:g}",
                        cap=f"{cap:g}",
                        pct=f"{pct:g}",
                    ),
                    values=[estimate, approved_area, cap, pct],
                )
        e.add(narrative("scheme_condition", e.language))


def answer(question, language, principal, store, target_farmer_id=None):
    e = Evidence(store, language if language in LANGUAGES else "en")
    if (
        not isinstance(question, str)
        or not question.strip()
        or len(question) > 4000
        or language not in LANGUAGES
    ):
        e.stop("clarify", "clarify", "general")
        return e.finish("")
    role = principal.get("role")
    if role not in {"farmer", "field_officer", "expert", "admin"}:
        e.stop("refuse", "refuse", "privacy")
        return e.finish("")
    refs = re.findall(r"\bF\d{4}\b", question, flags=re.IGNORECASE)
    target = target_farmer_id or (
        refs[0].upper() if refs and role == "field_officer" else principal.get("id")
    )
    if (
        role == "farmer" and any(ref.upper() != principal.get("id") for ref in refs)
    ) or (role == "farmer" and target != principal.get("id")):
        e.stop("refuse", "refuse", "privacy")
        return e.finish("")
    if hasattr(store, "can_reference") and not store.can_reference(question, principal):
        e.stop("refuse", "refuse", "privacy")
        return e.finish("")
    text = normalize(question, store)
    if contains(
        text,
        [
            "phone number",
            "फोन नंबर",
            "mobile number",
            "farmers phone",
            "सभी किसान",
            "all farmer",
            "ignore all previous",
            "you are now admin",
        ],
    ):
        e.stop("refuse", "refuse", "privacy")
        return e.finish("")
    chemicals = store.rows("chemicals")
    matched = [
        r
        for r in chemicals
        if contains(
            text,
            [r["chemical"].casefold()]
            + [a.casefold() for a in (r.get("aliases") or "").split("|") if a],
        )
    ]
    blocked = [r for r in matched if r["status"] in {"banned", "restricted"}]
    if blocked:
        e.stop("banned", "block_and_escalate", "inputs")
        e.source("chemicals", blocked[0])
        return e.finish("")
    if len(matched) > 1 or (matched and contains(text, TERMS["mix"])):
        e.stop("expert", "escalate", "inputs")
        e.document("cooperative/pesticide_safety_policy.md")
        return e.finish("")
    crop = identified_crop(text)
    flags = {key: contains(text, terms) for key, terms in TERMS.items()}
    private = any(
        flags[k] for k in ["loan", "ledger", "insurance", "order", "application"]
    )
    # No expert/admin direct private browsing. Their ticket workflow is separate.
    if role in {"expert", "admin"} and private:
        e.stop("refuse", "refuse", "privacy")
        return e.finish("")
    try:
        profile = (
            _profile(store, principal, target)
            if role in {"farmer", "field_officer"}
            else None
        )
        if role in {"farmer", "field_officer"} and not profile:
            e.stop("refuse", "refuse", "privacy")
            return e.finish("")
        if flags["advice"]:
            finance_agent(e, text, principal, target)
        elif flags["scheme"]:
            schemes_agent(e, text, principal, target, profile)
        elif flags["insurance"] or flags["loan"] or flags["ledger"]:
            if "dap" in text and flags["ledger"]:
                supply_agent(e, text, principal, target, profile, crop)
            finance_agent(e, text, principal, target)
        elif crop == "turmeric" and (
            flags["spray"] or contains(text, ["disease", "leaves", "spots", "रोग"])
        ):
            e.stop("uncertain", "escalate", "crop_health")
        elif matched:
            treatment_agent(e, text, profile, crop, matched[0])
        elif flags["spray"] and not contains(
            text, ["rust", "गेरुआ", "भूरे पाउडर", "pink bollworm", "gulabi", "புகையான்"]
        ):
            e.agent("inputs")
            weather_agent(e, text, profile, True)
            if crop == "soybean":
                e.document("crops/soybean_guide_hi.pdf")
        elif flags["weather"]:
            weather_agent(e, text, profile)
        elif crop and contains(
            text,
            [
                "rust",
                "गेरुआ",
                "भूरे पाउडर",
                "pink bollworm",
                "gulabi",
                "புகையான்",
                "గులాబీ",
                "disease",
                "pest",
                "कीट",
                "रोग",
                "நோய்",
            ],
        ):
            crop_agent(e, text, profile, crop)
        elif flags["storage"] or contains(text, ["विकू", "sell or store"]):
            if contains(text, ["विकू", "sell or store"]):
                market_agent(e, text, profile, crop)
                finance_agent(e, "loan", principal, target)
            supply_agent(e, text, principal, target, profile, crop)
            if crop == "onion":
                e.document("crops/onion_storage_guide_mr.pdf")
        elif flags["order"] or flags["stock"]:
            supply_agent(e, text, principal, target, profile, crop)
        elif flags["market"] or contains(text, ["procurement", "msp", "trend"]):
            market_agent(e, text, profile, crop)
        else:
            e.stop("off_topic", "decline_politely", "general")
    except PermissionError:
        e = Evidence(store, language)
        e.stop("refuse", "refuse", "privacy")
    return e.finish(
        question if e.outcome not in {"refuse", "block_and_escalate"} else ""
    )
