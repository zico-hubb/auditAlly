import requests
import json
from fpdf import FPDF

def create_dummy_pdf(filename="dummy_forensic_log.pdf"):
    """
    Generates a fake forensic log with intentional Chain of Custody (CoC) 
    and protocol violations for the ASI-1 model to catch.
    """
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    
    # Header
    pdf.cell(200, 10, txt="FORENSIC EVIDENCE LOG - CASE #402", ln=True, align='C')
    pdf.cell(200, 10, txt="---------------------------------------------------", ln=True, align='C')
    
    # Collection Details
    pdf.cell(200, 10, txt="Item: Blood Swab (DNA)", ln=True)
    pdf.cell(200, 10, txt="Collected By: Officer Kelvin", ln=True)
    pdf.cell(200, 10, txt="Time of Collection: 14:00 EAT", ln=True)  # 2:00 PM
    pdf.cell(200, 10, txt="", ln=True)
    
    # Laboratory Receipt (Injecting Errors Here)
    pdf.cell(200, 10, txt="LABORATORY RECEIPT", ln=True)
    pdf.cell(200, 10, txt="Received By: Lab Tech Peter", ln=True)
    
    # TRAP 1: Received BEFORE it was collected (Temporal Paradox)
    pdf.cell(200, 10, txt="Time of Receipt: 13:30 EAT", ln=True)  
    
    # TRAP 2: Biological protocol violation
    pdf.cell(200, 10, txt="Storage Note: Placed in unsealed plastic at room temperature.", ln=True) 
    
    # Save the PDF
    pdf.output(filename)
    return filename

def test_api_pipeline():
    """
    Sends the generated PDF to your local Audit Ally Flask server.
    """
    pdf_file = create_dummy_pdf()
    url = "http://127.0.0.1:5000/api/audit"
    
    print(f"📄 Generated dummy report: '{pdf_file}'.")
    print("🚀 Sending to Audit Ally API... (Waiting for ASI-1 to perform its reasoning)\n")
    
    # Open the file in binary read mode
    with open(pdf_file, "rb") as f:
        # Prepare the multipart form-data payload
        files = {"file": (pdf_file, f, "application/pdf")}
        try:
            # Send the POST request to Flask
            response = requests.post(url, files=files)
            
            print(f"✅ Status Code: {response.status_code}")
            print("📊 Full JSON Response from Backend:\n")
            
            # Print the parsed JSON response beautifully
            try:
                print(json.dumps(response.json(), indent=4))
            except json.JSONDecodeError:
                print("Failed to decode JSON. Raw response:")
                print(response.text)
                
        except requests.exceptions.ConnectionError:
            print("❌ Error: Could not connect to the Flask server.")
            print("Make sure you have your Flask app running in another terminal window!")

if __name__ == "__main__":
    test_api_pipeline()