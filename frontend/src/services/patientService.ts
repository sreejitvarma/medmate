import api from './api';
import { Medication, ScheduleItem, AdherenceSummary } from '../types';

export const patientService = {
  // Get own medications
  getMyMedications: async (): Promise<Medication[]> => {
    const response = await api.get('/patient-auth/my-medications');
    return response.data;
  },

  // Get today's schedule
  getTodaySchedule: async (): Promise<ScheduleItem[]> => {
    const response = await api.get('/patient-auth/today-schedule');
    return response.data;
  },

  // Mark dose
  markDose: async (data: {
    medication_id: number;
    scheduled_time: string;
    status: 'taken' | 'missed';
    notes?: string;
  }): Promise<void> => {
    await api.post('/patient-auth/mark-dose', data);
  },

  // Get adherence summary
  getAdherence: async (days: number = 7): Promise<AdherenceSummary> => {
    const response = await api.get('/patient-auth/adherence-summary', {
      params: { days },
    });
    return response.data;
  },
};
