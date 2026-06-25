
class CarrierDetector:
    @staticmethod
    def detect(text):
        u=text.upper()
        if "HEALTHPARTNERS" in u:
            return "healthpartners"
        if "DENTAQUEST" in u:
            return "dentaquest"
        if "DELTA DENTAL" in u:
            return "delta"
        raise ValueError("Unsupported carrier")
