import argparse
import csv
import json
import os
import uuid
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def build_multipart_form(file_path, field_name="image"):
    boundary = f"----Boundary{uuid.uuid4().hex}"
    file_name = os.path.basename(file_path)

    with open(file_path, "rb") as f:
        file_bytes = f.read()

    preamble = (
        f"--{boundary}\r\n"
        f"Content-Disposition: form-data; name=\"{field_name}\"; filename=\"{file_name}\"\r\n"
        "Content-Type: image/png\r\n\r\n"
    ).encode("utf-8")

    closing = f"\r\n--{boundary}--\r\n".encode("utf-8")
    body = preamble + file_bytes + closing
    content_type = f"multipart/form-data; boundary={boundary}"
    return body, content_type


def post_image(api_url, file_path):
    body, content_type = build_multipart_form(file_path)
    req = Request(api_url, data=body, method="POST")
    req.add_header("Content-Type", content_type)

    with urlopen(req, timeout=20) as response:
        payload = response.read().decode("utf-8")
        return json.loads(payload)


def normalize_label(label):
    value = str(label).strip().lower()
    if value in {"fire", "1", "yes", "true"}:
        return "Fire"
    return "No Fire"


def evaluate(manifest_path, images_dir, api_url, out_csv):
    rows = []
    with open(manifest_path, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)

    if not rows:
        raise ValueError("Manifest is empty.")

    y_true = []
    y_pred = []
    details = []

    for row in rows:
        file_name = row["filename"].strip()
        expected = normalize_label(row["expected_label"])
        file_path = os.path.join(images_dir, file_name)

        if not os.path.exists(file_path):
            details.append(
                {
                    "filename": file_name,
                    "expected": expected,
                    "predicted": "MISSING",
                    "confidence": "",
                    "correct": "",
                    "error": "Image file not found",
                }
            )
            continue

        try:
            result = post_image(api_url, file_path)
            predicted = normalize_label(result.get("label", "No Fire"))
            confidence = float(result.get("confidence", 0.0))
            correct = expected == predicted

            y_true.append(expected)
            y_pred.append(predicted)

            details.append(
                {
                    "filename": file_name,
                    "expected": expected,
                    "predicted": predicted,
                    "confidence": f"{confidence:.4f}",
                    "correct": str(correct),
                    "error": "",
                }
            )
        except HTTPError as exc:
            details.append(
                {
                    "filename": file_name,
                    "expected": expected,
                    "predicted": "ERROR",
                    "confidence": "",
                    "correct": "",
                    "error": f"HTTP {exc.code}",
                }
            )
        except URLError as exc:
            details.append(
                {
                    "filename": file_name,
                    "expected": expected,
                    "predicted": "ERROR",
                    "confidence": "",
                    "correct": "",
                    "error": f"Connection error: {exc.reason}",
                }
            )
        except Exception as exc:
            details.append(
                {
                    "filename": file_name,
                    "expected": expected,
                    "predicted": "ERROR",
                    "confidence": "",
                    "correct": "",
                    "error": str(exc),
                }
            )

    tp = sum(1 for t, p in zip(y_true, y_pred) if t == "Fire" and p == "Fire")
    tn = sum(1 for t, p in zip(y_true, y_pred) if t == "No Fire" and p == "No Fire")
    fp = sum(1 for t, p in zip(y_true, y_pred) if t == "No Fire" and p == "Fire")
    fn = sum(1 for t, p in zip(y_true, y_pred) if t == "Fire" and p == "No Fire")

    total = len(y_true)
    accuracy = (tp + tn) / total if total else 0.0
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0

    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["filename", "expected", "predicted", "confidence", "correct", "error"],
        )
        writer.writeheader()
        writer.writerows(details)

    print("=== Image Classifier Evaluation ===")
    print(f"API URL: {api_url}")
    print(f"Manifest rows: {len(rows)}")
    print(f"Evaluated rows: {total}")
    print(f"Accuracy:  {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall:    {recall:.4f}")
    print(f"F1 Score:  {f1:.4f}")
    print("Confusion Matrix (Actual x Predicted)")
    print(f"  Fire -> Fire: {tp}")
    print(f"  Fire -> No Fire: {fn}")
    print(f"  No Fire -> Fire: {fp}")
    print(f"  No Fire -> No Fire: {tn}")
    print(f"Saved detailed results to: {out_csv}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Evaluate image fire detection API using a manifest CSV."
    )
    parser.add_argument(
        "--manifest",
        default="../test_uploads/more_samples_manifest.csv",
        help="Path to manifest CSV with filename, expected_label columns.",
    )
    parser.add_argument(
        "--images-dir",
        default="../test_uploads/more_samples",
        help="Path to directory containing the sample images.",
    )
    parser.add_argument(
        "--api-url",
        default="http://127.0.0.1:5000/api/predict-image",
        help="Predict image endpoint URL.",
    )
    parser.add_argument(
        "--out-csv",
        default="../test_uploads/evaluation_results.csv",
        help="Output CSV path for per-file prediction results.",
    )

    args = parser.parse_args()
    evaluate(args.manifest, args.images_dir, args.api_url, args.out_csv)
