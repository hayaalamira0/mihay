OFFERS = {
    "Galaxy S24": 20, "iPhone 15": 10, "Pixel 8": 25, "Xiaomi 14": 15,
    "MacBook Air M3": 8, "XPS 13 9310": 18, "Legion 5": 15,
    "WH-1000XM5": 20, "AirPods Pro 2": 12, "QuietComfort 45": 25,
    "Apple Watch Series 10": 10, "Galaxy Watch7": 20, "GTR 4": 25,
    "iPad Air": 12, "Galaxy Tab S9": 15,
    "GaN Pro 65W": 30, "543 USB-C Cable": 25,
    "Alpha 7 IV": 8, "UltraGear 27GP850": 20, "MX Master 3S": 18,
}


def percent(p):
    return OFFERS.get(p.name, 0)


def sale_price(p):
    pct = percent(p)
    return round(p.price * (100 - pct) / 100) if pct else None