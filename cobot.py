
class VirtualCobot:
    def __init__(self):
        self.good_bin = 0
        self.reject_bin = 0
        self.held_products = 0
        self.last_position = "HOME"

    def sort_product(self, result_data):
        result = result_data.get("result", "FAIL")
        defect = result_data.get("defect", "Unknown")

        if defect == "Crack" or defect == "Object not detected":
            self.held_products += 1
            self.last_position = "INSPECTION"
            destination = "HOLD FOR INSPECTION"
        elif result == "PASS":
            self.good_bin += 1
            self.last_position = "GOOD BIN"
            destination = "GOOD PRODUCTS BIN"
        else:
            self.reject_bin += 1
            self.last_position = "REJECT BIN"
            destination = "REJECTED PRODUCTS BIN"

        return {
            "destination": destination,
            "good_bin": self.good_bin,
            "reject_bin": self.reject_bin,
            "held_products": self.held_products,
            "last_position": self.last_position
        }
