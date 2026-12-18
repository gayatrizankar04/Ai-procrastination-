# PROCRASTI-AI — prototype

## Run locally
1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Run: `pip install -r requirements.txt`
4. Run: `streamlit run app.py`

## Before deployment
- Set the environment secret `ADMIN_PASSWORD` to a long, unique password.
- Configure persistent storage for `procrasti_ai.db`; a local ephemeral filesystem may lose records after redeploy/restart.
- Use an institution-approved hosting/database arrangement, HTTPS, access controls and backups.
- Obtain institutional ethics approval and participant consent before collecting research data.
- Do not collect names, phone numbers, emails, roll numbers or other direct identifiers in this prototype.

## Deploy
This is a Streamlit app. Deploy the folder to a Streamlit-compatible host (for example, Streamlit Community Cloud if suitable for your data/privacy requirements). Connect the repository, select `app.py` as the main file, and add `ADMIN_PASSWORD` under the host's app secrets/environment settings. Confirm persistent database storage before real data collection.

## QR code
After the app is deployed and you have its actual public HTTPS URL, generate a QR code using:
`pip install qrcode[pil]`
`python make_qr.py https://YOUR-ACTUAL-APP-URL`

The QR code only opens the deployed URL. It does not host the website.

## Scoring implementation
Reverse-coded items: 1, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24. Remaining items direct-coded. Total range 25–125. Score bands reproduced from the supplied PDF (25–55, 56–89, 90–125) are descriptive only and not presented as clinical cut-offs.

## Current prototype limitations
- Pattern insights are transparent rule-based suggestions, not a connected generative AI service.
- Reminders are shown as an action plan inside the app; push notifications/email/SMS are not enabled.
- This initial version uses SQLite; multi-user production research requires a persistent, secured database and a reviewed data-management plan.
