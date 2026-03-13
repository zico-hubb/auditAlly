import { useState } from 'react';
import axios from 'axios';

export const useAsiAudit = () => {
  const [isLoading, setIsLoading] = useState(false);
  const [auditResult, setAuditResult] = useState(null);
  const [error, setError] = useState(null);

  const submitAudit = async (file) => {
    setIsLoading(true);
    setError(null);
    setAuditResult(null);

    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await axios.post('http://127.0.0.1:5000/api/audit', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      setAuditResult(response.data);
    } catch (err) {
      setError(
        err.response?.data?.message || 'Failed to connect to the Audit Ally server. Is Flask running?'
      );
    } finally {
      setIsLoading(false);
    }
  };

  return { submitAudit, isLoading, auditResult, error };
};