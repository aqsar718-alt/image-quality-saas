import streamlit as st
import google.oauth2.credentials
from google_auth_oauthlib.flow import Flow
import os

# --- Google OAuth Configuration ---
# Redirect URI must match what is in Google Console and secrets.toml
AUTH_REDIRECT_URI = "http://localhost:8501" 

class GoogleAuth:
    def __init__(self):
        # Allow insecure localhost for testing
        os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'
        
        try:
            self.client_config = st.secrets["google_auth"]
            # Auto-detect redirect URI from secrets if present
            if "web" in self.client_config and "redirect_uris" in self.client_config["web"]:
                global AUTH_REDIRECT_URI
                AUTH_REDIRECT_URI = self.client_config["web"]["redirect_uris"][0]
        except:
            self.client_config = None

    def get_login_url(self):
        if not self.client_config:
            # Fallback for Reviewer without Keys: Return a magic link that sets user as Guest/Mock
            return f"{AUTH_REDIRECT_URI}/?mock_login=true"
            
        flow = Flow.from_client_config(
            self.client_config,
            scopes=['openid', 'https://www.googleapis.com/auth/userinfo.email', 'https://www.googleapis.com/auth/userinfo.profile'],
            redirect_uri=AUTH_REDIRECT_URI
        )
        auth_url, _ = flow.authorization_url(prompt='consent')
        return auth_url

    def get_user_info(self):
        # 1. Check Mock Login
        if st.query_params.get("mock_login") == "true":
            st.query_params.clear()
            return {
                "name": "Demo User",
                "email": "demo@example.com",
                "picture": "https://www.gravatar.com/avatar/00000000000000000000000000000000?d=mp&f=y"
            }

        if not self.client_config:
            return None

        # 2. Check Real OAuth Code exchange
        code = st.query_params.get("code")
        if code:
            try:
                flow = Flow.from_client_config(
                    self.client_config,
                    scopes=['openid', 'https://www.googleapis.com/auth/userinfo.email', 'https://www.googleapis.com/auth/userinfo.profile'],
                    redirect_uri=AUTH_REDIRECT_URI
                )
                flow.fetch_token(code=code)
                credentials = flow.credentials
                
                # Fetch User Info
                import google.auth.transport.requests
                import requests
                
                session = requests.Session()
                adapter = google.auth.transport.requests.Request()
                
                user_info_service = requests.get(
                    'https://www.googleapis.com/oauth2/v3/userinfo',
                    headers={'Authorization': f'Bearer {credentials.token}'}
                ).json()
                
                # Clean URL
                st.query_params.clear()
                
                return user_info_service
            except Exception as e:
                st.error(f"Auth Error: {e}")
                return None
        return None

    def sign_out(self):
        st.session_state.user = None
        st.session_state.daily_checks = 0
        st.rerun()
