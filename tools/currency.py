
def convert_currency(
    amount: float,
    from_currency: str,
    to_currency:str
    ):
    """
    This function takes an amount and rate and converts the currency. 
    """
    rates = {
        ("EUR", "USD"): 1.15,
        ("USD", "EUR"): 0.87,
        ("EUR", "GBP"): 0.86,
        ("GBP", "EUR"): 1.16,
        ("USD", "GBP"): 0.75
    }
    from_currency = from_currency.upper()
    to_currency = to_currency.upper()

    key = (from_currency, to_currency)
    print(f"currency key is: {key}")

    if from_currency == to_currency:
        rate =  1.0
    elif key in rates:
        rate = rates[key]
    else:
        return {
            "success": False,
            "message": "Currency pair not suppported."
        }    

    return {
        "success": True,
        "original_amount": amount,
        "from_currency": from_currency,
        "to_currency": to_currency,
        "exchange_rate": rate,
        "converted_amount": round(amount*rate, 2)
    }