import argparse
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
parser = argparse.ArgumentParser()
parser.add_argument("--client-secret", required=True)
args = parser.parse_args()

flow = InstalledAppFlow.from_client_secrets_file(args.client_secret, SCOPES)
creds = flow.run_local_server(port=0, access_type="offline", prompt="consent")
if not creds.refresh_token:
    raise SystemExit("O Google não retornou refresh token; revogue o acesso e autorize novamente.")
print("\nGuarde como GitHub Secret YT_REFRESH_TOKEN:")
print(creds.refresh_token)
print("\nNão compartilhe esse token.")
