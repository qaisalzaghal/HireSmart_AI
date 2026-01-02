import json
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = [
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/drive.file'
]

def generate_token():
    try:
        flow = InstalledAppFlow.from_client_secrets_file(
            'credentials.json', SCOPES)
        
        creds = flow.run_local_server(port=0)

        creds_json = creds.to_json()
        
        print("\n\n✅ --- copy the text and post it in .env --- \n")
        print(f"GMAIL_TOKEN_CONTENT='{creds_json}'")
        print("\n-------------------------------------------------------\n")

    except FileNotFoundError:
        print("❌ rror: credentials.json not found. Please download it from Google Cloud Console.")

if __name__ == '__main__':
    generate_token()