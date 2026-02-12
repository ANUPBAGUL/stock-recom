from common.exceptions import ValidationError

def validate_symbol(symbol: str) -> bool:
    if not symbol or not isinstance(symbol, str):
        raise ValidationError("Symbol must be non-empty string")
    if len(symbol) > 10:
        raise ValidationError("Symbol too long")
    return True

def validate_price(price: float) -> bool:
    if price <= 0:
        raise ValidationError("Price must be positive")
    if price > 1000000:
        raise ValidationError("Price unreasonably high")
    return True

def validate_volume(volume: int) -> bool:
    if volume < 0:
        raise ValidationError("Volume cannot be negative")
    return True

def validate_confidence(confidence: float) -> bool:
    if not (0.0 <= confidence <= 1.0):
        raise ValidationError("Confidence must be between 0 and 1")
    return True

def validate_ohlc(open_: float, high: float, low: float, close: float) -> bool:
    if high < low:
        raise ValidationError("High must be >= Low")
    if not (low <= close <= high):
        raise ValidationError("Close must be between Low and High")
    return True
