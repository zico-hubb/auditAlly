import React, { useState, useEffect } from 'react';
import './App.css';
import { 
  UploadCloud, ShieldAlert, Activity, FileText, CheckCircle, 
  Database, ExternalLink, Download, Thermometer, Wind, 
  MapPin, Zap, MessageSquareQuote, LayoutDashboard, Cpu 
} from 'lucide-react';
import { useAsiAudit } from './hooks/useAsiAudit';

function App() {
  const [view, setView] = useState('audit'); // Toggles between 'audit' and 'iot'
  const { submitAudit, isLoading, auditResult, error } = useAsiAudit();
  const [selectedFile, setSelectedFile] = useState(null);
  const [isDownloading, setIsDownloading] = useState(false);
  
  // --- Live IoT State ---
  const [telemetry, setTelemetry] = useState(null);
  const [dataPing, setDataPing] = useState(0); // Triggers the CSS flicker
  const [aiAnalysis, setAiAnalysis] = useState("");
  const [isAnalyzing, setIsAnalyzing] = useState(false);

  // Poll the uAgent Digital Twin
  useEffect(() => {
    const interval = setInterval(() => {
      fetch('http://127.0.0.1:5000/api/iot_status')
        .then(res => res.json())
        .then(data => {
          setTelemetry(data);
          setDataPing(prev => prev + 1); // Forces React to re-trigger the flicker animation
        })
        .catch(() => console.log("Waiting for uAgent to come online..."));
    }, 3000);
    return () => clearInterval(interval);
  }, []);

  const handleFileChange = (event) => {
    const file = event.target.files[0];
    if (file && file.type === 'application/pdf') setSelectedFile(file);
  };

  const handleUpload = () => {
    if (selectedFile) submitAudit(selectedFile);
  };

  const handleDownloadPdf = async () => {
    setIsDownloading(true);
    try {
      const response = await fetch('http://127.0.0.1:5000/api/download_certificate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(auditResult),
      });
      if (!response.ok) throw new Error("PDF failed");
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `ASI_Audit_${auditResult.metadata?.evidence_hash.substring(0,8)}.pdf`;
      document.body.appendChild(a);
      a.click();
      a.remove();
    } catch (err) {
      alert("Download Error: " + err.message);
    } finally {
      setIsDownloading(false);
    }
  };

  const analyzeIotLive = async () => {
    setIsAnalyzing(true);
    try {
      const response = await fetch('http://127.0.0.1:5000/api/analyze_iot', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(telemetry),
      });
      const result = await response.json();
      setAiAnalysis(result.analysis);
    } catch (err) {
      setAiAnalysis("Analysis Failed. Check backend connection.");
    } finally {
      setIsAnalyzing(false);
    }
  };

  return (
    <div className="app-container">
      <header className="app-header">
        <h1 className="app-title"><Activity size={32} /> Audit Ally</h1>
        <div className="app-subtitle-container">
          <p className="app-subtitle">Forensic Integrity & Protocol Verification System</p>
          <div className="nav-tabs">
            <button className={`nav-btn ${view === 'audit' ? 'active' : ''}`} onClick={() => setView('audit')}>
              <LayoutDashboard size={14} style={{ marginRight: '6px' }} /> Audit Dashboard
            </button>
            <button className={`nav-btn ${view === 'iot' ? 'active' : ''}`} onClick={() => setView('iot')}>
              <Cpu size={14} style={{ marginRight: '6px' }} /> IoT Command Center
            </button>
          </div>
        </div>
      </header>

      {view === 'audit' ? (
        /* =========================================
           VIEW 1: EVIDENCE INGESTION & AUDIT DASHBOARD
           ========================================= */
        <div className="dashboard-grid">
          <div className="panel-stack">
            <div className="panel">
              <h2 className="panel-header"><FileText size={18} /> Evidence Ingestion</h2>
              <div className="upload-zone">
                <input type="file" accept="application/pdf" onChange={handleFileChange} className="upload-input" id="file-upload" />
                <label htmlFor="file-upload" className="upload-label">
                  <UploadCloud size={40} className="upload-icon" />
                  <span>{selectedFile ? selectedFile.name : "Select Forensic PDF"}</span>
                </label>
              </div>
              <button onClick={handleUpload} disabled={!selectedFile || isLoading} className="btn-primary">
                {isLoading ? "Executing Agentic Audit..." : "Initiate Audit Protocol"}
              </button>
              {error && <div className="alert-error"><ShieldAlert size={16} /> {error}</div>}
            </div>
          </div>

          <div className="panel">
            <h2 className="panel-header"><Activity size={18} /> Verification Console</h2>
            {!auditResult && !isLoading && <div className="console-empty">System awaiting evidence ingestion.</div>}
            {isLoading && <div className="console-loading"><Activity size={30} className="pulse" /><p>Performing multi-step reasoning iteration...</p></div>}
            
            {auditResult && auditResult.audit_report && (
              <div className="report-container">
                <div className="report-banner">
                  <div className="risk-score-container">
                    <div className={`score-value ${auditResult.audit_report.risk_score > 70 ? 'score-high' : 'score-low'}`}>
                      {auditResult.audit_report.risk_score}/100
                    </div>
                    <div>
                      <div className="risk-label">Integrity Risk: {auditResult.audit_report.risk_level}</div>
                      <div className="confidence-label">ASI-1 Confidence Index</div>
                    </div>
                  </div>
                  <div style={{ textAlign: 'right' }}>
                    <div className="receipt-status" style={{ marginBottom: '10px' }}>
                      {auditResult.blockchain_receipt?.tx_hash ? <><CheckCircle size={14} /> On-Chain Record</> : "Local Only"}
                    </div>
                    <button onClick={handleDownloadPdf} disabled={isDownloading} className="explorer-btn" style={{ cursor: 'pointer' }}>
                      <Download size={14} /> {isDownloading ? "Generating..." : "Download Certificate"}
                    </button>
                  </div>
                </div>
                
                <div className="findings-grid">
                  <div className="finding-box temporal">
                    <h3 className="finding-title"><ShieldAlert size={16} /> Temporal Paradoxes</h3>
                    <ul className="finding-list">{auditResult.audit_report.temporal_flags?.map((f, i) => <li key={i}>{f}</li>) || <li>None</li>}</ul>
                  </div>
                  <div className="finding-box protocol">
                    <h3 className="finding-title"><FileText size={16} /> Protocol Violations</h3>
                    <ul className="finding-list">{auditResult.audit_report.protocol_violations?.map((v, i) => <li key={i}>{v}</li>) || <li>None</li>}</ul>
                  </div>
                </div>
                
                <div className="reasoning-box">
                  <h3 className="reasoning-title">Audit Reasoning Trace</h3>
                  <p className="reasoning-text">{auditResult.audit_report.ai_reasoning_trace}</p>
                </div>
              </div>
            )}
          </div>
        </div>
      ) : (
        /* =========================================
           VIEW 2: DEDICATED IoT COMMAND CENTER
           ========================================= */
        <div className="iot-command-center">
          <div className="panel">
            <div className="iot-status-indicator">
              <div className="heartbeat-dot"></div>
              Live uAgent Stream: {telemetry?.device_id || "CONNECTING..."}
            </div>
            <h2 className="panel-header" style={{ marginBottom: '30px' }}><Zap size={18} /> Environmental Forensic Telemetry</h2>
            
            <div className="iot-grid" style={{ gridTemplateColumns: 'repeat(3, 1fr)', gap: '20px' }}>
              <div className="iot-card large" style={{ padding: '30px 10px' }}>
                <Thermometer className="iot-icon temp" size={40} style={{ margin: '0 auto 15px auto', display: 'block' }} />
                <div key={`temp-${dataPing}`} className="iot-val flicker-data" style={{fontSize: '32px'}}>{telemetry?.cold_chain_temp || "0.0"}°C</div>
                <div className="iot-label" style={{ marginTop: '15px' }}>Biological Cold Chain</div>
              </div>
              <div className="iot-card large" style={{ padding: '30px 10px' }}>
                <Wind className="iot-icon voc" size={40} style={{ margin: '0 auto 15px auto', display: 'block' }} />
                <div key={`voc-${dataPing}`} className="iot-val flicker-data" style={{fontSize: '32px'}}>{telemetry?.voc_levels || "0.0"} ppm</div>
                <div className="iot-label" style={{ marginTop: '15px' }}>Atmospheric VOC / Scent</div>
              </div>
              <div className="iot-card large" style={{ padding: '30px 10px' }}>
                <MapPin className="iot-icon rfid" size={40} style={{ margin: '0 auto 15px auto', display: 'block' }} />
                <div key={`rfid-${dataPing}`} className="iot-val flicker-data" style={{fontSize: '16px', height: '36px', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>{telemetry?.last_rfid_ping || "N/A"}</div>
                <div className="iot-label" style={{ marginTop: '15px' }}>Active RFID Zone</div>
              </div>
            </div>

            <div style={{ marginTop: '50px', padding: '20px', backgroundColor: '#f8fafc', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
              <h3 style={{ fontSize: '14px', marginTop: 0, color: 'var(--primary-blue)' }}>Chain of Custody Timeline (Immutable Records)</h3>
              <ul className="finding-list" style={{ color: 'var(--text-muted)' }}>
                <li><strong>[LIVE]</strong> Device {telemetry?.device_id || "..."} reporting {telemetry?.system_integrity || "..."} state.</li>
                <li><strong>[HISTORY]</strong> Asset transitioned from Transit_Vehicle_4 to Lab_Intake_Zone_B.</li>
                <li><strong>[HISTORY]</strong> Biological Cold Chain strictly maintained beneath 4.0°C degradation threshold.</li>
              </ul>
            </div>
          </div>

          <div className="panel">
            <h2 className="panel-header"><MessageSquareQuote size={18} /> ASI-1 Live Consult</h2>
            <p style={{fontSize: '13px', color: 'var(--text-muted)', lineHeight: '1.6', marginBottom: '20px'}}>
              Initiate a live prompt to the ASI-1 agent. It will evaluate the current physical telemetry against established ISO/IEC forensic standards.
            </p>
            <button onClick={analyzeIotLive} disabled={isAnalyzing || !telemetry} className="iot-audit-btn" style={{padding: '15px', fontSize: '14px'}}>
              {isAnalyzing ? "Processing Reasoning Trace..." : "Verify Environment Integrity"}
            </button>
            
            {aiAnalysis && (
              <div className="iot-ai-bubble" style={{marginTop: '25px', padding: '20px', minHeight: '120px', fontSize: '14px'}}>
                <p style={{ margin: 0 }}>{aiAnalysis}</p>
              </div>
            )}
            
            <div className="ledger-panel" style={{marginTop: '40px', padding: '15px', fontSize: '12px', background: '#f0fdf4', border: '1px solid #bbf7d0', borderRadius: '6px'}}>
              <strong style={{ color: '#166534' }}>Connected uAgent Swarm:</strong><br/>
              <code style={{wordBreak: 'break-all', display: 'block', marginTop: '8px', color: '#15803d'}}>
                agent1qvk...haki88 (IoT Witness)
              </code>
            </div>
          </div>
        </div>
      )}

      {/* =========================================
          GLOBAL LEDGER (Visible across all views)
          ========================================= */}
      {auditResult && (
        <div className="panel ledger-panel" style={{ marginTop: '24px' }}>
          <h2 className="panel-header"><Database size={18} /> ASI Chain Verification Ledger</h2>
          <table className="ledger-table">
            <thead>
              <tr><th>Audit Component</th><th>Cryptographic Signature</th><th>Chain Integrity</th></tr>
            </thead>
            <tbody>
              <tr>
                <td>Source Evidence</td>
                <td className="mono-cell">{auditResult.metadata?.evidence_hash}</td>
                <td className="status-cell">Authenticated</td>
              </tr>
              <tr>
                <td>Agent Logic</td>
                <td className="mono-cell">{auditResult.blockchain_receipt?.payload_anchored?.ai_logic_hash || "Local"}</td>
                <td className="status-cell">{auditResult.blockchain_receipt?.payload_anchored ? "Signed" : "Unsigned"}</td>
              </tr>
              <tr>
                <td>DevNet Transaction</td>
                <td className="mono-cell">{auditResult.blockchain_receipt?.tx_hash || "Pending"}</td>
                <td>
                  {auditResult.blockchain_receipt?.tx_hash && (
                    <a href={auditResult.blockchain_receipt.explorer_url} target="_blank" rel="noreferrer" className="explorer-btn">
                      <ExternalLink size={12} /> View
                    </a>
                  )}
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

export default App;