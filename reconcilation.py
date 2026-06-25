def reconcile(
    remittance_total,
    claims,
    adjustments
):

    claim_total = sum(
        c.get(
            "payment_amount",
            0
        )
        for c in claims
    )

    adjustment_total = sum(
        a.get(
            "amount",
            0
        )
        for a in adjustments
    )

    calculated = (
        claim_total
        + adjustment_total
    )

    return {
        "expected":
            remittance_total,

        "actual":
            calculated,

        "matched":
            abs(
                remittance_total
                - calculated
            ) < 1
    }