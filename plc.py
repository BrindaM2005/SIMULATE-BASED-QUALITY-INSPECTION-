
class SimulatedPLC:
    def __init__(self):
        self.conveyor_running = True
        self.total_products = 0
        self.pass_count = 0
        self.reject_count = 0
        self.stop_count = 0
        self.last_action = "SYSTEM READY"

    def process_inspection(self, result_data):
        self.total_products += 1

        result = result_data.get("result", "FAIL")
        defect = result_data.get("defect", "Unknown")

        # A cracked product triggers a conveyor stop
        if defect == "Crack" or result == "FAIL" and defect == "Object not detected":
            self.conveyor_running = False
            self.stop_count += 1
            self.last_action = "STOP CONVEYOR"

        elif result == "PASS":
            self.pass_count += 1
            self.conveyor_running = True
            self.last_action = "SEND TO GOOD BIN"

        else:
            self.reject_count += 1
            self.conveyor_running = True
            self.last_action = "REJECT PRODUCT"

        return {
            "conveyor_running": self.conveyor_running,
            "total_products": self.total_products,
            "pass_count": self.pass_count,
            "reject_count": self.reject_count,
            "stop_count": self.stop_count,
            "last_action": self.last_action
        }

    def resume_conveyor(self):
        self.conveyor_running = True
        self.last_action = "CONVEYOR RESUMED"
