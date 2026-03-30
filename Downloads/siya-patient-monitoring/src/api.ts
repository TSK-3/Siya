/**
 * API Client for Siya Patient Monitoring
 * Connects frontend to FastAPI backend
 */

const API_BASE_URL = '/api';

// ── Helper ─────────────────────────────────────────────────

async function apiFetch<T>(
  path: string,
  options?: RequestInit
): Promise<{ data?: T; error?: string }> {
  try {
    const res = await fetch(`${API_BASE_URL}${path}`, {
      headers: { 'Content-Type': 'application/json', ...options?.headers },
      ...options,
    });
    if (!res.ok) {
      const detail = await res.text();
      return { error: `HTTP ${res.status}: ${detail}` };
    }
    const data = await res.json();
    return { data };
  } catch (err: any) {
    return { error: err.message || 'Network error' };
  }
}

// ── Patients ───────────────────────────────────────────────

export async function fetchPatients() {
  return apiFetch<any[]>('/patients/');
}

export async function fetchPatient(patientId: string | number) {
  return apiFetch<any>(`/patients/${patientId}`);
}

// ── Vitals ─────────────────────────────────────────────────

export interface VitalReading {
  id: number;
  patient_id: number;
  timestamp: string;
  hr: number;
  spo2: number;
  temperature: number;
  tremor: number;
  bp: number;
  sweat: number;
  anomaly_score: number;
  is_anomaly: boolean;
  is_motion: boolean;
}

export async function fetchVitals(patientId: string | number, limit = 60) {
  return apiFetch<VitalReading[]>(`/vitals/history/${patientId}?limit=${limit}`);
}

// ── Alerts ─────────────────────────────────────────────────

export interface AlertData {
  id: string;
  type: string;
  message: string;
  time: string;
  timestamp: string | null;
  status: 'new' | 'resolved';
  severity: 'high' | 'medium';
  alert_type: string;
}

export async function fetchAlerts(patientId: string | number) {
  return apiFetch<AlertData[]>(`/alerts/${patientId}`);
}

export async function sendSMS(patientId: number, message?: string) {
  return apiFetch<{ status: string; to: string; message: string }>(
    '/alerts/send-sms',
    {
      method: 'POST',
      body: JSON.stringify({ patient_id: patientId, message }),
    }
  );
}

export async function makeCall(patientId: number) {
  return apiFetch<{ status: string; to: string }>(
    '/alerts/make-call',
    {
      method: 'POST',
      body: JSON.stringify({ patient_id: patientId }),
    }
  );
}

export async function triggerEmergency(patientId: number, reason?: string) {
  return apiFetch<{ status: string; results: any; to: string }>(
    '/alerts/emergency',
    {
      method: 'POST',
      body: JSON.stringify({
        patient_id: patientId,
        reason: reason || 'Emergency button pressed by staff',
      }),
    }
  );
}
