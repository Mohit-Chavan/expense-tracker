# Expense Tracker — Flask + SQLite

A simple personal expense tracker built with Python (Flask) and SQLite.
Ready to deploy on **Azure App Service** (PaaS).

---

## Project Structure

```
expense-tracker/
├── app.py              # Main Flask application
├── requirements.txt    # Python dependencies
├── Procfile            # Process definition for deployment
├── startup.txt         # Azure App Service startup command
└── templates/
    └── index.html      # Frontend UI
```

---

## Run Locally

```bash
# 1. Create virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
python app.py
```

Open http://localhost:8000 in your browser.

---

## Deploy to Azure App Service

### Prerequisites
- Azure account (free tier works)
- Azure CLI installed: https://learn.microsoft.com/en-us/cli/azure/install-azure-cli

### Steps

```bash
# 1. Login to Azure
az login

# 2. Create a Resource Group
az group create --name expense-tracker-rg --location eastus

# 3. Create an App Service Plan (free tier)
az appservice plan create \
  --name expense-tracker-plan \
  --resource-group expense-tracker-rg \
  --sku FREE \
  --is-linux

# 4. Create the Web App (use a unique name)
az webapp create \
  --resource-group expense-tracker-rg \
  --plan expense-tracker-plan \
  --name YOUR-UNIQUE-APP-NAME \
  --runtime "PYTHON:3.11"

# 5. Set startup command
az webapp config set \
  --resource-group expense-tracker-rg \
  --name YOUR-UNIQUE-APP-NAME \
  --startup-file "gunicorn --bind=0.0.0.0 --timeout 600 app:app"

# 6. Deploy using zip deploy
zip -r app.zip . --exclude "*.pyc" --exclude "__pycache__/*" --exclude "venv/*"

az webapp deployment source config-zip \
  --resource-group expense-tracker-rg \
  --name YOUR-UNIQUE-APP-NAME \
  --src app.zip
```

### 7. Open your app
```bash
az webapp browse --resource-group expense-tracker-rg --name YOUR-UNIQUE-APP-NAME
```

Your app will be live at: `https://YOUR-UNIQUE-APP-NAME.azurewebsites.net`

---

## Environment Variables (Optional)

| Variable       | Description                          | Default            |
|----------------|--------------------------------------|--------------------|
| `DATABASE_URL` | PostgreSQL URL for production DB     | SQLite (local file)|
| `PORT`         | Port to run on                       | 8000               |

To upgrade to Azure PostgreSQL later, just set `DATABASE_URL` in App Service → Configuration → App Settings.

---

## Features

- Add expenses with title, amount, category, date, and note
- View all expenses sorted by date
- Delete any expense
- Total amount banner
- REST API endpoint: `GET /api/summary` returns spending by category as JSON

---

## Tech Stack

- **Backend**: Python 3.11, Flask 3.0, Flask-SQLAlchemy
- **Database**: SQLite (local) / PostgreSQL (production)
- **Server**: Gunicorn
- **Hosting**: Azure App Service (PaaS)
