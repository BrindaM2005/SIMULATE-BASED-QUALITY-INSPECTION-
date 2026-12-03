
from plc import SimulatedPLC

plc = SimulatedPLC()

test_products = [
    {"result": "PASS", "defect": "None"},
    {"result": "FAIL", "defect": "Scratch"},
    {"result": "FAIL", "defect": "Crack"}
]

for number, result in enumerate(test_products, start=1):
    status = plc.process_inspection(result)

    print(f"\nProduct {number}")
    print("Action:", status["last_action"])
    print("Conveyor running:", status["conveyor_running"])
    print("Total:", status["total_products"])
    print("Passed:", status["pass_count"])
    print("Rejected:", status["reject_count"])
    print("Stops:", status["stop_count"])

    # Simulate an operator checking the cracked product
    if result["defect"] == "Crack":
        plc.resume_conveyor()
        print("Operator action:", plc.last_action)

print("\nPLC TEST COMPLETED")
