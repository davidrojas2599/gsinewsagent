import os
import smtplib
from email.message import EmailMessage
from dotenv import load_dotenv
from openai import OpenAI

# --- SECTION 1: LOAD ENVIRONMENT ---
# This looks for your .env file and loads it into os.environ
load_dotenv()

def run_gsi_agent():
    # Initialize the client INSIDE the function to ensure keys are loaded
    client = OpenAI() 

    # --- SECTION 2: USER INPUTS ---
    gsi_name = input("Enter the GSI (e.g., TCS, Accenture): ")
    user_email = input("Enter the recipient email address: ")

    print(f"\n[Agent] Researching {gsi_name}...")

    # --- SECTION 3: THE RESPONSES API ---
    # Using 'web_search' (preview tag is no longer required in 2026)
    try:
        response = client.responses.create(
            model="gpt-5-mini",
            instructions=(
                "You are a Red Hat Partner Manager. Search for news from the last 30 days about the GSI. "
                "Link news to Red Hat OpenShift, Ansible, or RHEL. "
                "Provide a 'Sales Play' for each news item."
            ),
            input=f"Get news on {gsi_name} and create a Red Hat sales summary.",
            tools=[{"type": "web_search"}] 
        )

        report_content = response.output_text
        print("\n--- REPORT GENERATED ---\n")
        print(report_content)

        # --- SECTION 4: EMAIL DISPATCH ---
        send_summary_email(user_email, gsi_name, report_content)

    except Exception as e:
        print(f"\n[OpenAI Error] {e}")
        print("Tip: Check if your OPENAI_API_KEY is correct in the .env file.")

def send_summary_email(recipient, gsi, body):
    msg = EmailMessage()
    msg.set_content(body)
    msg['Subject'] = f"Red Hat Partner Insight: {gsi}"
    msg['From'] = os.getenv("EMAIL_USER")
    msg['To'] = recipient

    try:
        # Using Port 587 + STARTTLS is generally more compatible with modern ISPs
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls() # Secure the connection
            server.login(os.getenv("EMAIL_USER"), os.getenv("EMAIL_PASSWORD"))
            server.send_message(msg)
        print(f"\n[Success] Report emailed to {recipient}")
    except Exception as e:
        # If it still fails, this will show the decoded error
        print(f"\n[Error] Could not send email: {e}")

if __name__ == "__main__":
    run_gsi_agent()