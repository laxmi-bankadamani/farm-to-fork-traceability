import pdfplumber
import pandas as pd
import re

PDF_PATH = "data/Compendium_MRL.pdf"

rows = []
current_pesticide = ""

with pdfplumber.open(PDF_PATH) as pdf:
    # Pesticide MRL table is pages 16-39 only
    for page_num in range(15, 39):  # 0-indexed
        page = pdf.pages[page_num]
        tables = page.extract_tables()

        for table in tables:
            for row in table:
                if not row or len(row) < 4:
                    continue

                col0 = str(row[0] or "").strip()  # S.No
                col1 = str(row[1] or "").strip()  # Pesticide name
                col2 = str(row[2] or "").strip()  # Crop
                col3 = str(row[3] or "").strip()  # MRL value

                # Skip header rows
                if "insecticide" in col1.lower() or "name" in col1.lower() or "maximum" in col3.lower():
                    continue

                # Update current pesticide when col1 has a new name
                if col1 and col1 not in ["", "None", "(a)", "(b)", "(c)"]:
                    current_pesticide = col1.replace("\n", " ").strip()

                # Clean crop name
                crop = col2.replace("\n", " ").strip()
                if not crop or crop in ["", "None"]:
                    continue

                # Extract numeric MRL (skip asterisk, $, text-only values)
                mrl_match = re.search(r"(\d+\.?\d*)", col3)
                if not mrl_match:
                    continue
                mrl_value = float(mrl_match.group(1))

                if current_pesticide and crop:
                    rows.append({
                        "pesticide_name": current_pesticide,
                        "crop": crop,
                        "max_residue_limit_ppm": mrl_value,
                        "unit": "ppm",
                        "fssai_schedule": "Schedule I",
                        "notes": ""
                    })

df = pd.DataFrame(rows)
df.drop_duplicates(subset=["pesticide_name", "crop"], inplace=True)

# Normalize key crop names to match app presets
crop_map = {
    "tomato": "Tomato",
    "rice": "Rice",
    "leafy vegetables (including brassica leafy vegetables but excluding spinach)": "Leafy Greens",
    "leafy vegetables": "Leafy Greens",
    "okra and leafy vegetables": "Leafy Greens",
    "brassica vegetables excluding kale": "Leafy Greens",
    "brassica vegetables": "Leafy Greens",
    "other vegetables": "Other Vegetables",
    "vegetables": "Vegetables",
    "food grains": "Food Grains",
}
df["crop"] = df["crop"].apply(lambda x: crop_map.get(str(x).strip().lower(), x))
df.to_csv("data/fssai_mrl.csv", index=False)
print(f"\nSaved {len(df)} rows to data/fssai_mrl.csv")
print("\nCrop names found:")
print(df["crop"].value_counts().to_string())
print("\nSample rows:")
print(df[df["crop"].isin(["Tomato", "Rice", "Leafy Greens"])].to_string())