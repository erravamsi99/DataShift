# hubspot.py

import json
import secrets
from urllib.parse import quote
from fastapi import Request, HTTPException
from fastapi.responses import HTMLResponse
import httpx
import asyncio
import requests
from integrations.integration_item import IntegrationItem
from datetime import datetime

from redis_client import add_key_value_redis, get_value_redis, delete_key_redis

CLIENT_ID = 'YOUR_CLIENT_ID'
CLIENT_SECRET = 'YOUR_CLIENT_SECRET'
REDIRECT_URI = 'http://localhost:8000/integrations/hubspot/oauth2callback'
SCOPES = 'oauth crm.objects.contacts.read crm.objects.companies.read crm.objects.deals.read'

authorization_url = f'https://app.hubspot.com/oauth/authorize?client_id={CLIENT_ID}&redirect_uri={REDIRECT_URI}&scope={SCOPES}'

async def authorize_hubspot(user_id, org_id):
    state_data = {
        'state': secrets.token_urlsafe(32),
        'user_id': user_id,
        'org_id': org_id
    }
    encoded_state = json.dumps(state_data)
    await add_key_value_redis(f'hubspot_state:{org_id}:{user_id}', encoded_state, expire=600)

    return f'{authorization_url}&state={quote(encoded_state)}'

async def oauth2callback_hubspot(request: Request):
    if request.query_params.get('error'):
        raise HTTPException(status_code=400, detail=request.query_params.get('error'))
    
    code = request.query_params.get('code')
    encoded_state = request.query_params.get('state')
    state_data = json.loads(encoded_state)

    original_state = state_data.get('state')
    user_id = state_data.get('user_id')
    org_id = state_data.get('org_id')

    saved_state = await get_value_redis(f'hubspot_state:{org_id}:{user_id}')

    if not saved_state or original_state != json.loads(saved_state).get('state'):
        raise HTTPException(status_code=400, detail='State does not match.')

    async with httpx.AsyncClient() as client:
        response, _ = await asyncio.gather(
            client.post(
                'https://api.hubapi.com/oauth/v1/token',
                data={
                    'grant_type': 'authorization_code',
                    'code': code,
                    'redirect_uri': REDIRECT_URI,
                    'client_id': CLIENT_ID,
                    'client_secret': CLIENT_SECRET,
                },
                headers={
                    'Content-Type': 'application/x-www-form-urlencoded',
                }
            ),
            delete_key_redis(f'hubspot_state:{org_id}:{user_id}'),
        )

    if response.status_code != 200:
        raise HTTPException(status_code=400, detail=f'Failed to get access token: {response.text}')

    credentials = response.json()
    await add_key_value_redis(f'hubspot_credentials:{org_id}:{user_id}', json.dumps(credentials), expire=600)
    
    close_window_script = """
    <html>
        <script>
            window.close();
        </script>
    </html>
    """
    return HTMLResponse(content=close_window_script)

async def get_hubspot_credentials(user_id, org_id):
    credentials = await get_value_redis(f'hubspot_credentials:{org_id}:{user_id}')
    if not credentials:
        raise HTTPException(status_code=400, detail='No credentials found.')
    credentials = json.loads(credentials)
    if not credentials:
        raise HTTPException(status_code=400, detail='No credentials found.')
    await delete_key_redis(f'hubspot_credentials:{org_id}:{user_id}')

    return credentials

def create_integration_item_metadata_object(
    item_data: dict, item_type: str
) -> IntegrationItem:
    properties = item_data.get('properties', {})
    
    if item_type == 'Contact':
        firstname = properties.get('firstname', '')
        lastname = properties.get('lastname', '')
        name = f"{firstname} {lastname}".strip()
        if not name:
            name = properties.get('email', 'Unnamed Contact')
    elif item_type == 'Company':
        name = properties.get('name', 'Unnamed Company')
    elif item_type == 'Deal':
        name = properties.get('dealname', 'Unnamed Deal')
    else:
        name = f'{item_type} {item_data.get("id", "")}'
    
    created_at = item_data.get('createdAt')
    updated_at = item_data.get('updatedAt')
    
    integration_item_metadata = IntegrationItem(
        id=item_data.get('id'),
        type=item_type,
        name=name,
        creation_time=created_at,
        last_modified_time=updated_at,
        url=f"https://app.hubspot.com/{item_type.lower()}/{item_data.get('id')}"
    )

    return integration_item_metadata

async def get_items_hubspot(credentials) -> list[IntegrationItem]:
    credentials = json.loads(credentials)
    access_token = credentials.get('access_token')
    
    if not access_token:
        raise HTTPException(status_code=400, detail='No access token found in credentials')
    
    headers = {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json'
    }
    
    list_of_integration_item_metadata = []
    
    contacts_url = 'https://api.hubapi.com/crm/v3/objects/contacts'
    contacts_params = {
        'limit': 10,
        'properties': 'firstname,lastname,email'
    }
    
    try:
        contacts_response = requests.get(contacts_url, headers=headers, params=contacts_params)
        if contacts_response.status_code == 200:
            contacts_data = contacts_response.json()
            for contact in contacts_data.get('results', []):
                list_of_integration_item_metadata.append(
                    create_integration_item_metadata_object(contact, 'Contact')
                )
    except Exception as e:
        print(f'Error fetching contacts: {e}')
    
    companies_url = 'https://api.hubapi.com/crm/v3/objects/companies'
    companies_params = {
        'limit': 10,
        'properties': 'name,domain,city'
    }
    
    try:
        companies_response = requests.get(companies_url, headers=headers, params=companies_params)
        if companies_response.status_code == 200:
            companies_data = companies_response.json()
            for company in companies_data.get('results', []):
                list_of_integration_item_metadata.append(
                    create_integration_item_metadata_object(company, 'Company')
                )
    except Exception as e:
        print(f'Error fetching companies: {e}')
    
    deals_url = 'https://api.hubapi.com/crm/v3/objects/deals'
    deals_params = {
        'limit': 10,
        'properties': 'dealname,amount,dealstage'
    }
    
    try:
        deals_response = requests.get(deals_url, headers=headers, params=deals_params)
        if deals_response.status_code == 200:
            deals_data = deals_response.json()
            for deal in deals_data.get('results', []):
                list_of_integration_item_metadata.append(
                    create_integration_item_metadata_object(deal, 'Deal')
                )
    except Exception as e:
        print(f'Error fetching deals: {e}')
    
    print(f'HubSpot Integration Items: {list_of_integration_item_metadata}')
    return list_of_integration_item_metadata
