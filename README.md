# 🌱 Farm-to-Fork Traceability System

An AI-powered Farm-to-Fork Traceability System that evaluates pesticide residue compliance against FSSAI Maximum Residue Limits (MRL), generates AI-assisted traceability reports, and enables QR code-based digital report verification.

The system integrates regulatory data, pesticide residue analysis, AI-generated narratives, and downloadable reports to support transparent agricultural traceability.

## 🚀 Key Features

### 1. Pesticide Residue Compliance Checking
- Evaluates pesticide usage against FSSAI Maximum Residue Limits (MRL).
- Uses crop and pesticide information from the FSSAI MRL dataset.
- Compares pesticide residue values with the corresponding regulatory limits.
- Generates PASS, FAIL, and NOT_FOUND compliance results.
- Provides an overall compliance summary.

### 2. AI-Powered Traceability Reports
- Integrates the Groq API for AI-generated traceability narratives.
- Uses the Llama 3.3 70B Versatile model.
- Generates descriptive reports based on farm and pesticide information.
- Presents compliance information in a readable format.

### 3. QR Code-Based Verification
- Generates unique QR codes for traceability reports.
- Stores report information in JSON format.
- Provides QR-based access to generated reports.
- Supports digital verification of report information.

### 4. Automated Report Generation
- Generates downloadable DOCX reports.
- Includes farm information and pesticide compliance results.
- Incorporates AI-generated traceability narratives.
- Embeds QR codes for digital report access.

### 5. Interactive Application
- Built using Streamlit.
- Provides an interface for entering farm and crop information.
- Supports crop selection, including Tomato, Leafy Greens, and Rice.
- Displays pesticide compliance results and traceability information.

## 🛠️ Technologies Used

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Frontend / Interface | Streamlit |
| AI Integration | Groq API |
| AI Model | Llama 3.3 70B Versatile |
| Regulatory Data | FSSAI MRL |
| Data Processing | Pandas |
| PDF Processing | pdfplumber |
| Report Generation | python-docx |
| QR Code Generation | qrcode |
| Deployment / Tunneling | ngrok |

## 📂 Project Structure

```text
farm_to_fork_project/
│
├── app.py
├── start.py
├── build_mrl_csv.py
├── extract_mrl.py
│
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
├── data/
│   ├── Compendium_MRL.pdf
│   └── fssai_mrl.csv
│
├── modules/
│   ├── __init__.py
│   ├── docx_builder.py
│   ├── mrl_checker.py
│   ├── qr_generator.py
│   └── report_generator.py
│
├── reports/
└── qrcodes/
```

## ⚙️ Installation and Setup

### Prerequisites

Make sure you have the following installed:

- Python 3.10 or later
- pip
- Git
- Groq API key

### 1. Clone the Repository

```bash
git clone https://github.com/laxmi-bankadamani/farm-to-fork-traceability.git
```

Navigate into the project directory:

```bash
cd farm-to-fork-traceability
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the virtual environment on Windows:

```bash
venv\Scripts\activate
```

For macOS/Linux:

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root directory.

Add your Groq API key:

```env
GROQ_API_KEY=your_groq_api_key
```

Replace the placeholder with your actual API key.

Get your API key from [Groq Console](https://console.groq.com/keys).

**Important:** Never upload your actual `.env` file or API key to GitHub.

### 5. Run the Application

Start the Streamlit application:

```bash
streamlit run app.py
```

The application will open in your browser, usually at:

`http://localhost:8501`

## 🔄 Application Workflow

1. **Farm Information Input:** Enter the required farm and crop details through the Streamlit interface.
2. **Pesticide Information:** Provide pesticide usage information for the selected crop.
3. **MRL Compliance Evaluation:** The system compares pesticide information against the FSSAI MRL dataset.
4. **Compliance Results:** Displays individual pesticide compliance results and an overall compliance summary.
5. **AI Narrative Generation:** Groq API generates an AI-assisted traceability narrative.
6. **QR Code Generation:** A QR code is generated for the corresponding report.
7. **Report Generation:** A downloadable DOCX report is created with compliance details, traceability information, and QR code.

## 📊 Regulatory Data Processing

The system uses the FSSAI Maximum Residue Limits (MRL) compendium as its regulatory data source.

The project includes:

- `Compendium_MRL.pdf` – Source regulatory document.
- `extract_mrl.py` – Extracts relevant information from the PDF.
- `build_mrl_csv.py` – Processes and prepares the MRL dataset.
- `fssai_mrl.csv` – Structured dataset used for pesticide compliance evaluation.

## 📄 Generated Outputs

The application generates:

- Pesticide compliance results.
- AI-generated traceability narratives.
- QR code images.
- JSON report data.
- Downloadable DOCX traceability reports.

## 🔐 Security

- API keys are managed through environment variables.
- Sensitive `.env` files are excluded using `.gitignore`.
- API credentials should never be committed to the public repository.

## 👩‍💻 Developed By

**Laxmi Bankadamani**

Computer Science | KLE Technological University

GitHub: [laxmi-bankadamani](https://github.com/laxmi-bankadamani)

---

⭐ If you find this project useful, consider giving the repository a star!
