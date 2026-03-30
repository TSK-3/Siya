import React, { useState, useMemo, useEffect, useCallback } from 'react';
import * as api from './api';
import { 
  Users, 
  Bell, 
  BarChart3, 
  Settings, 
  HelpCircle, 
  LogOut, 
  AlertTriangle, 
  Heart, 
  Wind, 
  Thermometer, 
  Activity, 
  Zap, 
  Droplets,
  Plus,
  Printer,
  Calendar,
  User,
  MessageSquare,
  Phone,
  ChevronRight,
  Timer,
  RefreshCw,
  Smile,
  ShieldCheck,
  FileText,
  DoorOpen,
  Cake,
  BriefcaseMedical,
  Eye,
  EyeOff,
  ArrowRight,
  X
} from 'lucide-react';
import { 
  AreaChart, 
  Area, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer,
  LineChart,
  Line
} from 'recharts';
import { motion, AnimatePresence } from 'motion/react';
import { cn } from './lib/utils';
import { MOCK_PATIENTS, MOCK_ALERTS } from './data';
import { Patient, RiskLevel } from './types';

const Sidebar = ({ activeTab, onTabChange, isOpen, onClose, onLogout, onAssignSponsor }: { activeTab: string, onTabChange: (tab: string) => void, isOpen: boolean, onClose: () => void, onLogout: () => void, onAssignSponsor: () => void }) => {
  const navItems = [
    { id: 'patients', icon: Users, label: 'Patients' },
    { id: 'alerts', icon: Bell, label: 'Alerts' },
    { id: 'analytics', icon: BarChart3, label: 'Analytics' },
    { id: 'settings', icon: Settings, label: 'Settings' },
  ];

  return (
    <>
      {/* Mobile Overlay */}
      {isOpen && (
        <div 
          className="fixed inset-0 bg-black/50 z-40 lg:hidden backdrop-blur-sm transition-opacity"
          onClick={onClose}
        />
      )}
      
      <aside className={cn(
        "w-72 h-screen fixed left-0 top-0 bg-surface-container-low flex flex-col z-50 transition-transform duration-300 lg:translate-x-0",
        isOpen ? "translate-x-0" : "-translate-x-full"
      )}>
        <div className="p-8 mb-4 flex justify-between items-center">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-primary-dim flex items-center justify-center shadow-lg shadow-primary/20">
              <ShieldCheck className="text-white w-6 h-6" />
            </div>
            <div>
              <h2 className="text-lg font-bold tracking-tight">Medical Staff</h2>
              <p className="text-xs text-on-surface-variant">Shift A - East Wing</p>
            </div>
          </div>
          <button onClick={onClose} className="lg:hidden p-2 text-on-surface-variant hover:bg-surface-container rounded-full">
            <ChevronRight className="w-5 h-5 rotate-180" />
          </button>
        </div>

        <nav className="px-4 space-y-1">
          {navItems.map((item) => (
            <button
              key={item.id}
              onClick={() => {
                onTabChange(item.id);
                onClose();
              }}
              className={cn(
                "w-full flex items-center gap-4 px-6 py-3 rounded-full transition-all duration-200 text-sm font-medium",
                activeTab === item.id 
                  ? "bg-white text-primary shadow-sm" 
                  : "text-on-surface-variant hover:bg-surface-container-highest/50"
              )}
            >
              <item.icon className="w-5 h-5" />
              {item.label}
            </button>
          ))}
        </nav>

        <div className="p-8 space-y-4">
          <button 
            onClick={onAssignSponsor}
            className="w-full bg-primary text-white rounded-full py-3 px-6 flex items-center justify-center gap-2 shadow-lg shadow-primary/20 font-bold text-sm hover:scale-[1.02] active:scale-95 transition-all"
          >
            <Plus className="w-4 h-4" />
            Assign Sponsor
          </button>
          <div className="space-y-1">
            <button className="w-full flex items-center gap-3 px-2 py-2 text-sm text-on-surface-variant hover:text-primary transition-colors">
              <HelpCircle className="w-4 h-4" />
              Support
            </button>
            <button 
              onClick={onLogout}
              className="w-full flex items-center gap-3 px-2 py-2 text-sm text-on-surface-variant hover:text-primary transition-colors"
            >
              <LogOut className="w-4 h-4" />
              Logout
            </button>
          </div>
        </div>
      </aside>
    </>
  );
};

const TopBar = ({ title, onEmergency, onMenuClick, emergencyLoading }: { title: string, onEmergency: () => void, onMenuClick: () => void, emergencyLoading?: boolean }) => {
  return (
    <header className="fixed top-0 right-0 left-0 lg:left-72 h-20 bg-white/80 backdrop-blur-md z-30 px-4 md:px-8 flex items-center justify-between transition-all duration-300">
      <div className="flex items-center gap-4 md:gap-8">
        <button 
          onClick={onMenuClick}
          className="lg:hidden p-2 text-on-surface-variant hover:bg-surface-container rounded-full"
        >
          <Activity className="w-6 h-6" />
        </button>
        <span className="text-2xl font-black text-primary tracking-tighter hidden sm:inline">SIYA</span>
        <h1 className="text-lg md:text-xl font-bold tracking-tight text-on-surface truncate max-w-[150px] sm:max-w-none">{title}</h1>
      </div>
      <div className="flex items-center gap-2 md:gap-6">
        <button 
          onClick={onEmergency}
          disabled={emergencyLoading}
          className="bg-error text-white px-4 md:px-6 py-2 md:py-2.5 rounded-full font-bold text-xs md:text-sm shadow-lg shadow-error/20 hover:bg-error/90 transition-all active:scale-95 disabled:opacity-50"
        >
          {emergencyLoading ? 'Sending...' : 'Emergency'}
        </button>
        <button 
          className="p-2 text-on-surface-variant hover:bg-surface-container rounded-full transition-colors relative"
        >
          <Bell className="w-5 h-5 md:w-6 h-6" />
          <span className="absolute top-2 right-2 w-2 h-2 bg-error rounded-full border-2 border-white"></span>
        </button>
        <div className="flex items-center gap-3 pl-2 md:pl-4">
          <div className="text-right hidden sm:block">
            <p className="text-sm font-bold">Dr. Meera Nair</p>
            <p className="text-[10px] text-on-surface-variant font-medium uppercase tracking-wider">Attending Physician</p>
          </div>
          <img 
            src="https://lh3.googleusercontent.com/aida-public/AB6AXuDMMLBklmLOAB4XRimCeaWedtgKHfiQbDdGUA5NHhVGT09n_tE_AkzDZCCEj9srwUHNzJSzdvzCPTKVETRLgLnBLm1hXK49Mb6tj7FE5VPS9h6I1r7Pqaj42EYwlXKAP9NANxBdAXADux2yP9LmP3Z7ZH9RlR7bkn6Jmin4ibR5PVTmjmv8FCMrT0DMiAfmdJqHCHm85Ssrai-GETYej_hMBlePwKu0nA2wtJhErVKjeekAnTes5t-PiZtA-UjwVmv1BdtigMKN0H1U" 
            alt="Profile" 
            className="w-8 h-8 md:w-10 h-10 rounded-full object-cover border-2 border-primary-container"
            loading="lazy"
            width={40}
            height={40}
            referrerPolicy="no-referrer"
          />
        </div>
      </div>
    </header>
  );
};

const VitalCard = ({ vital }: any) => {
  const Icon = {
    Heart, Wind, Thermometer, Activity, Zap, Droplets
  }[vital.icon] || Activity;

  return (
    <div className="bg-white p-6 rounded-3xl shadow-sm flex flex-col justify-between aspect-square">
      <div className="flex justify-between items-start">
        <div>
          <p className="text-[10px] font-bold uppercase tracking-widest text-on-surface-variant mb-1">{vital.name}</p>
          <div className="flex items-baseline gap-1">
            <span className={cn("text-4xl font-black tracking-tighter", vital.name === 'Blood Pressure' && "text-2xl")}>{vital.value}</span>
            {vital.unit && <span className="text-sm font-bold text-on-surface-variant">{vital.unit}</span>}
          </div>
        </div>
        <div className={cn("p-2 rounded-xl bg-surface-container", vital.color)}>
          <Icon className="w-5 h-5" />
        </div>
      </div>
      <div className="flex items-center gap-2">
        <div className={cn(
          "w-2 h-2 rounded-full",
          vital.status === 'Normal' || vital.status === 'Stable' ? "bg-green-500" : 
          vital.status === 'Elevated' ? "bg-orange-500" : "bg-red-500"
        )}></div>
        <span className="text-xs font-bold text-on-surface-variant">{vital.status} Range</span>
      </div>
    </div>
  );
};

const Dashboard = ({ patients, onSelectPatient, onSMS, onCall, smsLoading, callLoading }: { patients: Patient[], onSelectPatient: (p: Patient) => void, onSMS?: (id: string) => void, onCall?: (id: string) => void, smsLoading?: boolean, callLoading?: boolean }) => {
  const [selectedId, setSelectedId] = useState(patients[0].id);
  const selectedPatient = useMemo(() => patients.find(p => p.id === selectedId) || patients[0], [selectedId, patients]);

  const hrvData = [
    { time: '0s', value: 15 }, { time: '1s', value: 25 }, { time: '2s', value: 10 },
    { time: '3s', value: 35 }, { time: '4s', value: 20 }, { time: '5s', value: 45 },
    { time: '6s', value: 15 }, { time: '7s', value: 30 }, { time: '8s', value: 10 },
  ];

  return (
    <div className="space-y-8">
      {/* Patient Selection Row */}
      <div className="flex gap-4 overflow-x-auto pb-4 no-scrollbar">
        {patients.map((p) => (
          <button
            key={p.id}
            onClick={() => setSelectedId(p.id)}
            className={cn(
              "flex-shrink-0 flex items-center gap-4 p-4 rounded-3xl transition-all duration-300 border-2",
              selectedId === p.id 
                ? "bg-white border-primary shadow-lg scale-[1.02]" 
                : "bg-surface-container-lowest border-transparent hover:bg-surface-container-highest/50"
            )}
          >
            <div className="relative w-12 h-12 flex-shrink-0 flex items-center justify-center rounded-full bg-primary-container text-primary font-black text-sm border-2 border-white shadow-sm">
              {p.name.split(' ').map(n => n[0]).join('').toUpperCase()}
              <div className={cn(
                "absolute -top-1 -right-1 w-3 h-3 rounded-full border-2 border-white",
                p.risk === 'HIGH' ? "bg-red-500" : p.risk === 'MEDIUM' ? "bg-orange-500" : "bg-green-500"
              )}></div>
            </div>
            <div className="text-left">
              <p className="font-bold text-sm">{p.name}</p>
              <p className={cn(
                "text-[10px] font-black uppercase tracking-widest",
                p.risk === 'HIGH' ? "text-red-600" : p.risk === 'MEDIUM' ? "text-orange-600" : "text-green-600"
              )}>{p.risk} RISK</p>
            </div>
          </button>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        {/* Left: Patient Info & Alerts (on tablet) */}
        <div className="col-span-1 lg:col-span-3 space-y-6">
          <div className="space-y-1">
            <span className="inline-block px-3 py-1 rounded-full bg-primary/10 text-primary text-[10px] font-black uppercase tracking-widest mb-2">Critical Monitoring</span>
            <h2 className="text-3xl md:text-4xl font-black tracking-tighter">{selectedPatient.name}</h2>
            <p className="text-on-surface-variant font-bold">Age: {selectedPatient.age}</p>
          </div>

          <div className="bg-white p-6 rounded-3xl space-y-4">
            <div>
              <p className="text-[10px] font-black uppercase tracking-widest text-on-surface-variant mb-1">Admission Date</p>
              <p className="font-bold">{selectedPatient.admissionDate}</p>
            </div>
            {selectedPatient.primarySubstance && (
              <div>
                <p className="text-[10px] font-black uppercase tracking-widest text-on-surface-variant mb-1">Primary Substance</p>
                <p className="font-bold">{selectedPatient.primarySubstance}</p>
              </div>
            )}
          </div>

          <div className="space-y-4 pt-4 border-t border-surface-container-highest">
            <p className="text-[10px] font-black uppercase tracking-widest text-on-surface-variant">Assigned Sponsor</p>
            <div className="flex items-center gap-4">
              <div className="w-10 h-10 rounded-full bg-primary-container flex items-center justify-center text-primary font-bold text-xs">MN</div>
              <div>
                <p className="font-bold text-sm">Dr. Meera Nair</p>
                <p className="text-[10px] text-on-surface-variant">Last notified 31 mins ago</p>
              </div>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <button onClick={() => onSMS?.(selectedPatient.id)} disabled={smsLoading} className="bg-primary-dim text-white py-2 rounded-full text-[10px] font-bold shadow-md hover:bg-primary transition-colors disabled:opacity-50">{smsLoading ? 'Sending...' : 'SMS'}</button>
              <button onClick={() => onCall?.(selectedPatient.id)} disabled={callLoading} className="bg-tertiary text-white py-2 rounded-full text-[10px] font-bold shadow-md hover:bg-tertiary/90 transition-colors disabled:opacity-50">{callLoading ? 'Calling...' : 'CALL'}</button>
            </div>
          </div>
        </div>

        {/* Middle: Vitals Grid & Chart */}
        <div className="col-span-1 lg:col-span-9 space-y-6 md:space-y-8">
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
            {selectedPatient.vitals.map((v, i) => (
              <VitalCard key={i} vital={v} />
            ))}
          </div>

          <div className="bg-white p-6 md:p-8 rounded-[2.5rem] shadow-sm">
            <div className="flex flex-col sm:flex-row justify-between items-start gap-4 mb-6">
              <div>
                <h3 className="text-xl font-black tracking-tight">HRV waveform</h3>
                <p className="text-sm text-on-surface-variant max-w-xs">Real-time ECG-derived waveform mapping</p>
              </div>
              <div className="flex gap-6 md:gap-8">
                <div className="text-right">
                  <p className="text-[10px] font-bold uppercase tracking-widest text-on-surface-variant">Respiration Rate</p>
                  <p className="text-xl md:text-2xl font-black">22 <span className="text-xs font-bold text-on-surface-variant">bpm</span></p>
                </div>
                <div className="text-right">
                  <p className="text-[10px] font-bold uppercase tracking-widest text-on-surface-variant">HRV Score</p>
                  <p className="text-xl md:text-2xl font-black">28 <span className="text-xs font-bold text-on-surface-variant">ms</span></p>
                </div>
              </div>
            </div>
            <div className="h-32 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={hrvData}>
                  <defs>
                    <linearGradient id="colorValue" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#376847" stopOpacity={0.3}/>
                      <stop offset="95%" stopColor="#376847" stopOpacity={0}/>
                    </linearGradient>
                  </defs>
                  <Area type="linear" dataKey="value" stroke="#376847" strokeWidth={3} fillOpacity={1} fill="url(#colorValue)" />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

const AlertsModal = ({ isOpen, onClose }: { isOpen: boolean, onClose: () => void }) => {
  return (
    <AnimatePresence>
      {isOpen && (
        <div className="fixed inset-0 z-[100] flex items-center justify-center p-4 md:p-8">
          <motion.div 
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onClose}
            className="absolute inset-0 bg-black/60 backdrop-blur-sm"
          />
          <motion.div 
            initial={{ opacity: 0, scale: 0.9, y: 20 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.9, y: 20 }}
            className="relative w-full max-w-2xl bg-white rounded-[2.5rem] shadow-2xl overflow-hidden flex flex-col max-h-[80vh]"
          >
            <div className="p-8 border-b border-surface-container-low flex justify-between items-center bg-surface-container-lowest">
              <div className="flex items-center gap-4">
                <div className="w-12 h-12 rounded-2xl bg-error/10 flex items-center justify-center">
                  <Bell className="w-6 h-6 text-error" />
                </div>
                <div>
                  <h2 className="text-2xl font-black tracking-tight">Recent Alerts</h2>
                  <p className="text-sm text-on-surface-variant font-bold">Real-time patient monitoring alerts</p>
                </div>
              </div>
              <button 
                onClick={onClose}
                className="p-3 rounded-full hover:bg-surface-container transition-colors"
              >
                <X className="w-6 h-6" />
              </button>
            </div>

            <div className="flex-1 overflow-y-auto p-8 space-y-4 no-scrollbar">
              <div className="flex justify-between items-center mb-6">
                <span className="text-[10px] font-black uppercase tracking-widest text-on-surface-variant">Active Monitoring</span>
                <span className="bg-secondary-container text-secondary px-3 py-1 rounded-full text-[10px] font-black uppercase tracking-widest">5 NEW ALERTS</span>
              </div>
              
              {MOCK_ALERTS.map((alert) => (
                <motion.div 
                  key={alert.id} 
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  className={cn(
                    "p-6 rounded-3xl border-l-4 transition-all hover:bg-surface-container-low cursor-pointer",
                    alert.status === 'resolved' ? "bg-surface-container-low border-green-500 opacity-60" : "bg-white border border-surface-container-low border-l-error shadow-sm"
                  )}
                >
                  <div className="flex items-center justify-between mb-2">
                    <div className="flex items-center gap-3">
                      <div className={cn("w-3 h-3 rounded-full", alert.severity === 'high' ? "bg-red-500" : "bg-orange-500")}></div>
                      <p className="text-lg font-bold tracking-tight">{alert.message}</p>
                    </div>
                    <span className="text-xs font-bold text-on-surface-variant">{alert.time}</span>
                  </div>
                  <div className="flex items-center justify-between mt-4">
                    <p className="text-xs text-on-surface-variant font-medium">
                      {alert.status === 'resolved' ? 'Resolved by Dr. Nair.' : 'Potential risk detected. Action required.'}
                    </p>
                    {alert.status === 'new' && (
                      <button className="text-[10px] font-black uppercase tracking-widest text-primary flex items-center gap-1 hover:gap-2 transition-all">
                        Notify Sponsor <ChevronRight className="w-3 h-3" />
                      </button>
                    )}
                  </div>
                </motion.div>
              ))}
            </div>

            <div className="p-8 bg-surface-container-lowest border-t border-surface-container-low flex justify-end gap-4">
              <button 
                onClick={onClose}
                className="px-8 py-3 rounded-full bg-surface-container text-on-surface font-bold text-sm hover:bg-surface-container-highest transition-colors"
              >
                Dismiss All
              </button>
              <button 
                onClick={onClose}
                className="px-8 py-3 rounded-full bg-primary text-white font-black text-sm shadow-lg shadow-primary/20 hover:scale-[1.02] active:scale-95 transition-all"
              >
                Close Window
              </button>
            </div>
          </motion.div>
        </div>
      )}
    </AnimatePresence>
  );
};

const SponsorModal = ({ isOpen, onClose }: { isOpen: boolean, onClose: () => void }) => {
  return (
    <AnimatePresence>
      {isOpen && (
        <div className="fixed inset-0 z-[110] flex items-center justify-center p-4">
          <motion.div 
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onClose}
            className="absolute inset-0 bg-black/60 backdrop-blur-sm"
          />
          <motion.div 
            initial={{ opacity: 0, scale: 0.9, y: 20 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.9, y: 20 }}
            className="relative w-full max-w-md bg-white rounded-[2.5rem] shadow-2xl overflow-hidden p-8 text-center"
          >
            <div className="w-20 h-20 rounded-full bg-primary/10 flex items-center justify-center mx-auto mb-6">
              <ShieldCheck className="w-10 h-10 text-primary" />
            </div>
            <h2 className="text-3xl font-black tracking-tight text-on-surface mb-2">Sponsor Assigned</h2>
            <p className="text-on-surface-variant font-bold mb-8">A new sponsor has been assigned to the patient.</p>
            
            <div className="bg-surface-container-low p-6 rounded-3xl text-left space-y-4 mb-8">
              <div>
                <p className="text-[10px] font-black uppercase tracking-widest text-on-surface-variant mb-1">Sponsor Name</p>
                <p className="text-lg font-bold">Dr. Mohan Krishna</p>
              </div>
              <div>
                <p className="text-[10px] font-black uppercase tracking-widest text-on-surface-variant mb-1">Contact Number</p>
                <p className="text-lg font-bold">+91 7207897172</p>
              </div>
              <div>
                <p className="text-[10px] font-black uppercase tracking-widest text-on-surface-variant mb-1">Specialization</p>
                <p className="text-lg font-bold">Addiction Recovery Specialist</p>
              </div>
            </div>

            <button 
              onClick={onClose}
              className="w-full py-4 rounded-full bg-primary text-white font-black shadow-xl shadow-primary/20 hover:scale-[1.02] active:scale-95 transition-all"
            >
              Done
            </button>
          </motion.div>
        </div>
      )}
    </AnimatePresence>
  );
};

const Profile = ({ patient, onBack }: { patient: Patient, onBack: () => void }) => {
  const trendData = [
    { day: 1, value: 60 }, { day: 5, value: 65 }, { day: 10, value: 55 },
    { day: 15, value: 45 }, { day: 20, value: 50 }, { day: 25, value: 30 },
    { day: 30, value: 15 },
  ];

  return (
    <div className="space-y-6 md:space-y-10 animate-in fade-in slide-in-from-bottom-4 duration-500">
      {/* Profile Header */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-end gap-6">
        <div className="flex flex-col sm:flex-row items-start gap-6 w-full">
          <div className="w-24 h-24 md:w-32 md:h-32 rounded-[2rem] flex items-center justify-center bg-primary-container text-primary text-3xl md:text-5xl font-black border-4 border-white shadow-xl flex-shrink-0">
            {patient.name.split(' ').map(n => n[0]).join('').toUpperCase()}
          </div>
          <div className="space-y-4 w-full">
            <button 
              onClick={onBack}
              className="flex items-center gap-2 text-primary font-bold text-sm hover:-translate-x-1 transition-transform"
            >
              <ChevronRight className="w-4 h-4 rotate-180" /> Back to Dashboard
            </button>
            <div>
              <span className="inline-block px-4 py-1 rounded-full bg-primary-container text-on-primary-container text-[10px] font-black uppercase tracking-widest mb-4">
                {patient.status}
              </span>
              <h1 className="text-4xl md:text-7xl font-black tracking-tighter text-on-surface">{patient.name}</h1>
              <div className="flex flex-wrap gap-4 md:gap-8 mt-4">
                <div className="flex items-center gap-2 text-on-surface-variant font-bold text-sm md:text-base">
                  <Cake className="w-5 h-5 text-primary" /> {patient.age} Years Old
                </div>
                <div className="flex items-center gap-2 text-on-surface-variant font-bold text-sm md:text-base">
                  <Calendar className="w-5 h-5 text-primary" /> Admitted {patient.admissionDate}
                </div>
              </div>
            </div>
          </div>
        </div>
        <div className="flex gap-4 w-full md:w-auto">
          <button className="p-4 rounded-full bg-surface-container text-primary hover:bg-surface-container-highest transition-colors">
            <Printer className="w-6 h-6" />
          </button>
          <button className="flex-1 md:flex-none px-6 md:px-10 py-4 rounded-full bg-primary text-white font-black shadow-xl shadow-primary/20 hover:scale-[1.02] active:scale-95 transition-all">
            Update Vitals
          </button>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 md:gap-6">
        {[
          { icon: Timer, label: 'Days in Treatment', value: patient.stats.daysInTreatment, color: 'border-primary' },
          { icon: RefreshCw, label: 'Last Vital Sync', value: patient.stats.lastSync },
          { icon: Smile, label: 'Mood Status', value: patient.stats.mood },
          { icon: ShieldCheck, label: 'Sponsor Contacted', value: patient.stats.sponsorStatus, valueColor: patient.stats.sponsorStatus === 'Awaiting' ? 'text-secondary' : 'text-primary' },
        ].map((stat, i) => (
          <div key={i} className={cn(
            "bg-white p-6 md:p-8 rounded-[2rem] shadow-sm flex flex-col justify-between aspect-square",
            stat.color && `border-l-4 ${stat.color}`
          )}>
            <stat.icon className="w-6 h-6 md:w-8 h-8 text-primary" />
            <div>
              <p className={cn("text-3xl md:text-4xl font-black tracking-tighter", stat.valueColor)}>{stat.value}</p>
              <p className="text-xs md:text-sm font-bold text-on-surface-variant">{stat.label}</p>
            </div>
          </div>
        ))}
      </div>

      {/* Vitals Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-4">
        {patient.vitals.map((v, i) => (
          <VitalCard key={i} vital={v} />
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        {/* Left Column */}
        <div className="col-span-1 lg:col-span-8 space-y-6 md:space-y-8">
          {/* Trend Chart */}
          <div className="bg-white p-6 md:p-10 rounded-[2.5rem] shadow-sm">
            <div className="flex justify-between items-center mb-6 md:mb-10">
              <h2 className="text-xl md:text-2xl font-black tracking-tight">Recovery Progress</h2>
              <span className="text-[10px] font-black uppercase tracking-widest text-on-surface-variant">Last 30 Days</span>
            </div>
            <div className="h-48 md:h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={trendData}>
                  <Line 
                    type="monotone" 
                    dataKey="value" 
                    stroke="#376847" 
                    strokeWidth={4} 
                    dot={{ r: 6, fill: '#376847', strokeWidth: 2, stroke: '#fff' }}
                    activeDot={{ r: 8 }}
                  />
                  <XAxis dataKey="day" hide />
                  <YAxis hide />
                  <Tooltip 
                    contentStyle={{ borderRadius: '1rem', border: 'none', boxShadow: '0 10px 15px -3px rgb(0 0 0 / 0.1)' }}
                  />
                </LineChart>
              </ResponsiveContainer>
              <div className="flex justify-between mt-4 text-[10px] font-black uppercase tracking-widest text-on-surface-variant">
                <span>Day 1</span>
                <span>Day 15</span>
                <span>Day 30</span>
              </div>
            </div>
          </div>

          {/* Medications */}
          <div className="bg-white p-6 md:p-10 rounded-[2.5rem] shadow-sm overflow-x-auto">
            <h2 className="text-xl md:text-2xl font-black tracking-tight mb-6 md:mb-8">Current Medications</h2>
            <table className="w-full min-w-[500px]">
              <thead>
                <tr className="text-left border-b border-surface-container-highest">
                  <th className="pb-4 text-[10px] font-black uppercase tracking-widest text-on-surface-variant">Medication</th>
                  <th className="pb-4 text-[10px] font-black uppercase tracking-widest text-on-surface-variant">Dosage</th>
                  <th className="pb-4 text-[10px] font-black uppercase tracking-widest text-on-surface-variant">Frequency</th>
                  <th className="pb-4 text-[10px] font-black uppercase tracking-widest text-on-surface-variant">Last Admin</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-surface-container-highest/30">
                {patient.medications.map((med, i) => (
                  <tr key={i} className="group hover:bg-surface-container-low transition-colors">
                    <td className="py-5 font-bold text-primary">{med.name}</td>
                    <td className="py-5 text-sm font-medium">{med.dosage}</td>
                    <td className="py-5 text-sm font-medium">{med.frequency}</td>
                    <td className="py-5 text-sm text-on-surface-variant">{med.lastAdmin}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Right Column */}
        <div className="col-span-1 lg:col-span-4 space-y-6 md:space-y-8">
          {/* Physician Note */}
          <div className="bg-white p-6 md:p-8 rounded-[2.5rem] shadow-sm border-t-8 border-primary">
            <div className="flex items-center gap-4 mb-6">
              <div className="w-12 h-12 rounded-full overflow-hidden">
                <img 
                  src={patient.notes.avatar} 
                  alt={patient.notes.author} 
                  className="w-full h-full object-cover" 
                  loading="lazy"
                  width={48}
                  height={48}
                  referrerPolicy="no-referrer"
                />
              </div>
              <div>
                <p className="font-bold">{patient.notes.author}</p>
                <p className="text-[10px] text-on-surface-variant font-black uppercase tracking-widest">{patient.notes.role}</p>
              </div>
            </div>
            <div className="p-6 rounded-3xl bg-surface-container-low italic text-on-surface/80 leading-relaxed text-sm">
              "{patient.notes.content}"
            </div>
            <p className="text-[10px] text-right mt-4 font-black uppercase tracking-widest text-on-surface-variant">Recorded: {patient.notes.date}</p>
          </div>

          {/* Timeline */}
          <div className="bg-white p-6 md:p-10 rounded-[2.5rem] shadow-sm">
            <h2 className="text-xl md:text-2xl font-black tracking-tight mb-6 md:mb-8">Medical History</h2>
            <div className="relative space-y-8 md:space-y-10 pl-6">
              {patient.history.map((event) => (
                <div key={event.id} className="relative">
                  <div className={cn(
                    "absolute -left-[33px] top-1 w-4 h-4 rounded-full border-4 border-white shadow-sm",
                    event.type === 'critical' ? "bg-error" : "bg-primary"
                  )}></div>
                  <p className="text-[10px] font-black uppercase tracking-widest text-on-surface-variant mb-1">{event.date}</p>
                  <h4 className="font-bold text-on-surface">{event.title}</h4>
                  <p className="text-xs text-on-surface-variant mt-1">{event.description}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

const Login = ({ onLogin }: { onLogin: () => void }) => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (username === 'admin' && password === 'admin') {
      onLogin();
    } else {
      setError('Invalid credentials. Please use admin/admin.');
    }
  };

  return (
    <div className="min-h-screen bg-[#f5f7f2] flex flex-col">
      {/* Top Bar */}
      <div className="p-8 flex justify-between items-center">
        <span className="text-2xl font-black text-primary tracking-tighter">SIYA</span>
        <div className="flex items-center gap-6">
          <span className="text-xs font-bold text-on-surface-variant">Emergency Support</span>
          <HelpCircle className="w-5 h-5 text-on-surface-variant" />
        </div>
      </div>

      {/* Login Card Container */}
      <div className="flex-1 flex items-center justify-center p-4">
        <div className="bg-white rounded-[2.5rem] p-12 w-full max-w-md shadow-2xl shadow-primary/5 text-center space-y-8">
          <div className="space-y-2">
            <h1 className="text-4xl font-black tracking-tight text-on-surface">Welcome Back</h1>
            <p className="text-sm text-on-surface-variant">Continue your journey toward restoration</p>
          </div>

          {/* Role Selection - Simplified to only Doctor as requested */}
          <div className="flex justify-center gap-6">
            <div className="flex flex-col items-center gap-2">
              <div className="w-20 h-20 rounded-full bg-primary/10 flex items-center justify-center text-primary shadow-inner">
                <BriefcaseMedical className="w-8 h-8" />
              </div>
              <span className="text-[10px] font-black uppercase tracking-widest text-primary">Doctor</span>
            </div>
          </div>

          <form onSubmit={handleSubmit} className="space-y-6 text-left">
            <div className="space-y-2">
              <label className="text-[10px] font-black uppercase tracking-widest text-on-surface-variant">Email or Username</label>
              <input 
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                placeholder="name@example.com"
                className="w-full bg-surface-container-low border-none rounded-2xl py-4 px-6 text-sm focus:ring-2 focus:ring-primary/20 transition-all outline-none"
              />
            </div>

            <div className="space-y-2">
              <div className="flex justify-between items-center">
                <label className="text-[10px] font-black uppercase tracking-widest text-on-surface-variant">Password</label>
                <button type="button" className="text-[10px] font-bold text-on-surface-variant hover:text-primary transition-colors">Forgot Password?</button>
              </div>
              <div className="relative">
                <input 
                  type={showPassword ? "text" : "password"}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  className="w-full bg-surface-container-low border-none rounded-2xl py-4 px-6 text-sm focus:ring-2 focus:ring-primary/20 transition-all outline-none"
                />
                <button 
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-6 top-1/2 -translate-y-1/2 text-on-surface-variant hover:text-primary transition-colors"
                >
                  {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>
            </div>

            {error && <p className="text-xs text-error font-bold">{error}</p>}

            <button 
              type="submit"
              className="w-full bg-[#376847] text-white rounded-full py-4 px-8 flex items-center justify-center gap-3 font-black text-sm shadow-xl shadow-primary/20 hover:scale-[1.02] active:scale-95 transition-all mt-4"
            >
              Access <ArrowRight className="w-4 h-4" />
            </button>
          </form>

          <p className="text-xs text-on-surface-variant">
            New to SIYA? <button className="font-bold text-on-surface hover:text-primary transition-colors">Contact Us</button>
          </p>
        </div>
      </div>

      {/* Footer */}
      <div className="p-8 flex flex-col md:flex-row justify-between items-center gap-4 text-[10px] text-on-surface-variant font-medium">
        <p>© 2024 SIYA Rehabilitation Center. A center for restoration.</p>
        <div className="flex gap-6">
          <button className="hover:text-primary transition-colors">Privacy Policy</button>
          <button className="hover:text-primary transition-colors">Terms of Service</button>
          <button className="hover:text-primary transition-colors">Contact Support</button>
        </div>
      </div>
    </div>
  );
};

export default function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [view, setView] = useState<'dashboard' | 'profile'>('dashboard');
  const [activeTab, setActiveTab] = useState('patients');
  const [selectedPatient, setSelectedPatient] = useState<Patient>(MOCK_PATIENTS[0]);
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);
  const [isAlertsModalOpen, setIsAlertsModalOpen] = useState(false);
  const [isSponsorModalOpen, setIsSponsorModalOpen] = useState(false);
  const [toast, setToast] = useState<{ msg: string; type: 'ok' | 'err' } | null>(null);
  const [smsLoading, setSmsLoading] = useState(false);
  const [callLoading, setCallLoading] = useState(false);
  const [emergencyLoading, setEmergencyLoading] = useState(false);

  const showToast = useCallback((msg: string, type: 'ok' | 'err' = 'ok') => {
    setToast({ msg, type });
    setTimeout(() => setToast(null), 4000);
  }, []);

  const handleSMS = useCallback(async (patientId: string) => {
    setSmsLoading(true);
    const { data, error } = await api.sendSMS(Number(patientId));
    setSmsLoading(false);
    if (error) showToast(`SMS failed: ${error}`, 'err');
    else showToast(`SMS sent to ${data?.to ?? 'doctor'}`);
  }, [showToast]);

  const handleCall = useCallback(async (patientId: string) => {
    setCallLoading(true);
    const { data, error } = await api.makeCall(Number(patientId));
    setCallLoading(false);
    if (error) showToast(`Call failed: ${error}`, 'err');
    else showToast(`Call placed to ${data?.to ?? 'doctor'}`);
  }, [showToast]);

  const handleEmergency = useCallback(async () => {
    setEmergencyLoading(true);
    const pid = Number(selectedPatient.id);
    const { data, error } = await api.triggerEmergency(pid);
    setEmergencyLoading(false);
    if (error) showToast(`Emergency alert failed: ${error}`, 'err');
    else showToast(`Emergency alert sent — SMS: ${data?.results?.sms}, Call: ${data?.results?.call}`);
  }, [selectedPatient, showToast]);

  const handleSelectPatient = (p: Patient) => {
    setSelectedPatient(p);
    setView('profile');
    setActiveTab('patients');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  if (!isAuthenticated) {
    return <Login onLogin={() => setIsAuthenticated(true)} />;
  }

  return (
    <div className="min-h-screen bg-surface selection:bg-primary/10">
      <Sidebar 
        activeTab={activeTab} 
        onTabChange={(tab) => {
          setActiveTab(tab);
          if (tab === 'patients') setView('dashboard');
          if (tab === 'alerts') setIsAlertsModalOpen(true);
        }} 
        isOpen={isSidebarOpen}
        onClose={() => setIsSidebarOpen(false)}
        onLogout={() => setIsAuthenticated(false)}
        onAssignSponsor={() => setIsSponsorModalOpen(true)}
      />
      
      <div className="lg:pl-72 transition-all duration-300">
        <TopBar 
          title={view === 'dashboard' ? 'Patient Monitoring Dashboard' : 'Patient Profile'} 
          onEmergency={handleEmergency}
          emergencyLoading={emergencyLoading}
          onMenuClick={() => setIsSidebarOpen(true)}
        />
        
        <main className="pt-24 md:pt-28 pb-20 px-4 md:px-12 max-w-[1600px] mx-auto">
          {view === 'dashboard' ? (
            <Dashboard patients={MOCK_PATIENTS} onSelectPatient={handleSelectPatient} onSMS={handleSMS} onCall={handleCall} smsLoading={smsLoading} callLoading={callLoading} />
          ) : (
            <Profile patient={selectedPatient} onBack={() => setView('dashboard')} />
          )}
        </main>

        {/* Footer Status Bar */}
        <footer className="fixed bottom-0 right-0 left-0 lg:left-72 h-10 bg-primary text-white flex items-center justify-center gap-4 md:gap-12 px-4 md:px-12 text-[8px] md:text-[10px] font-black uppercase tracking-[0.1em] md:tracking-[0.2em] z-50 transition-all duration-300">
          <div className="flex items-center gap-2">
            <div className="w-1.5 h-1.5 md:w-2 h-2 bg-white rounded-full animate-pulse"></div>
            <span className="hidden xs:inline">Device:</span> Connected
          </div>
          <div className="flex items-center gap-2 opacity-80">
            <RefreshCw className="w-2.5 h-2.5 md:w-3 h-3" />
            <span className="hidden xs:inline">Websocket:</span> Active
          </div>
          <div className="flex items-center gap-2 opacity-80 hidden sm:flex">
            <ShieldCheck className="w-2.5 h-2.5 md:w-3 h-3" />
            Model: LSTM Active
          </div>
          <div className="ml-auto opacity-60 hidden sm:block">
            Last Updated: Just Now
          </div>
        </footer>
      </div>

      {/* Toast Notification */}
      <AnimatePresence>
        {toast && (
          <motion.div
            initial={{ opacity: 0, y: 50 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 50 }}
            className={`fixed bottom-14 left-1/2 -translate-x-1/2 z-[200] px-6 py-3 rounded-2xl shadow-xl font-bold text-sm ${toast.type === 'ok' ? 'bg-green-600 text-white' : 'bg-red-600 text-white'}`}
          >
            {toast.msg}
          </motion.div>
        )}
      </AnimatePresence>

      <AlertsModal isOpen={isAlertsModalOpen} onClose={() => setIsAlertsModalOpen(false)} />
      <SponsorModal isOpen={isSponsorModalOpen} onClose={() => setIsSponsorModalOpen(false)} />
    </div>
  );
}
