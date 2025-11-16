import React, { createContext, useContext, useState, useEffect } from 'react';
import { AuthContextType, User, Patient } from '../types';
import { authService } from '../services/authService';

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return context;
};

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [patient, setPatient] = useState<Patient | null>(null);
  const [token, setToken] = useState<string | null>(localStorage.getItem('token'));
  const [userType, setUserType] = useState<'caregiver' | 'patient' | null>(
    localStorage.getItem('userType') as 'caregiver' | 'patient' | null
  );
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const loadUser = async () => {
      if (token && userType) {
        try {
          if (userType === 'caregiver') {
            const userData = await authService.getCaregiverProfile();
            setUser(userData);
          } else {
            const patientData = await authService.getPatientProfile();
            setPatient(patientData);
          }
        } catch (error) {
          console.error('Failed to load user:', error);
          logout();
        }
      }
      setIsLoading(false);
    };

    loadUser();
  }, [token, userType]);

  const login = async (email: string, password: string, type: 'caregiver' | 'patient') => {
    try {
      const response = type === 'caregiver'
        ? await authService.loginCaregiver(email, password)
        : await authService.loginPatient(email, password);

      localStorage.setItem('token', response.access_token);
      localStorage.setItem('userType', type);
      setToken(response.access_token);
      setUserType(type);

      // Load user profile
      if (type === 'caregiver') {
        const userData = await authService.getCaregiverProfile();
        setUser(userData);
      } else {
        const patientData = await authService.getPatientProfile();
        setPatient(patientData);
      }
    } catch (error: any) {
      throw new Error(error.response?.data?.detail || 'Login failed');
    }
  };

  const register = async (data: any, type: 'caregiver' | 'patient') => {
    try {
      if (type === 'caregiver') {
        await authService.registerCaregiver(data);
      } else {
        await authService.registerPatient(data);
      }
      // Auto-login after registration
      await login(data.email, data.password, type);
    } catch (error: any) {
      throw new Error(error.response?.data?.detail || 'Registration failed');
    }
  };

  const logout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('userType');
    setToken(null);
    setUserType(null);
    setUser(null);
    setPatient(null);
  };

  return (
    <AuthContext.Provider value={{ user, patient, token, userType, login, register, logout, isLoading }}>
      {children}
    </AuthContext.Provider>
  );
};
