import re


class HealthPartnersParser:

    def parse(self, text):
        eft_number    = self.search(r"CHECK/EFT:\s*(\d+)", text)
        total_payment = self._search_amount(r"PAYMENT:\s*([\d,.]+)", text)

        claims = []
        blocks = re.split(r"PAT CTRL #:", text)[1:]

        for block in blocks:
            claims.append(self._parse_claim(block))

        return {
            "payer_name":           "HealthPartners",
            "eft_number":           eft_number,
            "total_payment":        total_payment,
            "claims":               claims,
            "provider_adjustments": self._extract_adjustments(text),
        }

    def _parse_claim(self, block):
        claim_number = self.search(r"CLM\s*#:\s*(\d+)", block)

        # Anchor patient name to any following labelled field
        patient = self.search(
            r"PATIENT:\s*(.*?)\s+(?:CLM\s+PAYMENT:|CLM\s+CHG:|CLM\s+STATUS:)",
            block
        )

        # Scoped to a single line — avoids cross-block bleed with re.S
        status_m = re.search(
            r"CLM\s+STATUS:\s*(\d+)\s+([^\n]+)",
            block
        )

        billed = self._search_amount(r"CLM\s+CHG:\s*([\d,.]+)", block)
        paid   = self._search_amount(r"CLM\s+PAYMENT:\s*([\d,.]+)", block)

        return {
            "patient_name":         patient,
            "claim_control_number": claim_number,
            "status_code":          status_m.group(1) if status_m else None,
            "status_description":   status_m.group(2).strip() if status_m else None,
            "billed_amount":        billed,
            "payment_amount":       paid,
            "service_lines":        self._extract_service_lines(block),
            "adjustments":          self._extract_claim_adjustments(block),
        }

    def _extract_service_lines(self, block):
        pattern = re.compile(
            r"(\d{8}(?:-\d{8})?)"   # DOS: single date or range
            r"\s+(D\d{4})"
            r"\s+([\d,.]+)"          # billed
            r"(?:\s+([\d,.]+))?"     # optional paid
        )
        lines = []
        for m in pattern.finditer(block):
            lines.append({
                "dos":            m.group(1),
                "procedure_code": m.group(2),
                "billed_amount":  self._to_float(m.group(3)),
                "payment_amount": self._to_float(m.group(4)) if m.group(4) else None,
            })
        return lines

    def _extract_claim_adjustments(self, block):
        """Per-claim ANSI adjustment reason codes (e.g. CO-45, PR-2)."""
        adjustments = []
        for m in re.finditer(r"(CO|PR|OA|CR)-(\d+)\s+([\d,.]+)", block):
            adjustments.append({
                "group_code":  m.group(1),
                "reason_code": m.group(2),
                "amount":      self._to_float(m.group(3)),
            })
        return adjustments

    def _extract_adjustments(self, text):
        """Top-level provider adjustments from the remittance summary."""
        adjustments = []
        for m in re.finditer(
            r"(Interest|Withhold|Incentive|Penalty)[^\$\n]*\$([\d,.]+)",
            text, re.I
        ):
            adjustments.append({
                "adjustment_type": m.group(1),
                "amount":          self._to_float(m.group(2)),
            })
        return adjustments

    def search(self, pattern, text):
        m = re.search(pattern, text, re.I | re.S)
        return m.group(1).strip() if m else None

    def _search_amount(self, pattern, text):
        m = re.search(pattern, text, re.I | re.S)
        return self._to_float(m.group(1)) if m else None

    def _to_float(self, value):
        if value is None:
            return None
        cleaned = value.replace(",", "").strip()
        if cleaned.startswith("(") and cleaned.endswith(")"):
            return -float(cleaned[1:-1])
        return float(cleaned)