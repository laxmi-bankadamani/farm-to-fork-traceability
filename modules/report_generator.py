from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def generate_report(farm_data: dict, compliance_results: list, summary: dict) -> str:
    compliance_text = "\n".join([
        f"  - {r.pesticide}: Applied {r.applied_dose_ppm} ppm | "
        f"MRL Limit: {r.mrl_limit_ppm} ppm | Status: {r.status}"
        for r in compliance_results
    ])

    prompt = f"""You are a certified agricultural compliance officer in India.
Generate a formal Farm-to-Fork Traceability Report.

FARM DETAILS:
- Farmer: {farm_data['farmer_name']} | Location: {farm_data['location']}
- Crop: {farm_data['crop']} | Area: {farm_data['area_acres']} acres
- Sowing: {farm_data['sowing_date']} | Harvest: {farm_data['harvest_date']}
- Water Source: {farm_data['water_source']} | Soil: {farm_data['soil_type']}
- Fertilisers: {farm_data['fertilisers']}

FSSAI MRL COMPLIANCE:
{compliance_text}
Overall: {summary['overall_status']} | Passed: {summary['passed']}/{summary['total']} | Failed: {summary['failed']}

Write the report with these sections:
1. EXECUTIVE SUMMARY
2. FARM & CULTIVATION PROFILE
3. INPUT USAGE ANALYSIS
4. PESTICIDE RESIDUE COMPLIANCE ASSESSMENT (reference FSSAI FSS Regulations 2011)
5. FOOD SAFETY RISK RATING (LOW/MEDIUM/HIGH with justification)
6. RECOMMENDATIONS (3-5 actionable points)
7. CERTIFICATION STATEMENT

Use formal language. Plain paragraphs only, no markdown or bullet symbols."""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=2000
    )
    return response.choices[0].message.content