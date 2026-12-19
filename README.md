# Farmer Market Insights

A Chrome extension and Python backend prototype that lets users submit a webpage URL, extract its HTML and readable text, and generate an AI-assisted crop-market report from a local JSON dataset. The project also includes a static crop-price dashboard with search, zone filters, sorting, summary statistics, and CSV export.

> **Project status:** Academic proof of concept. The extension's scraping flow, Flask API, report generation, and static dashboard are present in the repository. The scraped webpage is currently saved as raw HTML/text; it is **not automatically parsed into the crop-price dataset** used by the Gemini report. See [Current limitations](#current-limitations).

## Features

- **Chrome extension (Manifest V3):** Popup interface for submitting a URL and triggering scrape, report, and download actions.
- **Webpage extraction:** Python Requests fetches a page and BeautifulSoup with lxml saves formatted HTML and extracted text.
- **Flask API:** Exposes endpoints for scraping, generating a report, retrieving a graph image, and downloading report artifacts.
- **AI-assisted reporting:** Sends the existing crop-market JSON data to Google Gemini and saves a farmer-friendly summary.
- **Crop-price dashboard:** Displays sample price records with average, highest, and lowest prices.
- **Data exploration:** Search by centre or zone, filter by zone, sort by date/centre/price, and export the currently filtered data as CSV.
- **Report download:** Packages the generated farmer report and an existing graph image into a ZIP archive.

## Technology stack

| Layer | Technologies |
|---|---|
| Browser extension | Chrome Extension Manifest V3, HTML, CSS, JavaScript |
| Backend API | Python, Flask, Flask-CORS |
| Web scraping | Requests, BeautifulSoup 4, lxml |
| AI report generation | Google Gemini API (Gemini 2.5 Flash) |
| Data handling | JSON |
| Dashboard | HTML, CSS, vanilla JavaScript |
| Visualization | Matplotlib (listed dependency; generated graph artifact is currently checked into outputs) |

## Architecture

```text
┌──────────────────────────┐
│ Chrome extension popup   │
│ URL / Scrape / Report    │
│ Download                 │
└────────────┬─────────────┘
             │ HTTP requests
             ▼
┌──────────────────────────┐
│ Flask API :8000          │
│ /scrape /report          │
│ /graph /download         │
└───────┬───────────┬──────┘
        │           │
        ▼           ▼
┌──────────────┐  ┌────────────────────┐
│ Requests +   │  │ Gemini API         │
│ BeautifulSoup│  │ Reads crop_data    │
│ + lxml       │  │ and writes report  │
└──────┬───────┘  └─────────┬──────────┘
       ▼                    ▼
  outputs/raw_*       outputs/farmer_report.txt
                            │
                            ▼
                     ZIP download endpoint

┌─────────────────────────────────────┐
│ Static crop dashboard (index.html)  │
│ Sample data, filters, sorting, CSV  │
└─────────────────────────────────────┘
```

## Repository structure

```text
.
├── backend/
│   ├── app.py                  # Flask API
│   ├── scrap.py                # URL fetch and HTML/text extraction
│   ├── gemini_report.py        # Gemini report generator
│   ├── plot_graph.py           # Alternate Gemini report generator
│   ├── requirement.txt         # Backend dependency list
│   ├── crop_data.json          # Crop-market input dataset
│   ├── farmer_report.txt       # Example/generated report
│   └── outputs/
│       ├── crop_data.json
│       ├── farmer_report.txt
│       ├── price_by_zone.png
│       ├── raw_html.txt
│       └── raw_text.txt
├── crome_extension/
│   ├── manifest.json
│   ├── popup.html
│   ├── popup.js
│   └── icon.png
├── index.html                  # Standalone crop-price dashboard
├── requirements.txt            # Root Python dependencies
└── README.md
```

## Requirements

- Python 3.10 or newer
- Google Chrome or another Chromium-based browser supporting Manifest V3
- A Google Gemini API key for AI report generation
- Internet access to fetch the target webpage and call Gemini

## Installation

Clone the repository:

```bash
git clone https://github.com/tanishq-byte/Web-scrapping-extension.git
cd Web-scrapping-extension
```

Create and activate a virtual environment:

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows PowerShell**

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

Install the root dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

The repository also contains `backend/requirement.txt` as a smaller backend dependency list. Use the root `requirements.txt` for the complete environment used by the Flask app and Gemini integration.

## Configuration

Create `backend/.env`:

```env
GEMINI_API_KEY=your_gemini_api_key
```

The report scripts read the key from the `GEMINI_API_KEY` environment variable. Never commit `.env` files or API keys.

## Run the backend

From the repository root:

```bash
cd backend
python app.py
```

The Flask development server starts at:

```text
http://localhost:8000
```

Check that it is running:

```bash
curl http://localhost:8000/test
```

Expected response:

```json
{
  "status": "ok",
  "message": "Backend is running"
}
```

The backend uses `python3` to launch `scrap.py` and `gemini_report.py` as subprocesses. Make sure the Python environment used to run Flask can also access the installed dependencies and the `GEMINI_API_KEY` environment variable. If your platform uses a different Python executable, update the subprocess command in `backend/app.py` accordingly.

## Load the Chrome extension

1. Open `chrome://extensions` in Chrome.
2. Enable **Developer mode**.
3. Select **Load unpacked**.
4. Choose the repository's `crome_extension` directory.
5. Pin **Farmer Market Insights** to the browser toolbar.
6. Keep the Flask backend running at `http://localhost:8000`.

The extension popup provides three actions:

1. **Scrape Website:** submits the entered URL to the Flask API and displays the extracted HTML response.
2. **Generate Report:** calls the report endpoint and displays the generated Gemini report.
3. **Download Report:** downloads a ZIP containing the report and, if present, the graph image.

The popup currently sends requests to localhost. It is intended for local development and does not work as a hosted multi-user service without changing the API URL and deployment configuration.

## API reference

Base URL: `http://localhost:8000`

| Method | Endpoint | Description |
|---|---|---|
| GET | `/test` | Check backend health |
| POST | `/scrape` | Fetch a webpage and return the saved formatted HTML |
| GET | `/report` | Generate and return a Gemini crop-market report |
| GET | `/graph` | Return the existing `price_by_zone.png` image |
| GET | `/download` | Download report and available graph image as a ZIP |

### Scrape a webpage

```bash
curl -X POST http://localhost:8000/scrape \
  -H "Content-Type: application/json" \
  -d '{"url":"https://example.com"}'
```

The scraper writes:

- `backend/outputs/raw_html.txt`: formatted HTML
- `backend/outputs/raw_text.txt`: text extracted with BeautifulSoup

The API response currently returns the formatted HTML in the `raw_output` field.

### Generate a report

```bash
curl http://localhost:8000/report
```

The report generator reads `backend/outputs/crop_data.json`, sends its `data` field to Gemini, and writes:

```text
backend/outputs/farmer_report.txt
```

### Download the report

```bash
curl -OJ http://localhost:8000/download
```

The ZIP contains `farmer_report.txt` and `price_by_zone.png` if the graph file exists.

## Dashboard

Open `index.html` in a browser (or serve the repository directory with a local static web server). The dashboard includes:

- Average, highest, and lowest displayed prices
- Total record count
- Search by market centre or zone
- Zone filters
- Sorting by date, centre, and price
- CSV export of the filtered and sorted records

**Data note:** the dashboard currently embeds sample records directly in its JavaScript. It is not connected to the Flask scraper or a live market-price API. Verify the source and date of any data before using it for real trading or farming decisions.

## Current limitations

- Scraping currently extracts raw HTML and page text; it does not identify crop names, market prices, units, dates, or market centres from arbitrary pages.
- The report generator reads a pre-existing local `outputs/crop_data.json` file. It does not consume the page scraped by the extension.
- The report is an AI-generated interpretation of the supplied JSON, not a verified market forecast.
- `/graph` serves an existing image file. The current report scripts generate text, not the graph image.
- The standalone dashboard uses hard-coded sample data rather than live scraped results.
- The extension calls a local backend URL and is not configured for public deployment.
- The scraper does not currently implement JavaScript-rendered page handling, site-specific extraction rules, retries, or structured-data validation.

## Security and responsible scraping

- A Gemini API key was previously embedded in source code in this repository. It has been replaced in the report scripts with an environment-variable lookup. **Revoke the exposed key in Google AI Studio / Google Cloud and create a new one.** Removing it from the current files does not erase it from Git history.
- Do not commit API keys, credentials, or local environment files.
- The Flask app currently enables permissive CORS and accepts a URL from the request body. Before exposing it beyond localhost, add strict URL validation, block private/loopback/link-local destinations as appropriate, set an explicit CORS allowlist, and add request size/time limits. Otherwise, the endpoint can become an SSRF path into internal services.
- Respect each website's terms, robots guidance, copyright, rate limits, and applicable law. Only scrape content you are authorized to access.
- Treat scraped webpage content as untrusted input. Do not execute scripts or follow instructions embedded in scraped content.

## Roadmap

- Add site-specific extraction adapters for supported agricultural market portals.
- Convert extracted pages into validated structured crop-price records.
- Store source URL, retrieval timestamp, commodity, market centre, unit, currency, and data-quality metadata with every record.
- Connect the report generator to the newly scraped and validated dataset.
- Generate price charts from the same structured data used in reports.
- Add pagination, retries, caching, and rate limiting.
- Replace hard-coded dashboard data with an API-backed view.
- Add tests for URL validation, extraction, API routes, and report generation.

---

This project is an educational prototype for web extraction and farmer-oriented market insights. It is not an official source of agricultural prices or financial advice.
