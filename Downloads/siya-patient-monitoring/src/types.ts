export type RiskLevel = 'LOW' | 'MEDIUM' | 'HIGH';

export interface Vital {
  name: string;
  value: string | number;
  unit?: string;
  status: 'Normal' | 'Stable' | 'Elevated' | 'Critical' | 'Fluctuating';
  trend?: 'up' | 'down' | 'stable';
  icon: string;
  color: string;
}

export interface Alert {
  id: string;
  type: string;
  message: string;
  time: string;
  status: 'new' | 'resolved' | 'pending';
  severity: 'low' | 'medium' | 'high';
}

export interface Medication {
  name: string;
  dosage: string;
  frequency: string;
  lastAdmin: string;
}

export interface HistoryEvent {
  id: string;
  date: string;
  title: string;
  description: string;
  type: 'info' | 'warning' | 'critical';
}

export interface Patient {
  id: string;
  name: string;
  age: number;
  room: string;
  risk: RiskLevel;
  status: string;
  admissionDate: string;
  primarySubstance?: string;
  avatar: string;
  vitals: Vital[];
  medications: Medication[];
  history: HistoryEvent[];
  notes: {
    author: string;
    role: string;
    content: string;
    date: string;
    avatar: string;
  };
  stats: {
    daysInTreatment: number;
    lastSync: string;
    mood: string;
    sponsorStatus: string;
  };
}
