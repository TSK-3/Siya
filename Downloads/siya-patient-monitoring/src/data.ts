import { Patient, Alert } from './types';

export const MOCK_PATIENTS: Patient[] = [
  {
    id: '1',
    name: 'Ravi Kumar',
    age: 28,
    room: '4A',
    risk: 'HIGH',
    status: 'STABLE - RECOVERY PHASE 1',
    admissionDate: 'OCT 12, 2023',
    primarySubstance: 'OPIOIDS (FENTANYL)',
    avatar: '',
    vitals: [
      { name: 'BLOOD PRESSURE', value: '138/92', status: 'Elevated', icon: 'Droplets', color: 'text-orange-600' },
      { name: 'HEART RATE', value: 94, unit: 'BPM', status: 'Normal', icon: 'Heart', color: 'text-green-600' },
      { name: 'TREMOR', value: 2.4, status: 'Normal', icon: 'Zap', color: 'text-yellow-600' },
      { name: 'SPO2', value: 97, unit: '%', status: 'Stable', icon: 'Wind', color: 'text-blue-600' },
      { name: 'SKIN TEMP', value: 38.1, unit: '°C', status: 'Elevated', icon: 'Thermometer', color: 'text-orange-600' },
    ],
    medications: [
      { name: 'Buprenorphine', dosage: '8mg', frequency: 'Twice daily', lastAdmin: '2 hours ago' },
      { name: 'Multivitamin', dosage: '1 tablet', frequency: 'Morning', lastAdmin: '4 hours ago' },
      { name: 'Melatonin', dosage: '5mg', frequency: 'Nightly', lastAdmin: '12 hours ago' },
    ],
    history: [
      { id: 'h1', date: 'OCT 28, 2023', title: 'Heart Rate Stability', description: 'Resting HR stabilized between 60-75 BPM.', type: 'info' },
      { id: 'h2', date: 'OCT 22, 2023', title: 'Sage Sanctuary Transition', description: 'Moved to recovery wing for focused therapy.', type: 'info' },
      { id: 'h3', date: 'OCT 15, 2023', title: 'Initial Detox Protocol', description: 'Started supervised 7-day protocol.', type: 'info' },
      { id: 'h4', date: 'OCT 12, 2023', title: 'Intake & Assessment', description: 'Classified as High Risk upon entry.', type: 'critical' },
    ],
    notes: {
      author: 'Dr. Meera Nair',
      role: 'Attending Physician',
      content: 'Patient continues to show remarkable resilience. Vitals are stabilizing within the target range for Phase 1. Recommend moving to supervised social engagement sessions next week.',
      date: 'OCT 30, 2023',
      avatar: 'https://lh3.googleusercontent.com/aida-public/AB6AXuDMMLBklmLOAB4XRimCeaWedtgKHfiQbDdGUA5NHhVGT09n_tE_AkzDZCCEj9srwUHNzJSzdvzCPTKVETRLgLnBLm1hXK49Mb6tj7FE5VPS9h6I1r7Pqaj42EYwlXKAP9NANxBdAXADux2yP9LmP3Z7ZH9RlR7bkn6Jmin4ibR5PVTmjmv8FCMrT0DMiAfmdJqHCHm85Ssrai-GETYej_hMBlePwKu0nA2wtJhErVKjeekAnTes5t-PiZtA-UjwVmv1BdtigMKN0H1U',
    },
    stats: {
      daysInTreatment: 18,
      lastSync: 'Just Now',
      mood: 'Stable/Positive',
      sponsorStatus: 'Verified',
    }
  },
  {
    id: '2',
    name: 'Priya M.',
    age: 31,
    room: '2B',
    risk: 'LOW',
    status: 'STABLE - PHASE 2 RECOVERY',
    admissionDate: 'NOV 2, 2023',
    primarySubstance: 'ALCOHOL (SEVERE)',
    avatar: '',
    vitals: [
      { name: 'BLOOD PRESSURE', value: '118/78', status: 'Normal', icon: 'Droplets', color: 'text-green-600' },
      { name: 'HEART RATE', value: 72, unit: 'BPM', status: 'Normal', icon: 'Heart', color: 'text-green-600' },
      { name: 'TREMOR', value: 0.8, status: 'Normal', icon: 'Zap', color: 'text-green-600' },
      { name: 'SPO2', value: 99, unit: '%', status: 'Stable', icon: 'Wind', color: 'text-blue-600' },
      { name: 'SKIN TEMP', value: 36.6, unit: '°C', status: 'Normal', icon: 'Thermometer', color: 'text-green-600' },
    ],
    medications: [
      { name: 'Diazepam', dosage: '5mg', frequency: 'Once daily', lastAdmin: 'Just Now' },
    ],
    history: [],
    notes: {
      author: 'Dr. Meera Nair',
      role: 'Attending Physician',
      content: 'Patient successfully completed detox and showed high cognitive engagement.',
      date: 'NOV 12, 2023',
      avatar: 'https://images.unsplash.com/photo-1559839734-2b71f153678f?w=150&h=150&fit=crop',
    },
    stats: {
      daysInTreatment: 12,
      lastSync: 'Just Now',
      mood: 'Improving',
      sponsorStatus: 'Verified',
    }
  },
  {
    id: '3',
    name: 'Arjun S.',
    age: 34,
    room: '6C',
    risk: 'MEDIUM',
    status: 'OBSERVATION - RECOVERY PHASE 1',
    admissionDate: 'OCT 25, 2023',
    primarySubstance: 'STIMULANTS (METHAMPHETAMINE)',
    avatar: '',
    vitals: [
      { name: 'BLOOD PRESSURE', value: '124/84', status: 'Normal', icon: 'Droplets', color: 'text-green-600' },
      { name: 'HEART RATE', value: 82, unit: 'BPM', status: 'Normal', icon: 'Heart', color: 'text-green-600' },
      { name: 'TREMOR', value: 1.5, status: 'Normal', icon: 'Zap', color: 'text-yellow-600' },
      { name: 'SPO2', value: 96, unit: '%', status: 'Stable', icon: 'Wind', color: 'text-blue-600' },
      { name: 'SKIN TEMP', value: 37.2, unit: '°C', status: 'Normal', icon: 'Thermometer', color: 'text-green-600' },
    ],
    medications: [],
    history: [],
    notes: {
      author: 'Dr. Miller',
      role: 'Attending Physician',
      content: 'Patient showing resilience in daily group sessions. Focus on morning meditation consistency.',
      date: 'NOV 01, 2023',
      avatar: 'https://images.unsplash.com/photo-1612349317150-e413f6a5b16d?w=150&h=150&fit=crop',
    },
    stats: {
      daysInTreatment: 21,
      lastSync: '5 mins ago',
      mood: 'Fluctuating',
      sponsorStatus: 'Awaiting',
    }
  }
];

export const MOCK_ALERTS: Alert[] = [
  { id: 'a1', type: 'SpO2', message: 'SpO2 dropped to 91%', time: '14:22', status: 'new', severity: 'high' },
  { id: 'a2', type: 'Skin temp', message: 'Skin temp elevated: 38.1°C', time: '14:15', status: 'new', severity: 'medium' },
  { id: 'a3', type: 'Seizure', message: 'Seizure risk detected', time: '13:58', status: 'new', severity: 'high' },
  { id: 'a4', type: 'Heart Rate', message: 'Heart rate spike detected', time: '13:40', status: 'new', severity: 'medium' },
  { id: 'a5', type: 'Emergency', message: 'Emergency button pressed', time: '12:30', status: 'resolved', severity: 'high' },
];
