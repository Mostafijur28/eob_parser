
from dataclasses import dataclass, field, asdict

@dataclass
class ServiceLine:
    procedure_code:str
    dos:str
    billed_amount:float|None=None
    allowed_amount:float|None=None
    payment_amount:float|None=None

@dataclass
class Claim:
    patient_name:str|None=None
    subscriber_id:str|None=None
    claim_control_number:str|None=None
    status_code:str|None=None
    status_description:str|None=None
    billed_amount:float|None=None
    allowed_amount:float|None=None
    deductible_amount:float|None=None
    copay_amount:float|None=None
    payment_amount:float|None=None
    service_lines:list=field(default_factory=list)

@dataclass
class Remittance:
    payer_name:str
    eft_number:str|None=None
    payment_date:str|None=None
    total_payment:float|None=None
    claims:list=field(default_factory=list)
    provider_adjustments:list=field(default_factory=list)
