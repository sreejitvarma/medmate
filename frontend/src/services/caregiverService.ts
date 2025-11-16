import api from './api';
import { Patient, Medication, ScheduleItem, AdherenceSummary } from '../types';

export const caregiverService = {
  // Patient management
  getPatients: async (): Promise<Patient[]> => {
    const response = await api.get('/patients/');
    return response.data;
  },

  getPatient: async (id: number): Promise<Patient> => {
    const response = await api.get(`/patients/${id}`);
    return response.data;
  },

  createPatient: async (data: Partial<Patient>): Promise<Patient> => {
    const response = await api.post('/patients/', data);
    return response.data;
  },

  updatePatient: async (id: number, data: Partial<Patient>): Promise<Patient> => {
    const response = await api.put(`/patients/${id}`, data);
    return response.data;
  },

  deletePatient: async (id: number): Promise<void> => {
    await api.delete(`/patients/${id}`);
  },

  getUnlinkedPatients: async (): Promise<Patient[]> => {
    const response = await api.get('/patients/unlinked/all');
    return response.data;
  },

  claimPatient: async (id: number): Promise<Patient> => {
    const response = await api.post(`/patients/${id}/claim`);
    return response.data;
  },

  // Medication management
  getPatientMedications: async (patientId: number): Promise<Medication[]> => {
    const response = await api.get(`/medications/patient/${patientId}`);
    return response.data;
  },

  createMedication: async (data: Partial<Medication>): Promise<Medication> => {
    const response = await api.post('/medications/', data);
    return response.data;
  },

  updateMedication: async (id: number, data: Partial<Medication>): Promise<Medication> => {
    const response = await api.put(`/medications/${id}`, data);
    return response.data;
  },

  deleteMedication: async (id: number): Promise<void> => {
    await api.delete(`/medications/${id}`);
  },

  // Schedule and adherence
  getPatientSchedule: async (patientId: number): Promise<ScheduleItem[]> => {
    const response = await api.get(`/patients/${patientId}/schedule/today`);
    return response.data;
  },

  getPatientAdherence: async (patientId: number, days: number = 7): Promise<AdherenceSummary> => {
    const response = await api.get(`/patients/${patientId}/adherence/summary`, {
      params: { days },
    });
    return response.data;
  },
};
