# VectorShift Integrations Technical Assessment - COMPLETED

## Overview

This is a full-stack application implementing OAuth-based third-party integrations for services like Airtable, Notion, and **HubSpot** (newly completed). The application allows users to authenticate with these services and load data from them through a unified interface. It serves as a technical assessment demonstrating the implementation of OAuth 2.0 flows following established integration patterns.

The system consists of a FastAPI backend that handles OAuth flows and data retrieval, a React frontend for user interaction, and Redis for temporary state management during authentication.

## Completion Status

✅ **Part 1: HubSpot OAuth Integration** - COMPLETED
- Implemented `authorize_hubspot()` with state management and URL encoding
- Implemented `oauth2callback_hubspot()` with token exchange
- Implemented `get_hubspot_credentials()` with Redis storage

✅ **Part 2: Loading HubSpot Items** - COMPLETED  
- Implemented `get_items_hubspot()` to fetch Contacts, Companies, and Deals
- Fetches data from HubSpot CRM API v3
- Creates IntegrationItem objects with proper metadata
- Prints results to console as specified

✅ **Frontend Integration** - COMPLETED
- Created `hubspot.js` following AirTable/Notion pattern
- Added HubSpot to integration mapping in `integration-form.js`
- Added endpoint mapping in `data-form.js`
- Fixed React Hook warnings in all integration components

✅ **Infrastructure** - COMPLETED
- Backend running on port 8000
- Frontend running on port 5000
- Redis server running
- All dependencies installed

## System Architecture

### Frontend Architecture

**Framework Choice**: React with Create React App
- **Rationale**: Provides a standard, well-supported setup for rapid development of single-page applications
- **Component Structure**: Modular integration components (one per service) that follow a consistent pattern for OAuth authentication
- **UI Library**: Material-UI (@mui/material) for consistent, professional UI components
- **State Management**: Local React state using hooks (useState) for managing connection status and credentials
- **HTTP Client**: Axios for making API requests to the backend

**OAuth Flow Pattern (Frontend)**:
1. User clicks "Connect" button
2. Frontend requests authorization URL from backend
3. Opens OAuth provider in popup window
4. Polls for window closure
5. Retrieves credentials from backend after successful authentication
6. Updates connection state and stores credentials locally

**Component Architecture**:
- `IntegrationForm`: Main container component handling user/org selection and integration type selection
- Individual integration components (`AirtableIntegration`, `NotionIntegration`, `HubSpotIntegration`): Handle OAuth flow for specific services
- `DataForm`: Generic component for loading and displaying data from any connected integration

### Backend Architecture

**Framework Choice**: FastAPI
- **Rationale**: Modern, fast Python framework with automatic API documentation, async support, and type hints
- **Pros**: Excellent performance, built-in validation, easy async/await patterns

**API Structure**: RESTful endpoints organized by integration type
- Pattern: `/integrations/{service}/{action}`
- Actions: `authorize`, `oauth2callback`, `credentials`, `load`
- Consistent structure across all integrations for maintainability

**HubSpot OAuth Implementation**:
1. **Authorization**: Generate state token, store in Redis, return URL-encoded authorization URL
2. **Callback**: Validate state, exchange code for access token, store credentials in Redis
3. **Credentials Retrieval**: Fetch stored credentials from Redis
4. **Data Loading**: Fetch Contacts, Companies, and Deals from HubSpot CRM API v3

**Security Measures**:
- State parameter validation to prevent CSRF attacks
- URL encoding of OAuth state for RFC 3986 compliance
- Short-lived Redis keys (600 second expiration) for temporary OAuth state
- Credentials stored temporarily in Redis with user/org scoping

**CORS Configuration**:
- Allows requests from `http://localhost:3000` (React development server)
- Enables credentials, all methods, and all headers for development

### Data Storage Solutions

**Redis for Session Storage**:
- **Purpose**: Temporary storage for OAuth state and user credentials
- **Rationale**: Fast, in-memory storage ideal for session data with automatic expiration
- **Key Pattern**: `{service}_state:{org_id}:{user_id}` and `{service}_credentials:{org_id}:{user_id}`
- **Expiration**: 600 seconds for state tokens, varies for credentials

### Integration Patterns

**Pluggable Integration Architecture**:
- Each integration follows consistent interface:
  - `authorize_{service}(user_id, org_id)`: Returns OAuth URL
  - `oauth2callback_{service}(request)`: Handles OAuth callback
  - `get_{service}_credentials(user_id, org_id)`: Retrieves stored credentials
  - `get_items_{service}(credentials)`: Fetches data from service
  
**Integration Item Model**:
- Common data structure (`IntegrationItem`) for normalized representation of items across different services
- Supports file/folder hierarchy with properties: id, type, directory, parent_id, name, timestamps, url, children

**Service-Specific Adaptations**:
- **Airtable**: Uses PKCE flow, requires base64-encoded client credentials
- **Notion**: Standard OAuth flow with base64-encoded client credentials
- **HubSpot**: Standard OAuth flow with URL-encoded state, fetches Contacts/Companies/Deals from CRM API v3

## External Dependencies

### Backend Dependencies

**Core Framework**:
- `fastapi==0.94.0`: Web framework for building APIs
- `uvicorn==0.21.0`: ASGI server for running FastAPI applications

**HTTP Clients**:
- `httpx==0.24.1`: Async HTTP client for OAuth token exchange
- `requests==2.28.2`: Synchronous HTTP client for API calls

**Data Storage**:
- `redis==4.6.0`: Redis client for temporary state and credential storage
- Requires external Redis server running (localhost:6379 by default)

**Utilities**:
- `python-multipart==0.0.6`: Form data parsing for FastAPI endpoints

### Frontend Dependencies

**Core Framework**:
- `react==18.2.0`: UI library
- `react-dom==18.2.0`: React DOM rendering
- `react-scripts==5.0.1`: Create React App build tooling

**UI Components**:
- `@mui/material==5.14.14`: Material-UI component library
- `@emotion/react==11.11.1`: CSS-in-JS for Material-UI
- `@emotion/styled==11.11.0`: Styled components for Material-UI

**HTTP Client**:
- `axios==1.5.1`: Promise-based HTTP client

### Third-Party API Integrations

**HubSpot** (Newly Implemented):
- OAuth 2.0 endpoint: `https://app.hubspot.com/oauth/authorize`
- Token endpoint: `https://api.hubapi.com/oauth/v1/token`
- Scopes: oauth, crm.objects.contacts.read, crm.objects.companies.read, crm.objects.deals.read
- CRM API v3 endpoints for Contacts, Companies, and Deals
- Standard OAuth flow with URL-encoded state

**Airtable**:
- OAuth 2.0 endpoint: `https://airtable.com/oauth2/v1/authorize`
- Token endpoint: `https://airtable.com/oauth2/v1/token`
- Scopes: data.records, data.recordComments, schema.bases (read/write)
- Uses PKCE flow for enhanced security

**Notion**:
- OAuth 2.0 endpoint: `https://api.notion.com/v1/oauth/authorize`
- Token endpoint: `https://api.notion.com/v1/oauth/token`
- Standard OAuth flow with client credentials

### Infrastructure Requirements

**Development Environment**:
- Python 3.11
- Node.js 20
- Redis server (localhost or remote)

**Environment Variables**:
- `REDIS_HOST`: Redis server hostname (defaults to 'localhost')

**Network Configuration**:
- Backend runs on `http://localhost:8000`
- Frontend runs on `http://localhost:5000`
- OAuth callbacks configured for localhost (not suitable for production)

## Recent Changes (October 19, 2025)

### HubSpot Integration Implementation
- Created complete `backend/integrations/hubspot.py` with all required OAuth functions
- Created frontend `frontend/src/integrations/hubspot.js` component
- Added HubSpot to integration mapping and data form
- Fixed property parsing to match HubSpot CRM API v3 response structure
- Added URL encoding for OAuth state parameter
- Fixed React Hook dependencies in all integration components

### Bug Fixes
- Removed unnecessary `kombu` dependency from `redis_client.py`
- Fixed HubSpot property access to handle plain strings instead of nested objects
- Added URL encoding for OAuth state to ensure RFC 3986 compliance

## Testing Instructions

### To Test HubSpot Integration:

1. **Create HubSpot Developer App**:
   - Go to https://developers.hubspot.com/
   - Create a new app
   - Set redirect URI to: `http://localhost:8000/integrations/hubspot/oauth2callback`
   - Add scopes: `oauth`, `crm.objects.contacts.read`, `crm.objects.companies.read`, `crm.objects.deals.read`
   - Copy Client ID and Client Secret

2. **Update Credentials**:
   - Edit `backend/integrations/hubspot.py`
   - Replace `YOUR_CLIENT_ID` with your HubSpot Client ID
   - Replace `YOUR_CLIENT_SECRET` with your HubSpot Client Secret

3. **Test the Integration**:
   - Open the frontend in your browser (port 5000)
   - Select "HubSpot" from the Integration Type dropdown
   - Click "Connect to HubSpot"
   - Complete OAuth authorization in the popup
   - Once connected, click "Load Data"
   - Check browser console and backend logs for the loaded IntegrationItems

## User Preferences

Preferred communication style: Simple, everyday language.
