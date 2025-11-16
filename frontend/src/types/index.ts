export interface User {
  id: number;
  email: string;
  full_name: string | null;
  role: string;
  created_at: string;
}

export interface Patient {
  id: number;
  name: string;
  email: string | null;
  age: number | null;
  medical_history: string | null;
  contact_info: string | null;
  phone_number: string | null;
  caregiver_id: number | null;
  created_at: string;
  updated_at: string;
}

export interface Medication {
  id: number;
  name: string;
  dosage: string;
  frequency: string;
  instructions: string | null;
  start_date: string | null;
  end_date: string | null;
  active: boolean;
  patient_id: number;
  scheduled_times: string[] | null;
  repeat_days: string[] | null;
  reminder_enabled: boolean;
  created_at: string;
  updated_at: string;
}

export interface ScheduleItem {
  medication_id: number;
  medication_name: string;
  scheduled_time: string;
  dosage: string | null;
  frequency: string | null;
  instructions: string | null;
  status: 'pending' | 'taken' | 'missed';
  taken_time: string | null;
  log_id: number | null;
}

export interface AdherenceSummary {
  patient_id: number;
  patient_name: string;
  days: number;
  total_doses: number;
  taken: number;
  missed: number;
  pending: number;
  adherence_rate: number;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
}

export interface AuthContextType {
  user: User | null;
  patient: Patient | null;
  token: string | null;
  userType: 'caregiver' | 'patient' | null;
  login: (email: string, password: string, type: 'caregiver' | 'patient') => Promise<void>;
  register: (data: any, type: 'caregiver' | 'patient') => Promise<void>;
  logout: () => void;
  isLoading: boolean;
}
