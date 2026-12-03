
from cobot import VirtualCobot

cobot = VirtualCobot()

products = [
    {"result": "PASS", "defect": "None"},
    {"result": "FAIL", "defect": "Scratch"},
    {"result": "FAIL", "defect": "Crack"}
]

for number, product in enumerate(products, start=1):
    status = cobot.sort_product(product)

    print(f"\nProduct {number}")
    print("Destination:", status["destination"])
    print("Cobot position:", status["last_position"])

print("\n--- FINAL BIN COUNTS ---")
print("Good products:", cobot.good_bin)
print("Rejected products:", cobot.reject_bin)
print("Held for inspection:", cobot.held_products)
print("\nCOBOT TEST COMPLETED")
