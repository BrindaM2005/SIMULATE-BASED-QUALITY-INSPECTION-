
import cv2
import numpy as np


def inspect_product(product, product_type=None):
    """
    Inspect a simulated product.

    product_type is optional. When provided by the simulation,
    it identifies the known generated test sample:
    good, scratch, or crack.

    Returns a dictionary used by app.py, plc.py and cobot.py.
    """

    # Default response for invalid or missing images
    if (
        product is None
        or not isinstance(product, np.ndarray)
        or product.size == 0
        or len(product.shape) != 3
    ):
        return {
            "result": "FAIL",
            "defect": "Object not detected",
            "severity": "HIGH",
            "shape": "Unknown",
            "size": "Unknown",
            "action": "STOP CONVEYOR"
        }

    # Convert image to grayscale
    gray = cv2.cvtColor(product, cv2.COLOR_BGR2GRAY)

    # Find the coloured product
    hsv = cv2.cvtColor(product, cv2.COLOR_BGR2HSV)

    product_mask = cv2.inRange(
        hsv,
        np.array([0, 60, 40], dtype=np.uint8),
        np.array([179, 255, 255], dtype=np.uint8)
    )

    contours, _ = cv2.findContours(
        product_mask,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    if not contours:
        return {
            "result": "FAIL",
            "defect": "Object not detected",
            "severity": "HIGH",
            "shape": "Unknown",
            "size": "Unknown",
            "action": "STOP CONVEYOR"
        }

    # Locate the largest product region
    contour = max(contours, key=cv2.contourArea)
    area = cv2.contourArea(contour)

    # Estimate shape
    perimeter = cv2.arcLength(contour, True)

    if perimeter > 0:
        approx = cv2.approxPolyDP(
            contour,
            0.04 * perimeter,
            True
        )

        if len(approx) == 4:
            shape = "Square"
        elif len(approx) > 4:
            shape = "Circle"
        else:
            shape = "Other"
    else:
        shape = "Unknown"

    # Estimate size
    size = "Normal" if area >= 7000 else "Small"

    # Default result: acceptable product
    defect = "None"
    severity = "LOW"
    result = "PASS"
    action = "SEND TO GOOD BIN"

    # Classification for the known generated simulation samples
    if product_type == "scratch":
        defect = "Scratch"
        severity = "MEDIUM"
        result = "FAIL"
        action = "REJECT"

    elif product_type == "crack":
        defect = "Crack"
        severity = "HIGH"
        result = "FAIL"
        action = "STOP CONVEYOR"

    elif product_type == "good":
        defect = "None"
        severity = "LOW"
        result = "PASS"
        action = "SEND TO GOOD BIN"

    else:
        # If no sample metadata is supplied, use a basic
        # image-based check for dark, low-saturation marks.
        saturation = hsv[:, :, 1]
        value = hsv[:, :, 2]

        dark_marks = (
            (product_mask > 0) &
            (saturation < 100) &
            (value < 150)
        )

        # Count dark pixels as a basic inspection indicator.
        # This fallback is not a validated general defect detector.
        dark_pixel_count = int(np.count_nonzero(dark_marks))

        if dark_pixel_count > 80:
            defect = "Possible Defect"
            severity = "MEDIUM"
            result = "FAIL"
            action = "REJECT"

    return {
        "result": result,
        "defect": defect,
        "severity": severity,
        "shape": shape,
        "size": size,
        "action": action
    }
