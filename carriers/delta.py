import re


class DeltaParser:

    PATIENT_BLACKLIST = [
        "date of birth", "license no", "business/dentist",
        "address", "dentist copy", "subscriber id",
        "claim no", "phone", "npi", "tax id", "tin",
        "rendering", "treating", "provider"
    ]

    def parse(self, text):
        claims = []
        blocks = re.split(r"Patient Name:", text, flags=re.I)[1:]

        for block in blocks:
            patient_name   = self.extract_patient(block)
            subscriber_id  = self.search(
                r"Subscriber\s*ID[:#]?\s*\n?\s*([^\n]+)", block
            )
            claim_number   = self.search(
                r"Claim\s*No\.?\s*[:#]?\s*\n?\s*(\d+)", block
            )
            payment_amount = self.search_amount(
                r"(?:Amount\s+Paid|Paid\s+Amt|Payment|Plan\s+Paid)"
                r"[:\s]+\$?([\d,]+\.\d{2})",
                block
            )
            service_lines  = self.extract_service_lines(block)

            claims.append({
                "patient_name":         patient_name,
                "subscriber_id":        subscriber_id,
                "claim_control_number": claim_number,
                "payment_amount":       payment_amount,
                "service_lines":        service_lines,
            })

        return {
            "payer_name":           "Delta Dental",
            "claims":               claims,
            "provider_adjustments": [],
        }

    def extract_patient(self, block):
        lines = [x.strip() for x in block.splitlines() if x.strip()]

        for line in lines:
            lower = line.lower()
            if any(kw in lower for kw in self.PATIENT_BLACKLIST):
                continue
            if len(line) < 3:
                continue
            if any(ch.isdigit() for ch in line):
                continue
            return line

        return None

    def extract_service_lines(self, block):
        pattern = re.compile(
            r"(\d{2}/\d{2}/\d{2,4})"   # DOS — 2 or 4 digit year
            r"\s+(D\d{4})"              # ADA procedure code
            r"\s+([\d,.]+)"             # billed amount
            r"(?:\s+([\d,.]+))?"        # optional paid amount
        )
        lines = []
        for m in pattern.finditer(block):
            lines.append({
                "dos":              m.group(1),
                "procedure_code":   m.group(2),
                "submitted_amount": self._to_float(m.group(3)),
                "payment_amount":   self._to_float(m.group(4)) if m.group(4) else None,
            })
        return lines

    def search(self, pattern, text):
        m = re.search(pattern, text, re.I | re.S)
        return m.group(1).strip() if m else None

    def search_amount(self, pattern, text):
        m = re.search(pattern, text, re.I | re.S)
        return self._to_float(m.group(1)) if m else None

    def _to_float(self, value):
        if value is None:
            return None
        cleaned = value.replace(",", "").strip()
        if cleaned.startswith("(") and cleaned.endswith(")"):
            return -float(cleaned[1:-1])
        return float(cleaned)