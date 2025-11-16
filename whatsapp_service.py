"""
WhatsApp Reminder Service (Stub for Twilio API)
"""
import os
from datetime import datetime


def send_whatsapp_reminder(to_phone: str, message: str) -> bool:
    """
    Send a WhatsApp message reminder.
    
    Args:
        to_phone: Phone number in E.164 format (e.g., +1234567890)
        message: Message content to send
    
    Returns:
        bool: True if sent successfully (or simulated), False otherwise
    
    To use real WhatsApp sending via Twilio:
    1. Set environment variables:
       - TWILIO_ACCOUNT_SID
       - TWILIO_AUTH_TOKEN
       - TWILIO_WHATSAPP_FROM (e.g., 'whatsapp:+14155238886')
    2. Install twilio: pip install twilio
    3. Uncomment the Twilio code below
    """
    
    sid = os.getenv("TWILIO_ACCOUNT_SID")
    token = os.getenv("TWILIO_AUTH_TOKEN")
    whatsapp_from = os.getenv("TWILIO_WHATSAPP_FROM")
    
    if not (sid and token and whatsapp_from):
        # Simulate sending for demo purposes
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] 📱 SIMULATED WHATSAPP MESSAGE")
        print(f"   To: {to_phone}")
        print(f"   Message: {message}")
        print(f"   Status: Would be sent via Twilio if credentials were configured")
        return True
    
    # Uncomment below to use real Twilio WhatsApp API
    """
    try:
        from twilio.rest import Client
        client = Client(sid, token)
        
        message_obj = client.messages.create(
            from_=whatsapp_from,
            to=f"whatsapp:{to_phone}",
            body=message
        )
        
        print(f"[WhatsApp] Message sent successfully. SID: {message_obj.sid}")
        return True
    except Exception as e:
        print(f"[WhatsApp ERROR] Failed to send message: {e}")
        return False
    """
    
    return True


def send_medication_reminder(patient_name: str, patient_phone: str, medication_name: str, dosage: str, time: str) -> bool:
    """
    Send a medication reminder to a patient.
    
    Args:
        patient_name: Name of the patient
        patient_phone: Patient's phone number (E.164 format)
        medication_name: Name of the medication
        dosage: Dosage information
        time: Scheduled time for the medication
    
    Returns:
        bool: True if reminder sent successfully
    """
    message = f"""
🏥 MedMate Medication Reminder

Hello {patient_name}!

It's time to take your medication:
💊 {medication_name}
📊 Dosage: {dosage}
⏰ Scheduled time: {time}

Please remember to mark this dose in your MedMate app after taking it.

Stay healthy! 🌟
""".strip()
    
    return send_whatsapp_reminder(patient_phone, message)


# Example usage (for testing)
if __name__ == "__main__":
    # Test with simulated sending
    send_medication_reminder(
        patient_name="John Doe",
        patient_phone="+1234567890",
        medication_name="Aspirin",
        dosage="100mg",
        time="08:00 AM"
    )
