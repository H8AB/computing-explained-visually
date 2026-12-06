def shipping_for(subtotal):
    if subtotal >= 3000:
        return 0
    return 500


prices = [1200, 800]  # Integer subunits: 100 subunits per main currency unit.
subtotal = 0
for price in prices:
    subtotal = subtotal + price
total = subtotal + shipping_for(subtotal)
print(total)
