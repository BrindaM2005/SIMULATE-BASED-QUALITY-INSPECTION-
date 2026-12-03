import cv2
import numpy as np
from vision import inspect_product


WIDTH = 1000
HEIGHT = 600


# -------------------------------------------------
# Create different products
# -------------------------------------------------

def create_product(product_type):

    product = np.ones(
        (120, 120, 3),
        dtype=np.uint8
    ) * 255

    # GOOD PRODUCT
    if product_type == "good":

        cv2.rectangle(
            product,
            (10, 10),
            (110, 110),
            (0, 255, 0),
            -1
        )

    # SCRATCHED PRODUCT
    elif product_type == "scratch":

        cv2.rectangle(
            product,
            (10, 10),
            (110, 110),
            (0, 255, 255),
            -1
        )

        # Scratch mark
        cv2.line(
            product,
            (30, 40),
            (90, 80),
            (40, 40, 40),
            5
        )

    # CRACKED PRODUCT
    elif product_type == "crack":

        cv2.rectangle(
            product,
            (10, 10),
            (110, 110),
            (0, 0, 255),
            -1
        )

        # Crack pattern
        cv2.line(
            product,
            (55, 20),
            (45, 45),
            (65, 65),
            5
        )

        cv2.line(
            product,
            (65, 65),
            (45, 90),
            (70, 105),
            5
        )

    return product


# -------------------------------------------------
# Product list
# -------------------------------------------------

products = [
    "good",
    "scratch",
    "good",
    "crack",
    "good",
    "scratch"
]


product_number = 0

for product_type in products:

    product_number += 1

    x = 50

    inspected = False
    result_data = None

    while x < 780:

        # Background
        frame = np.ones(
            (HEIGHT, WIDTH, 3),
            dtype=np.uint8
        ) * 220

        # -------------------------------------------------
        # Conveyor
        # -------------------------------------------------

        cv2.rectangle(
            frame,
            (0, 180),
            (1000, 400),
            (65, 65, 65),
            -1
        )

        # Conveyor lines
        for i in range(0, 1000, 70):

            cv2.line(
                frame,
                (i, 180),
                (i, 400),
                (110, 110, 110),
                2
            )

        # -------------------------------------------------
        # Camera zone
        # -------------------------------------------------

        cv2.rectangle(
            frame,
            (600, 160),
            (800, 420),
            (255, 0, 0),
            3
        )

        cv2.putText(
            frame,
            "CAMERA INSPECTION",
            (570, 145),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 0, 0),
            2
        )

        # -------------------------------------------------
        # Create product
        # -------------------------------------------------

        product = create_product(product_type)

        # Put product on conveyor
        frame[
            230:350,
            x:x + 120
        ] = product

        # -------------------------------------------------
        # Inspection
        # -------------------------------------------------

        if 600 <= x <= 650 and not inspected:

            result_data = inspect_product(product)

            inspected = True

            print("\n================================")
            print("PRODUCT", product_number)
            print("================================")
            print("Type       :", product_type)
            print("Shape      :", result_data["shape"])
            print("Size       :", result_data["size"])
            print("Defect     :", result_data["defect"])
            print("Severity   :", result_data["severity"])
            print("Result     :", result_data["result"])
            print("Action     :", result_data["action"])

        # -------------------------------------------------
        # Display inspection result
        # -------------------------------------------------

        if inspected:

            if result_data["result"] == "PASS":
                result_color = (0, 180, 0)
            else:
                result_color = (0, 0, 255)

            cv2.putText(
                frame,
                "RESULT: " + result_data["result"],
                (30, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                result_color,
                3
            )

            cv2.putText(
                frame,
                "Defect: " + result_data["defect"],
                (30, 90),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (30, 30, 30),
                2
            )

            cv2.putText(
                frame,
                "Severity: " + result_data["severity"],
                (30, 120),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (30, 30, 30),
                2
            )

            cv2.putText(
                frame,
                "Action: " + result_data["action"],
                (30, 150),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (30, 30, 30),
                2
            )

        # -------------------------------------------------
        # System status
        # -------------------------------------------------

        cv2.putText(
            frame,
            "Conveyor: RUNNING",
            (30, 500),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (20, 20, 20),
            2
        )

        cv2.putText(
            frame,
            "Camera: ACTIVE",
            (30, 530),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (20, 20, 20),
            2
        )

        cv2.putText(
            frame,
            "Product: P" + str(product_number),
            (800, 500),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (20, 20, 20),
            2
        )

        # Show window
        cv2.imshow(
            "Simulation-Based Cobot Quality Inspection",
            frame
        )

        # Move product
        x += 5

        # ESC to stop
        if cv2.waitKey(30) & 0xFF == 27:
            break

    # Pause after each product
    cv2.waitKey(700)

cv2.destroyAllWindows()

print("\n================================")
print("SIMULATION COMPLETED")
print("================================")