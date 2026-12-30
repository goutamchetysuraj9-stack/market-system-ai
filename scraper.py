import csv
import json
import datetime
import sys

DISTRICTS = {
    "Baksa", "Barpeta", "Biswanath", "Bongaigaon", "Cachar", "Charaideo", "Chirang",
    "Darrang", "Dhemaji", "Dhubri", "Dibrugarh", "Dima Hasao", "Goalpara", "Golaghat",
    "Hailakandi", "Hojai", "Jorhat", "Kamrup", "Kamrup Metro", "Karbi Anglong", "Sribhumi",
    "Kokrajhar", "Lakhimpur", "Majuli", "Morigaon", "Nagaon", "Nalbari", "Sivasagar",
    "Sonitpur", "South Salmara-Mankachar", "Tamulpur", "Tinsukia", "Udalguri",
    "West Karbi Anglong", "Bajali"
}
ALIASES = {
    "Karimganj": "Sribhumi",
    "Kamrup Metropolitan": "Kamrup Metro",
    "Kamrup Rural": "Kamrup",
}
REQUIRED = ["title", "district", "department", "ref", "closing_date", "link"]
CSV_FILE = "tenders_manual.csv"
OUT_FILE = "tenders.json"


def main():
    today = datetime.date.today()
    tenders, errors = [], []

    try:
        f = open(CSV_FILE, newline="", encoding="utf-8")
    except FileNotFoundError:
        print(f"ERROR: '{CSV_FILE}' nahi mili. Isi folder mein banayein.")
        sys.exit(1)

    with f:
        for line_no, row in enumerate(csv.DictReader(f), start=2):
            row = {k: (v or "").strip() for k, v in row.items()}
            missing = [k for k in REQUIRED if not row.get(k)]
            if missing:
                errors.append(f"Line {line_no}: missing {missing}")
                continue

            district = ALIASES.get(row["district"], row["district"])
            if district not in DISTRICTS:
                errors.append(f"Line {line_no}: unknown district '{row['district']}'")
                continue

            if not row["link"].startswith("https://"):
                errors.append(f"Line {line_no}: link https:// se shuru hona chahiye")
                continue

            try:
                closing = datetime.date.fromisoformat(row["closing_date"])
            except ValueError:
                errors.append(f"Line {line_no}: closing_date YYYY-MM-DD format mein dein")
                continue

            if closing < today:
                continue  # Band ho chuke tender skip

            tenders.append({
                "title": row["title"],
                "location": f"{district}, Assam",
                "district": district,
                "department": row["department"],
                "ref": row["ref"],
                "closingDate": closing.strftime("%b %d, %Y"),
                "link": row["link"],
            })

    with open(OUT_FILE, "w", encoding="utf-8") as out:
        json.dump(tenders, out, ensure_ascii=False, indent=2)

    print(f"{len(tenders)} active tenders likhe gaye.")
    for e in errors:
        print("WARNING:", e)


if __name__ == "__main__":
    main()
