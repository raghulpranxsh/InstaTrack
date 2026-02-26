import os
import json
from datetime import datetime
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

# If modifying these scopes, delete the file token.json.
SCOPES = [
    'https://www.googleapis.com/auth/spreadsheets',
    'https://www.googleapis.com/auth/drive.file'
]

# Provide your spreadsheet ID here or via environment variable
SPREADSHEET_ID = os.environ.get("GOOGLE_SHEET_ID", "simulated-google-sheet-id")
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CREDENTIALS_PATH = os.path.join(BASE_DIR, 'credentials.json')
TOKEN_PATH = os.path.join(BASE_DIR, 'token.json')

def get_google_services():
    """Shows basic usage of the Sheets and Drive API.
    Prints the values in a sample spreadsheet.
    """
    creds = None
    # The file token.json stores the user's access and refresh tokens, and is
    # created automatically when the authorization flow completes for the first
    # time.
    if os.path.exists(TOKEN_PATH):
        creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)
    
    # If there are no (valid) credentials available, let the user log in.
    # Note: For complete headless automation, a Service Account should be used instead of OAuth.
    # For now, if credentials.json does not exist, we just return None to enable "mock" mode.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception as e:
                print(f"Failed to refresh token: {e}")
                creds = None
        else:
            if not os.path.exists(CREDENTIALS_PATH):
                print("WARNING: credentials.json not found. Operating in Mock Mode for Google Integrations.")
                return None, None
            try:
                flow = InstalledAppFlow.from_client_secrets_file(
                    CREDENTIALS_PATH, SCOPES)
                creds = flow.run_local_server(port=0)
            except Exception as e:
                print(f"Failed to authenticate: {e}")
                return None, None
        
        # Save the credentials for the next run
        if creds:
            with open(TOKEN_PATH, 'w') as token:
                token.write(creds.to_json())

    try:
        sheets_service = build('sheets', 'v4', credentials=creds)
        drive_service = build('drive', 'v3', credentials=creds)
        return sheets_service, drive_service
    except Exception as e:
        print(f"Error building Google Services: {e}")
        return None, None

def assure_drive_folder(drive_service, folder_name: str, parent_id: str = None) -> str:
    """Gets or Creates a Google Drive folder and returns its ID."""
    query = f"name='{folder_name}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
    if parent_id:
        query += f" and '{parent_id}' in parents"
        
    results = drive_service.files().list(q=query, spaces='drive', fields='nextPageToken, files(id, name)').execute()
    items = results.get('files', [])

    if not items:
        # Create folder
        file_metadata = {
            'name': folder_name,
            'mimeType': 'application/vnd.google-apps.folder'
        }
        if parent_id:
            file_metadata['parents'] = [parent_id]
            
        folder = drive_service.files().create(body=file_metadata, fields='id').execute()
        return folder.get('id')
    else:
        return items[0].get('id')


def append_order_to_sheet(order_data: dict):
    """
    Appends order data to the configured Google Sheet.
    order_data should be a dictionary containing:
    ['date', 'time', 'customer', 'product', 'quantity', 'size', 'amount', 'platform', 'status']
    """
    sheets_service, drive_service = get_google_services()
    
    row = [
        order_data.get('date', datetime.now().strftime("%Y-%m-%d")),
        order_data.get('time', datetime.now().strftime("%H:%M:%S")),
        order_data.get('customer', 'Unknown'),
        order_data.get('product', 'Unknown'),
        order_data.get('quantity', 1),
        order_data.get('size', ''),
        order_data.get('amount', 0),
        order_data.get('platform', 'Unknown'),
        order_data.get('status', 'Received')
    ]
    
    if not sheets_service or SPREADSHEET_ID == "simulated-google-sheet-id":
        print(f"[MOCK GOOGLE SHEETS] Appended Row: {row}")
        return

    try:
        # Assuming sheet name is 'Orders'
        range_name = 'Orders!A:I'
        body = {'values': [row]}
        sheets_service.spreadsheets().values().append(
            spreadsheetId=SPREADSHEET_ID,
            range=range_name,
            valueInputOption='USER_ENTERED',
            body=body
        ).execute()
        print(f"Successfully appended order to Google Sheets.")
    except Exception as e:
        print(f"Failed to append to Google Sheets: {e}")

def create_order_drive_folder(order_id: int, order_structured_data: dict):
    """
    Creates a folder in Google Drive: InstaTrack/Orders/Order_<ID>
    and uploads a JSON representation of the order into it.
    """
    sheets_service, drive_service = get_google_services()
    
    if not drive_service:
        print(f"[MOCK GOOGLE DRIVE] Created folder Orders/Order_{order_id} and uploaded JSON.")
        return

    try:
        # 1. Get/Create Root 'InstaTrack' folder
        root_folder_id = assure_drive_folder(drive_service, "InstaTrack")
        
        # 2. Get/Create 'Orders' subfolder
        orders_folder_id = assure_drive_folder(drive_service, "Orders", parent_id=root_folder_id)
        
        # 3. Create specific Order folder
        order_folder_id = assure_drive_folder(drive_service, f"Order_{order_id:04d}", parent_id=orders_folder_id)
        
        # 4. Upload customer_details.json
        tmp_json_path = os.path.join(BASE_DIR, f"tmp_details_{order_id}.json")
        with open(tmp_json_path, 'w') as f:
            json.dump(order_structured_data, f, indent=4)
            
        file_metadata = {
            'name': 'customer_details.json',
            'parents': [order_folder_id]
        }
        media = MediaFileUpload(tmp_json_path, mimetype='application/json', resumable=True)
        drive_service.files().create(body=file_metadata, media_body=media, fields='id').execute()
        
        # cleanup
        if os.path.exists(tmp_json_path):
            os.remove(tmp_json_path)
            
        print(f"Successfully created Google Drive folder for Order {order_id}.")
    except Exception as e:
        print(f"Failed to create Google Drive folder: {e}")
