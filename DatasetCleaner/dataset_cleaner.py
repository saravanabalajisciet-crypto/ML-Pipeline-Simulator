import csv
import json
import logging


# ======================================
# LOGGING CONFIGURATION
# ======================================
logging.basicConfig(
    filename="pipeline.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# ======================================
# VALIDATION FUNCTIONS
# ======================================

def parse_int(value, field_name):
    try:
        num = int(value)
        if field_name == "id" and num <= 0:
            raise ValueError("ID must be greater than 0")
        if field_name == "age" and not (0 <= num <= 120):
            raise ValueError("Age must be between 0 and 120")
        return num
    except:
        raise ValueError(f"Invalid integer for {field_name}")


def parse_float(value, field_name):
    try:
        num = float(value)
        if num < 0:
            raise ValueError(f"{field_name} must be >= 0")
        return num
    except:
        raise ValueError(f"Invalid float for {field_name}")


def parse_label(value):
    value = value.strip().lower()
    if value not in ["yes", "no"]:
        raise ValueError("Label must be 'yes' or 'no'")
    return value


# ======================================
# ROW VALIDATION
# ======================================

def validate_row(row):
    return {
        "id": parse_int(row["id"], "id"),
        "age": parse_int(row["age"], "age"),
        "salary": parse_float(row["salary"], "salary"),
        "label": parse_label(row["label"])
    }


# ======================================
# PIPELINE FUNCTION
# ======================================

def run_pipeline(input_file):
    clean_rows = []
    error_rows = []
    total_rows = 0

    logging.info("Pipeline started.")

    with open(input_file, "r") as file:
        reader = csv.DictReader(file)

        for row in reader:
            total_rows += 1

            try:
                cleaned = validate_row(row)
                clean_rows.append(cleaned)
                logging.info(f"Row {total_rows} validated successfully.")
            except ValueError as e:
                error_info = {
                    "row_number": total_rows,
                    "error": str(e),
                    "raw_data": row
                }
                error_rows.append(error_info)
                logging.error(f"Row {total_rows} failed validation: {e}")

    # ======================================
    # WRITE CLEAN.JSONL
    # ======================================
    with open("clean.jsonl", "w") as file:
        for row in clean_rows:
            file.write(json.dumps(row) + "\n")

    # ======================================
    # WRITE ERRORS.JSONL
    # ======================================
    with open("errors.jsonl", "w") as file:
        for row in error_rows:
            file.write(json.dumps(row) + "\n")

    # ======================================
    # GENERATE REPORT
    # ======================================
    valid_rows = len(clean_rows)
    invalid_rows = len(error_rows)

    report = {
        "total_rows": total_rows,
        "valid_rows": valid_rows,
        "invalid_rows": invalid_rows,
        "success_rate_percent": round((valid_rows / total_rows) * 100, 2) if total_rows else 0
    }

    with open("report.json", "w") as file:
        json.dump(report, file, indent=4)

    logging.info("Pipeline completed successfully.")
    logging.info(f"Report generated: {report}")

    print("Pipeline completed successfully!")
    print("Generated files:")
    print("- clean.jsonl")
    print("- errors.jsonl")
    print("- report.json")
    print("- pipeline.log")


# ======================================
# MAIN
# ======================================

if __name__ == "__main__":
    run_pipeline("raw.csv")
