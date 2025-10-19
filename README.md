# VectorShift Integrations Technical Assessment

This project implements a HubSpot OAuth integration following the patterns of existing AirTable and Notion integrations.

## Project Structure

```
.
├── backend/
│   ├── integrations/
│   │   ├── airtable.py       # AirTable OAuth integration (reference)
│   │   ├── notion.py          # Notion OAuth integration (reference)
│   │   ├── hubspot.py         # HubSpot OAuth integration (COMPLETED)
│   │   └── integration_item.py
│   ├── main.py                # FastAPI application
│   ├── redis_client.py        # Redis connection utilities
│   └── requirements.txt
│
└── frontend/
    ├── public/
    ├── src/
    │   ├── integrations/
    │   │   ├── airtable.js    # AirTable frontend integration
    │   │   ├── notion.js      # Notion frontend integration
    │   │   └── hubspot.js     # HubSpot frontend integration (COMPLETED)
    │   ├── App.js
    │   ├── integration-form.js # Integration selector with HubSpot added
    │   ├── data-form.js       # Data loading form with HubSpot support
    │   └── index.js
    └── package.json

```

## Setup Instructions

### Prerequisites
- Python 3.11
- Node.js 20
- Redis server
- HubSpot Developer Account with OAuth app credentials

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Update HubSpot credentials in `backend/integrations/hubspot.py`:
```python
CLIENT_ID = 'your_hubspot_client_id'
CLIENT_SECRET = 'your_hubspot_client_secret'
```

4. Start Redis server:
```bash
redis-server
```

5. Run the FastAPI backend:
```bash
uvicorn main:app --reload
```

Backend will be available at: http://localhost:8000

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install Node.js dependencies:
```bash
npm install
```

3. Start the React development server:
```bash
npm start
```

Frontend will be available at: http://localhost:3000

## HubSpot Integration Implementation

### Part 1: OAuth Flow

The HubSpot integration implements the following OAuth functions in `backend/integrations/hubspot.py`:

1. **`authorize_hubspot(user_id, org_id)`**
   - Generates authorization URL with state token
   - Stores state in Redis for security validation
   - Returns HubSpot OAuth authorization URL

2. **`oauth2callback_hubspot(request)`**
   - Handles OAuth callback from HubSpot
   - Validates state token
   - Exchanges authorization code for access/refresh tokens
   - Stores credentials in Redis

3. **`get_hubspot_credentials(user_id, org_id)`**
   - Retrieves stored credentials from Redis
   - Returns credentials to frontend

### Part 2: Loading HubSpot Items

The **`get_items_hubspot(credentials)`** function:
- Fetches data from HubSpot CRM API v3
- Retrieves **Contacts**, **Companies**, and **Deals**
- Creates IntegrationItem objects with proper metadata
- Returns list of integration items
- Prints results to console as specified

### Frontend Integration

The HubSpot frontend integration (`frontend/src/integrations/hubspot.js`):
- Follows the same pattern as AirTable and Notion
- Implements OAuth window popup flow
- Polls for window closure
- Fetches and stores credentials
- Updates UI connection status

The integration is added to:
- `integration-form.js` - Added to integration mapping
- `data-form.js` - Added endpoint mapping for loading data

## Testing the HubSpot Integration

1. Create a HubSpot Developer App:
   - Go to https://developers.hubspot.com/
   - Create a new app
   - Set redirect URI to: `http://localhost:8000/integrations/hubspot/oauth2callback`
   - Add scopes: `oauth`, `crm.objects.contacts.read`, `crm.objects.companies.read`, `crm.objects.deals.read`
   - Copy Client ID and Client Secret

2. Update credentials in `backend/integrations/hubspot.py`

3. Start both backend and frontend servers

4. In the UI:
   - Select "HubSpot" from the Integration Type dropdown
   - Click "Connect to HubSpot"
   - Complete OAuth authorization in popup
   - Once connected, click "Load Data" to fetch CRM items
   - Check browser console and backend logs for results

## API Endpoints

### HubSpot Endpoints
- POST `/integrations/hubspot/authorize` - Get authorization URL
- GET `/integrations/hubspot/oauth2callback` - OAuth callback handler
- POST `/integrations/hubspot/credentials` - Get stored credentials
- POST `/integrations/hubspot/load` - Load HubSpot CRM data

## Notes

- Access tokens expire after 30 minutes (HubSpot standard)
- Refresh tokens do not expire unless app is uninstalled
- Integration fetches up to 10 items per CRM object type (configurable)
- Results are printed to backend console as specified in requirements
