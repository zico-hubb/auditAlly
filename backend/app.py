import os
import fitz  # PyMuPDF
import io
import json # Added for IoT state reading
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename
from fpdf import FPDF

# Import our custom services
from services.asi_service import asi_service
from services.file_service import get_file_hash, generate_logic_hash
from services.chain_service import chain_service

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}}) 

ALLOWED_EXTENSIONS = {'pdf'}

def allowed_file(filename: str) -> bool:
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_text_from_pdf(file_stream) -> str:
    text = ""
    with fitz.open(stream=file_stream.read(), filetype="pdf") as doc:
        for page in doc:
            text += page.get_text()
    file_stream.seek(0) 
    return text

@app.route('/api/audit', methods=['POST'])
def perform_audit():
    if 'file' not in request.files:
        return jsonify({"status": "error", "message": "No file uploaded"}), 400
    
    file = request.files['file']
    if file.filename == '' or not allowed_file(file.filename):
        return jsonify({"status": "error", "message": "Invalid file. Please upload a PDF."}), 415

    try:
        filename = secure_filename(file.filename)
        
        # 1. Extract and Hash
        report_text = extract_text_from_pdf(file)
        file_hash = get_file_hash(file)
        
        # 2. ASI-1 Agentic Audit
        audit_result = asi_service.analyze_forensic_report(report_text)
        if "error" in audit_result:
            return jsonify({"status": "error", "message": audit_result["error"]}), 502

        # 3. Hash the AI's Logic for Trust Verification
        logic_hash = generate_logic_hash(audit_result.get("ai_reasoning_trace", ""))

        # 4. Anchor to ASI Chain DevNet
        chain_receipt = chain_service.anchor_audit(
            file_hash=file_hash,
            risk_score=audit_result.get("risk_score", 0),
            logic_hash=logic_hash
        )

        # 5. Final Payload
        return jsonify({
            "status": "success",
            "metadata": {
                "filename": filename,
                "evidence_hash": file_hash,
            },
            "blockchain_receipt": chain_receipt,
            "audit_report": audit_result
        }), 200

    except Exception as e:
        return jsonify({"status": "error", "message": f"Server error: {str(e)}"}), 500


@app.route('/api/download_certificate', methods=['POST'])
def download_certificate():
    try:
        data = request.json
        
        # Initialize PDF
        pdf = FPDF()
        pdf.add_page()
        
        # Header
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(200, 10, txt="AUDIT ALLY - OFFICIAL CERTIFICATE OF VERIFICATION", ln=True, align='C')
        pdf.ln(10)
        
        # Risk Score & Status
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(200, 10, txt=f"Risk Score: {data['audit_report']['risk_score']}/100", ln=True)
        pdf.cell(200, 10, txt=f"Risk Level: {data['audit_report']['risk_level']}", ln=True)
        pdf.ln(5)
        
        # Blockchain Details
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(200, 10, txt="Blockchain Ledger (ASI Dorado Testnet):", ln=True)
        pdf.set_font("Courier", size=10)
        pdf.cell(200, 8, txt=f"Evidence Hash: {data['metadata'].get('evidence_hash', 'N/A')}", ln=True)
        pdf.cell(200, 8, txt=f"AI Logic Hash: {data.get('blockchain_receipt', {}).get('payload_anchored', {}).get('ai_logic_hash', 'N/A')}", ln=True)
        pdf.cell(200, 8, txt=f"Tx Signature:  {data.get('blockchain_receipt', {}).get('tx_hash', 'N/A')}", ln=True)
        pdf.ln(10)
        
        # Reasoning Trace
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(200, 10, txt="Agentic Reasoning Trace:", ln=True)
        pdf.set_font("Arial", size=10)
        
        # Clean text to prevent FPDF latin-1 encoding crashes
        safe_text = data['audit_report']['ai_reasoning_trace'].encode('latin-1', 'replace').decode('latin-1')
        pdf.multi_cell(0, 7, txt=safe_text)
        
        # Output to a bytes buffer
        pdf_buffer = io.BytesIO()
        pdf_str = pdf.output(dest='S')
        pdf_buffer.write(pdf_str.encode('latin-1'))
        pdf_buffer.seek(0)
        
        return send_file(
            pdf_buffer, 
            as_attachment=True, 
            download_name="Audit_Certificate.pdf", 
            mimetype='application/pdf'
        )
    except Exception as e:
        return jsonify({"status": "error", "message": f"PDF generation failed: {str(e)}"}), 500

# --- NEW: IoT uAgent Integration Endpoints ---

@app.route('/api/iot_status', methods=['GET'])
def get_iot_status():
    """Reads the latest state from the IoT uAgent Digital Twin file."""
    try:
        with open("iot_state.json", "r") as f:
            return jsonify(json.load(f))
    except:
        return jsonify({
            "cold_chain_temp": 0.0, 
            "voc_levels": 0.0, 
            "device_id": "OFFLINE", 
            "last_rfid_ping": "N/A",
            "system_integrity": "UNKNOWN"
        })

@app.route('/api/analyze_iot', methods=['POST'])
def analyze_iot():
    """Allows ASI-1 to perform real-time reasoning on live telemetry data."""
    telemetry = request.json
    
    # Highly Structured Prompt for Real-Time Sensor Analysis
    iot_prompt = f"""
    <role>Forensic IoT Sensor Auditor</role>
    <task>Analyze live telemetry for anomalies against legal forensic standards.</task>
    <data>
    - Device: {telemetry.get('device_id')}
    - Temperature: {telemetry.get('cold_chain_temp')}C
    - VOC Baseline: {telemetry.get('voc_levels')} ppm
    - Last Known RFID Ping: {telemetry.get('last_rfid_ping')}
    </data>
    <standard_check>
    - Biologicals: Must be < 4.0C to prevent DNA degradation (STR profiling requirement).
    - Arson/Toxicology: VOC levels > 50ppm indicate potential accelerant presence or contamination.
    </standard_check>
    <instruction>Provide a concise, one-sentence clinical verdict on data viability.</instruction>
    """
    
    try:
        # Utilizing the existing ASI service for reasoning
        response = asi_service.execute_asi_call([{"role": "user", "content": iot_prompt}])
        return jsonify({"analysis": response})
    except Exception as e:
        return jsonify({"analysis": f"Critical AI Reasoning Error: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)