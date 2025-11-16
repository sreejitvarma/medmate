import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import { ProtectedRoute } from './components/ProtectedRoute';
import { LoginPage } from './pages/LoginPage';
import { CaregiverDashboard } from './pages/CaregiverDashboard';
import { PatientDashboard } from './pages/PatientDashboard';

const AppRoutes: React.FC = () => {
  const { userType, isLoading } = useAuth();

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      
      <Route
        path="/caregiver"
        element={
          <ProtectedRoute requiredType="caregiver">
            <CaregiverDashboard />
          </ProtectedRoute>
        }
      />
      
      <Route
        path="/patient"
        element={
          <ProtectedRoute requiredType="patient">
            <PatientDashboard />
          </ProtectedRoute>
        }
      />
      
      <Route
        path="/"
        element={
          userType === 'caregiver' ? (
            <Navigate to="/caregiver" replace />
          ) : userType === 'patient' ? (
            <Navigate to="/patient" replace />
          ) : (
            <Navigate to="/login" replace />
          )
        }
      />
      
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
};

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;
