
def convert_currency(amount: float, rate: float):
    """
    This function takes an amount and rate and converts the currency. 
    """
    return {
        "original_amount": amount,
        "converted_amount": amount*rate
    }