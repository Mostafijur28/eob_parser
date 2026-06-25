def validate_claim(claim):

    errors = []

    if not claim.get(
        "claim_control_number"
    ):
        errors.append(
            "missing claim number"
        )

    if claim.get(
        "payment_amount"
    ) is None:
        errors.append(
            "missing payment amount"
        )

    return errors