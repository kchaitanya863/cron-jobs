import requests
from bs4 import BeautifulSoup
import os # A more secure way to handle secrets

def get_perm_processing_times():
    """
    Scrapes the DOL website for the latest PERM processing times.
    """
    url = "https://flag.dol.gov/processingtimes"
    headers = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.114 Safari/537.36"}
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()  # Raises an HTTPError for bad responses (4xx or 5xx)
    except requests.exceptions.RequestException as e:
        print(f"Error fetching URL: {e}")
        return None

    soup = BeautifulSoup(response.text, 'html.parser')
    
    perm_info = {}
    as_of_date = "N/A"
    tables = soup.find_all('table')
    
    # Find the PERM Processing Times table
    for table in tables:
        caption = table.find('caption')
        if caption and 'PERM Processing Times' in caption.text:
            if '(as of' in caption.text:
                as_of_date = caption.text.split('(as of')[1].strip().replace(')', '')
            
            rows = table.find_all('tr')
            for row in rows:
                # Find all th and td elements in the row
                cols = row.find_all(['th', 'td'])
                if len(cols) == 2:
                    key = cols[0].text.strip()
                    value = cols[1].text.strip()
                    perm_info[key] = value
    
    return perm_info, as_of_date

def format_slack_message(perm_data, date):
    """
    Formats the scraped data into a Slack-friendly message.
    """
    if not perm_data:
        return "Could not retrieve PERM processing times."

    # Header of the message
    message = f"📊 *PERM Processing Times (as of {date})*\n\n"
    
    # Body of the message
    for key, value in perm_data.items():
        # Make the key bold for better readability
        message += f"• *{key}:* {value}\n"
        
    return message

def send_to_slack(message, webhook_url):
    """
    Sends the formatted message to a Slack webhook URL.
    """
    # --- IMPORTANT ---
    # Check if the webhook URL is still the placeholder
    if "YOUR_SLACK_WEBHOOK_URL_HERE" in webhook_url or not webhook_url:
        print("❗️ Please replace 'YOUR_SLACK_WEBHOOK_URL_HERE' with your actual Slack webhook URL.")
        print("\n--- Message Not Sent ---\n")
        print(message)
        return

    payload = {"text": message}
    
    try:
        response = requests.post(webhook_url, json=payload)
        response.raise_for_status() # Check for errors
        print("✅ Message sent to Slack successfully!")
    except requests.exceptions.RequestException as e:
        print(f"❌ Error sending message to Slack: {e}")


if __name__ == "__main__":
    # --- WEBHOOK PLACEHOLDER ---
    # For better security, consider setting this as an environment variable
    # For now, replace the placeholder text with your actual URL
    SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL")
    
    # You can also get it from an environment variable like this:
    # SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL", "YOUR_SLACK_WEBHOOK_URL_HERE")
    
    # 1. Get the data
    perm_times, report_date = get_perm_processing_times()
    
    # 2. Format the message
    if perm_times:
        slack_message = format_slack_message(perm_times, report_date)
        
        # 3. Send the message to Slack
        send_to_slack(slack_message, SLACK_WEBHOOK_URL)
    else:
        print("Could not generate Slack message because data fetching failed.")
