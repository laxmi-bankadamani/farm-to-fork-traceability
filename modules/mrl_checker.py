import pandas as pd
from dataclasses import dataclass
from typing import List, Optional

@dataclass
class ComplianceResult:
    pesticide: str
    crop: str
    applied_dose_ppm: float
    mrl_limit_ppm: Optional[float]
    status: str
    fssai_schedule: str
    notes: str

def load_mrl_database(path: str = "data/fssai_mrl.csv") -> pd.DataFrame:
    df = pd.read_csv(path)
    df.columns = df.columns.str.strip().str.lower()
    df["pesticide_name"] = df["pesticide_name"].str.strip().str.lower()
    df["crop"] = df["crop"].str.strip().str.lower()
    return df

def check_compliance(crop: str, pesticides_used: List[dict], db: pd.DataFrame) -> List[ComplianceResult]:
    results = []
    crop_lower = crop.strip().lower()

    for pest in pesticides_used:
        name = pest["name"].strip().lower()
        dose = float(pest.get("dose_ppm", 0))
        row = db[(db["pesticide_name"] == name) & (db["crop"] == crop_lower)]

        if row.empty:
            results.append(ComplianceResult(
                pesticide=pest["name"], crop=crop,
                applied_dose_ppm=dose, mrl_limit_ppm=None,
                status="NOT_FOUND", fssai_schedule="Unknown",
                notes="Not listed in FSSAI MRL database for this crop"
            ))
        else:
            mrl = float(row.iloc[0]["max_residue_limit_ppm"])
            status = "PASS" if dose <= mrl else "FAIL"
            results.append(ComplianceResult(
                pesticide=pest["name"], crop=crop,
                applied_dose_ppm=dose, mrl_limit_ppm=mrl,
                status=status,
                fssai_schedule=row.iloc[0].get("fssai_schedule", "N/A"),
                notes=row.iloc[0].get("notes", "")
            ))
    return results

def get_compliance_summary(results: List[ComplianceResult]) -> dict:
    return {
        "total": len(results),
        "passed": sum(1 for r in results if r.status == "PASS"),
        "failed": sum(1 for r in results if r.status == "FAIL"),
        "not_found": sum(1 for r in results if r.status == "NOT_FOUND"),
        "overall_status": "COMPLIANT" if all(r.status == "PASS" for r in results) else "NON-COMPLIANT"
    }