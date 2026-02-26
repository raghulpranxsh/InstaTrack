# 📦 InstaTrack — Social Commerce Management System

An **automation-based social commerce management system** that processes incoming Instagram and WhatsApp messages, extracts order details using **Gemini AI / NLP**, tracks order statuses, generates business analytics, and syncs data with **Google Sheets & Google Drive** — streamlining order management for small businesses.

---

## ✨ Features

| Module | Description |
|---|---|
| **AI Order Extraction** | Parses customer DMs using Google Gemini AI (with spaCy/Regex fallbacks) to extract product, quantity, price, size & address |
| **Order Management** | Full lifecycle tracking — Received → Packed → Shipped → Delivered — with automated status-update replies |
| **Message Inbox Simulator** | Paste any customer message to demo real-time AI-powered order detection and auto-reply generation |
| **Sales Analytics** | Interactive dashboard with KPIs, daily revenue charts, platform split, and top products |
| **Google Sheets Sync** | Every new order is automatically appended to a connected Google Sheet |
| **Google Drive Storage** | Auto-creates organized Drive folders with order JSON data for each order |
| **Meta Webhooks** | Endpoint to receive live Instagram & WhatsApp messages via Meta's Graph API |
| **Auto Replies** | Generates professional order confirmations and status-update messages |

---

## 🏗️ Tech Stack

| Layer | Technology |
|---|---|
| **Backend** | Python, FastAPI, Uvicorn |
| **Database** | SQLite via SQLAlchemy ORM |
| **AI / NLP** | Google Gemini AI, spaCy, Regex |
| **Google APIs** | Google Sheets API, Google Drive API |
| **Frontend** | HTML5, CSS3 (custom design system), Vanilla JS |
| **Charts** | Chart.js |
| **Tunnelling** | ngrok (for webhook testing) |

---

## 📁 Project Structure

```
InstaTrack/
├── backend/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app — routes, webhooks, middleware
│   ├── models.py               # SQLAlchemy ORM models (Customer, Order, Message, StorageFolder)
│   ├── schemas.py              # Pydantic request/response schemas
│   ├── database.py             # DB engine & session factory
│   ├── extractor.py            # AI order extraction engine (Gemini + spaCy + Regex)
│   ├── analytics.py            # KPIs, monthly summaries, revenue time-series
│   ├── replies.py              # Auto-reply message templates
│   ├── storage.py              # Local storage folder management
│   ├── google_integrations.py  # Google Sheets & Drive API integration
│   ├── seed.py                 # Sample data seeder
│   └── test_webhooks.py        # Webhook simulation tests
├── frontend/
│   ├── index.html              # Single-page app shell
│   └── assets/
│       ├── css/
│       │   └── style.css       # Full design system (dark theme, glassmorphism)
│       └── js/
│           ├── app.js          # SPA router & global utilities
│           ├── dashboard.js    # Dashboard KPI cards & charts
│           ├── inbox.js        # Message simulator & extraction UI
│           ├── orders.js       # Order table with filters & status updates
│           ├── analytics.js    # Monthly analytics charts
│           └── storage.js      # Cloud storage folder tree viewer
├── requirements.txt
├── start.sh                    # One-command startup script
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.10+**
- **pip** (Python package manager)
- **ngrok** (optional — for receiving live webhook events)

### 1. Clone the Repository

```bash
git clone https://github.com/raghulpranxsh/InstaTrack.git
cd InstaTrack
```

### 2. Create & Activate Virtual Environment

```bash
python -m venv venv
source venv/bin/activate        # macOS / Linux
# venv\Scripts\activate         # Windows
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
GOOGLE_SHEET_ID=your_google_sheet_id
META_VERIFY_TOKEN=your_meta_webhook_token
```

### 5. Google API Setup (optional)

1. Create a project in the [Google Cloud Console](https://console.cloud.google.com/).
2. Enable **Google Sheets API** and **Google Drive API**.
3. Download the OAuth `credentials.json` to the project root.
4. Run the app — it will prompt for authorization on first launch and save `token.json`.

### 6. Run the Application

```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

Or use the startup script (includes ngrok):

```bash
chmod +x start.sh
./start.sh
```

Open **http://localhost:8000** in your browser.

---

## 📊 Dashboard Preview

The frontend features a **premium dark-themed UI** with:

- **Dashboard** — KPI cards, recent orders table, platform split donut chart, order status overview
- **Message Inbox** — Paste customer DMs, watch AI extract order details in real-time, view auto-reply
- **Orders** — Searchable/filterable order table with inline status updates
- **Analytics** — Monthly revenue line chart, order status donut, top products ranking
- **Cloud Storage** — Google Drive folder tree showing auto-organized order data

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/messages/process` | Process a customer message and extract order |
| `GET` | `/api/orders` | List all orders (with optional filters) |
| `GET` | `/api/orders/{id}` | Get a specific order |
| `PATCH` | `/api/orders/{id}/status` | Update order status |
| `GET` | `/api/analytics/kpis` | Dashboard KPI metrics |
| `GET` | `/api/analytics/monthly` | Monthly sales summary |
| `GET` | `/api/analytics/revenue` | Daily revenue time-series |
| `GET` | `/api/storage` | List storage folders |
| `POST` | `/api/seed` | Load sample demo data |
| `GET/POST` | `/api/webhooks/meta` | Meta webhook verification & handler |

---

## 🤖 How It Works

```
Customer DM (Instagram / WhatsApp)
        │
        ▼
   Meta Webhook → FastAPI Endpoint
        │
        ▼
   Gemini AI Extractor
   (product, qty, size, price, address)
        │
        ├──→ SQLite Database (Order + Customer)
        ├──→ Google Sheets (append row)
        ├──→ Google Drive (create folder + JSON)
        └──→ Auto-Reply Generated
```

---

## 📄 License

This project is for educational and demonstration purposes.

---

<p align="center">Built with ❤️ using FastAPI, Gemini AI & vanilla JavaScript</p>
