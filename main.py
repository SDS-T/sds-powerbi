from datetime import datetime, timezone
import requests
import base64
import os
from dotenv import load_dotenv
import pandas as pd

load_dotenv()

CW_COMPANY_ID = os.environ.get("CW_COMPANY_ID", "acs")
CW_PUBLIC_KEY = os.environ.get("CW_PUBLIC_KEY")
CW_PRIVATE_KEY = os.environ.get("CW_PRIVATE_KEY")
CW_CLIENT_ID = os.environ.get("CW_CLIENT_ID")

def fetch_time_entries():
    auth_string = f"{CW_COMPANY_ID}+{CW_PUBLIC_KEY}:{CW_PRIVATE_KEY}"
    auth_bytes = auth_string.encode("utf-8")
    base64_auth = base64.b64encode(auth_bytes).decode("utf-8")

    connectwise_base_api_url = "https://api-na.myconnectwise.net/v4_6_release/apis/3.0"
    # get_companies_api_url = f"{connectwise_base_api_url}/company/companies"
    # get_boards_api_url = f"{connectwise_base_api_url}/service/info/boards"
    # get_departments_api_url = f"{connectwise_base_api_url}/system/info/departments"
    # get_post_tickets_api_url = f"{connectwise_base_api_url}/service/tickets"
    get_time_entries_api_url = f"{connectwise_base_api_url}/time/entries"

    headers = {
        "Authorization": f"Basic {base64_auth}",
        "clientId": CW_CLIENT_ID,
        "Content-Type": "application/json",
    }
    all_entries = []
    page = 1
    page_size = 1000  # Max value, reduces number of requests
    
    while True:
        params = {
            "conditions": f"department/id=17 and dateEntered >= [{datetime.now(timezone.utc).year}-01-01T00:00:00Z]",
            "page": page,
            "pageSize": page_size
        }
        response = requests.get(get_time_entries_api_url, params=params, headers=headers)
        response.raise_for_status()
        batch = response.json()
        
        if not batch:  # No more data
            break
            
        all_entries.extend(batch)
        
        if len(batch) < page_size:  # Last page
            break
            
        page += 1
    
    return all_entries

time_entries = pd.DataFrame(fetch_time_entries())
filtered_time_entries = time_entries[["company", "member", "dateEntered", "location", "businessGroupDesc", "ticket", "actualHours", "billableOption", "agreement"]]
filtered_time_entries["company"] = filtered_time_entries["company"].str["name"]
filtered_time_entries["member"] = filtered_time_entries["member"].str["name"]
filtered_time_entries["location"] = filtered_time_entries["location"].str["name"]
filtered_time_entries["ticket"] = filtered_time_entries["ticket"].str["id"]
filtered_time_entries["agreement"] = filtered_time_entries["agreement"].str["name"]
filtered_time_entries.to_excel("time_entries.xlsx", index=False, sheet_name="time_entries")
