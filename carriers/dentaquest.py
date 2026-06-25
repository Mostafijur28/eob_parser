import re


class DentaQuestParser:

    def parse(self, text):

        claims = []

        summary_pattern = re.compile(
            r"\|\s*(\d{15})\s*\|"
            r"\s*([\d,.]+)\s*\|"
            r"\s*([\d,.]+)\s*\|"
            r"\s*([\d,.]+)\s*\|"
            r"\s*([\d,.]+)\s*\|"
        )

        for m in summary_pattern.finditer(text):

            claims.append(
                {
                    "claim_control_number":
                        m.group(1),

                    "submitted_amount":
                        float(m.group(2)),

                    "patient_pay":
                        float(m.group(3)),

                    "writeoff":
                        float(m.group(4)),

                    "payment_amount":
                        float(m.group(5))
                }
            )

        payment_match = re.search(
            r"Payment Amount:\s*\$([\d,.]+)",
            text
        )

        return {

            "payer_name":
                "DentaQuest",

            "total_payment":
                float(
                    payment_match.group(1)
                    .replace(",", "")
                )
                if payment_match
                else None,

            "claims":
                claims,

            "provider_adjustments":
                []
        }