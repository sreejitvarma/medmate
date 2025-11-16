import api from './api';
import { LoginResponse, User, Patient } from '../types';

export const authService = {
  // Caregiver auth
  loginCaregiver: async (email: string, password: string): Promise<LoginResponse> => {
    const formData = new FormData();
    formData.append('username', email);
    formData.append('password', password);
    
    const response = await api.post('/auth/login', formData, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    });
    return response.data;
  },

  registerCaregiver: async (data: { email: string; password: string; full_name: string }) => {
    const response = await api.post('/auth/register', data);
    return response.data;
  },

  getCaregiverProfile: async (): Promise<User> => {
    const response = await api.get('/auth/me');
    return response.data;
  },

  // Patient auth
  loginPatient: async (email: string, password: string): Promise<LoginResponse> => {
    const formData = new FormData();
    formData.append('username', email);
    formData.append('password', password);
    
    const response = await api.post('/patient-auth/login', formData, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    });
    return response.data;
  },

  registerPatient: async (data: {
    name: string;
    email: string;
    password: string;
    age?: number;
    medical_history?: string;
    phone_number?: string;
  }) => {
    const response = await api.post('/patient-auth/register', data);
    return response.data;
  },

  getPatientProfile: async (): Promise<Patient> => {
    const response = await api.get('/patient-auth/me');
    return response.data;
  },
};
