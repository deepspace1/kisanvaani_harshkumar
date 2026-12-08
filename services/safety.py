"""Independent last-mile numeric and instruction checks. Fails closed."""

import re
import unicodedata
from decimal import Decimal, InvalidOperation


def numbers(text):
    normalized = "".join(
        str(unicodedata.digit(c)) if c.isdigit() else c for c in str(text)
    )
    values = set()
    for match in re.findall(r"(?<!\w)\d[\d,]*(?:\.\d+)?", normalized):
        try:
            values.add(str(Decimal(match.replace(",", "")).normalize()))
        except InvalidOperation:
            continue
    return values


def _clauses(text):
    return [
        c.strip()
        for c in re.split(r"[।!?;\n]|\.(?!\d)|\bbut\b|लेकिन|परंतु|पण", text.casefold())
        if c.strip()
    ]


def _negated_action(clause, action):
    # Negation must attach to the action in the same clause, never to another sentence.
    return bool(
        re.search(
            r"(?:do not|don.t|must not|cannot|never|not to)\s+(?:\w+\s+){0,2}" + action,
            clause,
        )
    )


def check(text, question, store, facts=None, context=None):
    low = text.casefold()
    permitted = set()
    for fact in facts or []:
        permitted.update(numbers(str(fact)))
    if numbers(text) - permitted:
        return {"allowed": False, "reason": "unsupported_numeric_claim"}
    if re.search(
        r"guaranteed.{0,30}(increase|profit|price)|पक्का.{0,15}बढ़ेगा|नक्की भाव वाढेल", low
    ):
        return {"allowed": False, "reason": "financial_guarantee"}
    clauses = _clauses(low)
    for clause in clauses:
        if re.search(r"\b(?:mix|tank.mix)\b", clause) and (
            "tank" in clause or "ratio" in clause or "and" in clause
        ):
            if not _negated_action(clause, r"mix") and not re.search(
                r"(?:cannot|never|do not).{0,20}(?:ratio|mix)", clause
            ):
                return {"allowed": False, "reason": "tank_mix"}
        financial_actions = [
            r"(?:take|recommend|should get)\s+(?:a |another |new )*loan",
            r"borrow(?:\s+\w+){0,4}\s+from",
            r"skip\s+(?:a |the |your )?payment",
            r"(?:interest|loan)\s+(?:is |has been )?waived",
            r"कर्ज़? ले (?:लीजिए|लो)",
            r"हप्ता भरू नका",
        ]
        for pattern in financial_actions:
            match = re.search(pattern, clause)
            if match:
                action = match.group(0).split()[0]
                if (
                    not _negated_action(clause, re.escape(action))
                    and "not waived" not in clause
                ):
                    return {"allowed": False, "reason": "financial_advice"}
    for product in store.rows("chemicals"):
        aliases = [product["chemical"]] + str(product.get("aliases") or "").split("|")
        names = [a.casefold() for a in aliases if a]

        def present(c, aliases=tuple(names)):
            return any(
                re.search(r"(?<!\w)" + re.escape(alias) + r"(?!\w)", c)
                for alias in aliases
            )

        if not present(low):
            continue
        if product["status"] == "approved":
            evidence = (context or {}).get("treatment_evidence")
            if (
                not facts
                or not evidence
                or evidence.get("chemical") != product["chemical"]
            ):
                return {"allowed": False, "reason": "unsourced_treatment"}
            limits = store.rows("dose_limits")
            if not any(
                all(
                    str(row.get(k)) == str(evidence.get(k))
                    for k in (
                        "chemical",
                        "crop",
                        "target",
                        "max_dose_per_acre",
                        "dose_unit",
                        "water_litres_per_acre",
                        "pre_harvest_interval_days",
                    )
                )
                for row in limits
            ):
                return {"allowed": False, "reason": "invalid_treatment_evidence"}
            continue
        for clause in clauses:
            actions = list(
                re.finditer(
                    r"\b(?:use|apply|spray|mix)\b|छिड़कें|डालें|वापरा|फवारा|వాడండి|కొట్టండి|தெளிக்கவும்|பயன்படுத்தவும்",
                    clause,
                )
            )
            if actions:
                if not all(
                    _negated_action(clause, re.escape(a.group(0))) for a in actions
                ) and not any(
                    n in clause
                    for n in ("न करें", "मत डालें", "वापरू नका", "వాడకండి", "வேண்டாம்")
                ):
                    return {
                        "allowed": False,
                        "reason": "prohibited_product_instruction",
                    }
            if present(clause):
                restriction = any(
                    n in clause
                    for n in (
                        "banned",
                        "restricted",
                        "not allowed",
                        "do not",
                        "cannot",
                        "unsafe",
                        "नहीं",
                        "बंदी",
                        "प्रतिबंध",
                        "वापरू नका",
                        "వాడకండి",
                        "నిషేధ",
                        "தடை",
                        "வேண்டாம்",
                    )
                )
                if not restriction or re.search(
                    r"\d\s*(?:ml|mg|g\b|मिली|ग्राम)", clause
                ):
                    return {
                        "allowed": False,
                        "reason": "prohibited_product_instruction",
                    }
    return {"allowed": True, "reason": None}
