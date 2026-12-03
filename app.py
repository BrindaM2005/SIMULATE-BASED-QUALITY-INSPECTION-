
from flask import Flask, jsonify, render_template_string, make_response
import csv
import io
import cv2
import numpy as np
from datetime import datetime

from vision import inspect_product
from plc import SimulatedPLC
from cobot import VirtualCobot
from database import (
    initialize_database,
    save_inspection,
    get_all_inspections,
    clear_inspections
)

app = Flask(__name__)

# ---------------- SIMULATION SETUP ----------------

PRODUCT_TYPES = [
    "good", "scratch", "good",
    "crack", "scratch", "good"
]

plc = SimulatedPLC()
cobot = VirtualCobot()

initialize_database()
history = get_all_inspections()
product_index = len(history)

# Restore the saved sorting counters
cobot.good_bin = sum(
    1 for item in history
    if item.get("destination") == "GOOD PRODUCTS BIN"
)

cobot.reject_bin = sum(
    1 for item in history
    if item.get("destination") == "REJECTED PRODUCTS BIN"
)

cobot.held_products = sum(
    1 for item in history
    if item.get("destination") == "HOLD FOR INSPECTION"
)


# ---------------- PRODUCT GENERATION ----------------

def create_product(product_type):
    """Create a simulated product image for inspection."""

    image = np.full((120, 120, 3), 255, dtype=np.uint8)

    # Draw the simulated product
    cv2.rectangle(
        image,
        (20, 20),
        (100, 100),
        (0, 200, 0),
        -1
    )

    # Add simulated defects
    if product_type == "scratch":
        cv2.line(
            image,
            (35, 40),
            (85, 75),
            (0, 0, 0),
            3
        )

    elif product_type == "crack":
        points = np.array([
            [45, 25],
            [55, 45],
            [43, 60],
            [65, 78],
            [60, 95]
        ], dtype=np.int32)

        cv2.polylines(
            image,
            [points],
            False,
            (0, 0, 0),
            3
        )

    return image


# ---------------- DASHBOARD DATA ----------------

def dashboard_data():
    passed = sum(
        1 for item in history
        if str(item.get("result", "")).upper() in ("PASS", "GOOD")
    )

    failed = len(history) - passed

    return {
        "total": len(history),
        "passed": passed,
        "failed": failed,
        "good_bin": getattr(cobot, "good_bin", 0),
        "reject_bin": getattr(cobot, "reject_bin", 0),
        "held": getattr(cobot, "held_products", 0),
        "conveyor": (
            "Running" if getattr(plc, "conveyor_running", False)
            else "Stopped"
        ),
        "history": list(reversed(history))
    }


# ---------------- MAIN DASHBOARD ----------------

PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<title>Cobot Quality Inspection Dashboard</title>

<style>
* {
    box-sizing: border-box;
}

body {
    margin: 0;
    font-family: Arial, sans-serif;
    background: #f2f5fa;
    color: #202b3c;
}

header {
    background: #142b4a;
    color: white;
    padding: 24px;
    text-align: center;
}

header h1 {
    margin: 0 0 8px;
    font-size: 27px;
}

header p {
    margin: 0;
    color: #d8e4f4;
}

.container {
    width: 94%;
    max-width: 1200px;
    margin: 25px auto;
}

.section-title {
    margin: 24px 0 14px;
}

.cards {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 15px;
}

.card {
    background: white;
    padding: 20px;
    border-radius: 12px;
    box-shadow: 0 3px 12px #172b4d12;
    border-top: 4px solid #3778d4;
}

.card h3 {
    font-size: 14px;
    color: #66758b;
    margin: 0 0 12px;
}

.value {
    font-size: 29px;
    font-weight: bold;
}

.green {
    color: #16834a;
}

.red {
    color: #d13e43;
}

.orange {
    color: #c77914;
}

.controls {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    margin: 22px 0;
}

button {
    border: none;
    padding: 12px 18px;
    border-radius: 7px;
    font-size: 14px;
    font-weight: bold;
    cursor: pointer;
}

.primary {
    background: #2563c9;
    color: white;
}

.secondary {
    background: #e1e9f5;
    color: #1c3558;
}

.download {
    background: #16834a;
    color: white;
}

button:hover {
    opacity: 0.88;
}

#message {
    background: white;
    border-radius: 8px;
    padding: 14px;
    margin-bottom: 20px;
    color: #334a68;
}

.table-wrap {
    overflow-x: auto;
    background: white;
    border-radius: 10px;
    box-shadow: 0 3px 12px #172b4d12;
}

table {
    width: 100%;
    border-collapse: collapse;
    min-width: 850px;
}

th, td {
    padding: 13px;
    text-align: left;
    border-bottom: 1px solid #e8edf4;
    font-size: 13px;
}

th {
    background: #e8eef8;
    color: #263b59;
}

.badge {
    display: inline-block;
    padding: 5px 9px;
    border-radius: 20px;
    font-weight: bold;
    font-size: 12px;
}

.pass {
    color: #14743e;
    background: #dff5e7;
}

.fail {
    color: #b52b35;
    background: #ffe4e5;
}

footer {
    text-align: center;
    padding: 25px;
    color: #728097;
    font-size: 13px;
}

@media (max-width: 600px) {
    header h1 {
        font-size: 21px;
    }

    .container {
        width: 92%;
    }
}
</style>
</head>

<body>

<header>
    <h1>Collaborative Cobot Work Cell</h1>
    <p>PLC Simulation and Computer Vision Quality Inspection</p>
</header>

<div class="container">

    <h2 class="section-title">Inspection Dashboard</h2>

    <div class="cards">
        <div class="card">
            <h3>Total Inspected</h3>
            <div class="value" id="total">0</div>
        </div>

        <div class="card">
            <h3>Passed Products</h3>
            <div class="value green" id="passed">0</div>
        </div>

        <div class="card">
            <h3>Failed Products</h3>
            <div class="value red" id="failed">0</div>
        </div>

        <div class="card">
            <h3>Good Bin</h3>
            <div class="value green" id="good_bin">0</div>
        </div>

        <div class="card">
            <h3>Reject Bin</h3>
            <div class="value red" id="reject_bin">0</div>
        </div>

        <div class="card">
            <h3>Held Products</h3>
            <div class="value orange" id="held">0</div>
        </div>
    </div>

    <h2 class="section-title">Simulation Controls</h2>

    <div class="controls">
        <button class="primary" id="inspectButton"
                onclick="inspectNext()">
            Inspect Next Product
        </button>

        <button class="secondary" onclick="resetSimulation()">
            Reset Simulation
        </button>

        <button class="download" onclick="downloadReport()">
            Download CSV Report
        </button>
    </div>

    <div id="message">
        Ready to start the simulated inspection.
    </div>

    <div class="card">
        <h3>Conveyor Status</h3>
        <div class="value" id="conveyor">Running</div>
    </div>

    <h2 class="section-title">Inspection History</h2>

    <div class="table-wrap">
        <table>
            <thead>
                <tr>
                    <th>ID</th>
                    <th>Sample</th>
                    <th>Shape</th>
                    <th>Size</th>
                    <th>Defect</th>
                    <th>Severity</th>
                    <th>Result</th>
                    <th>PLC Action</th>
                    <th>Cobot Destination</th>
                    <th>Time</th>
                </tr>
            </thead>

            <tbody id="history">
                <tr>
                    <td colspan="10">No products inspected yet.</td>
                </tr>
            </tbody>
        </table>
    </div>

</div>

<footer>
    Software Simulation Project | Computer Vision + PLC Logic + Virtual Cobot
</footer>

<script>
async function refreshDashboard() {
    try {
        const response = await fetch("/api/status");
        const data = await response.json();

        ["total", "passed", "failed", "good_bin",
         "reject_bin", "held", "conveyor"].forEach(key => {
            document.getElementById(key).textContent = data[key];
        });

        const body = document.getElementById("history");

        if (!data.history.length) {
            body.innerHTML =
                '<tr><td colspan="10">No products inspected yet.</td></tr>';
        } else {
            body.innerHTML = data.history.map(item => {
                const result = String(item.result || "").toUpperCase();
                const resultClass =
                    (result === "PASS" || result === "GOOD")
                    ? "pass" : "fail";

                return `
                    <tr>
                        <td>${item.id ?? ""}</td>
                        <td>${item.sample ?? ""}</td>
                        <td>${item.shape ?? ""}</td>
                        <td>${item.size ?? ""}</td>
                        <td>${item.defect ?? ""}</td>
                        <td>${item.severity ?? ""}</td>
                        <td><span class="badge ${resultClass}">
                            ${result}
                        </span></td>
                        <td>${item.action ?? ""}</td>
                        <td>${item.destination ?? ""}</td>
                        <td>${item.time ?? ""}</td>
                    </tr>`;
            }).join("");
        }

        const button = document.getElementById("inspectButton");
        button.disabled = data.total >= 6;
        button.style.opacity = data.total >= 6 ? "0.5" : "1";
        button.textContent = data.total >= 6
            ? "Batch Completed" : "Inspect Next Product";

        if (data.total >= 6) {
            document.getElementById("message").textContent =
                "All six simulated products have been processed.";
        }
    } catch (error) {
        document.getElementById("message").textContent =
            "Could not load dashboard data. Check whether Flask is running.";
    }
}

async function inspectNext() {
    const button = document.getElementById("inspectButton");
    button.disabled = true;

    try {
        const response = await fetch("/api/run", { method: "POST" });
        const data = await response.json();

        document.getElementById("message").textContent = data.message;
        await refreshDashboard();
    } catch (error) {
        document.getElementById("message").textContent =
            "Inspection failed. Check the VS Code terminal for errors.";
    } finally {
        button.disabled = false;
        await refreshDashboard();
    }
}

async function resetSimulation() {
    try {
        const response = await fetch("/api/reset", { method: "POST" });
        const data = await response.json();

        document.getElementById("message").textContent = data.message;
        await refreshDashboard();
    } catch (error) {
        document.getElementById("message").textContent =
            "Reset failed. Check the VS Code terminal.";
    }
}

async function downloadReport() {
    try {
        const response = await fetch("/api/report");

        if (!response.ok) {
            throw new Error("Report download failed");
        }

        const blob = await response.blob();
        const url = URL.createObjectURL(blob);
        const link = document.createElement("a");

        link.href = url;
        link.download = "cobot_inspection_report.csv";
        link.click();

        URL.revokeObjectURL(url);
        document.getElementById("message").textContent =
            "CSV report downloaded.";
    } catch (error) {
        document.getElementById("message").textContent =
            "Could not download the report.";
    }
}

refreshDashboard();
</script>

</body>
</html>
"""


@app.route("/")
def home():
    return render_template_string(PAGE)


# ---------------- DASHBOARD STATUS API ----------------

@app.route("/api/status")
def api_status():
    return jsonify(dashboard_data())


# ---------------- INSPECT NEXT PRODUCT ----------------

@app.route("/api/run", methods=["POST"])
def run_inspection():
    global product_index

    if product_index >= len(PRODUCT_TYPES):
        return jsonify({
            "message": "All six products have been processed."
        })

    product_type = PRODUCT_TYPES[product_index]
    image = create_product(product_type)

    # Computer vision inspects the simulated product.
    vision = inspect_product(image, product_type)

    # PLC logic processes the inspection result.
    plc_status = plc.process_inspection(vision)

    # Virtual cobot sorts the product.
    cobot_status = cobot.sort_product(vision)

    record = {
        "id": product_index + 1,
        "sample": product_type,
        "shape": vision.get("shape", "Rectangle"),
        "size": vision.get("size", "120 x 120"),
        "defect": vision.get("defect", "None"),
        "severity": vision.get("severity", "Low"),
        "result": vision.get("result", "FAIL"),
        "action": plc_status.get("last_action", "Processed"),
        "destination": cobot_status.get("destination", "Unknown"),
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    history.append(record)
    save_inspection(record)
    product_index += 1

    # Resume the conveyor for the next product.
    if product_index < len(PRODUCT_TYPES):
        plc.resume_conveyor()

    return jsonify({
        "message": (
            f"Product {record['id']} inspected: "
            f"{record['result']} | "
            f"Destination: {record['destination']}"
        ),
        "record": record
    })


# ---------------- RESET SIMULATION ----------------


@app.route("/api/reset", methods=["POST"])
def reset_simulation():
    global plc, cobot, history, product_index

    plc = SimulatedPLC()
    cobot = VirtualCobot()
    history = []
    clear_inspections()
    product_index = 0

    return jsonify({
        "message": "Simulation reset. Ready to inspect six products."
    })
    


# ---------------- DOWNLOAD CSV REPORT ----------------

@app.route("/api/report")
def download_report():
    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "Product ID",
        "Sample Type",
        "Shape",
        "Size",
        "Defect",
        "Severity",
        "Result",
        "PLC Action",
        "Cobot Destination",
        "Inspection Time"
    ])

    for item in history:
        writer.writerow([
            item.get("id", ""),
            item.get("sample", ""),
            item.get("shape", ""),
            item.get("size", ""),
            item.get("defect", ""),
            item.get("severity", ""),
            item.get("result", ""),
            item.get("action", ""),
            item.get("destination", ""),
            item.get("time", "")
        ])

    response = make_response("\ufeff" + output.getvalue())
    response.headers["Content-Type"] = "text/csv; charset=utf-8"
    response.headers["Content-Disposition"] = (
        "attachment; filename=cobot_inspection_report.csv"
    )

    return response


# ---------------- START APPLICATION ----------------

if __name__ == "__main__":
    print("Starting Cobot Quality Inspection Dashboard...")
    print("Open http://127.0.0.1:5000 in your browser.")
    app.run(debug=False, port=5000)
