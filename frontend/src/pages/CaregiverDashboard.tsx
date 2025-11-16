import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { caregiverService } from '../services/caregiverService';
import { Patient, Medication, ScheduleItem, AdherenceSummary } from '../types';
import { Users, Pill, TrendingUp, Plus, Calendar, LogOut, ClipboardList } from 'lucide-react';

export const CaregiverDashboard: React.FC = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [patients, setPatients] = useState<Patient[]>([]);
  const [selectedPatient, setSelectedPatient] = useState<Patient | null>(null);
  const [medications, setMedications] = useState<Medication[]>([]);
  const [schedule, setSchedule] = useState<ScheduleItem[]>([]);
  const [adherence, setAdherence] = useState<AdherenceSummary | null>(null);
  const [activeTab, setActiveTab] = useState<'patients' | 'medications' | 'schedule' | 'adherence'>('patients');
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadPatients();
  }, []);

  useEffect(() => {
    if (selectedPatient) {
      loadPatientData(selectedPatient.id);
    }
  }, [selectedPatient]);

  const loadPatients = async () => {
    try {
      const data = await caregiverService.getPatients();
      setPatients(data);
      if (data.length > 0 && !selectedPatient) {
        setSelectedPatient(data[0]);
      }
    } catch (error) {
      console.error('Failed to load patients:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const loadPatientData = async (patientId: number) => {
    try {
      const [meds, sched, adh] = await Promise.all([
        caregiverService.getPatientMedications(patientId),
        caregiverService.getPatientSchedule(patientId),
        caregiverService.getPatientAdherence(patientId, 7),
      ]);
      setMedications(meds);
      setSchedule(sched);
      setAdherence(adh);
    } catch (error) {
      console.error('Failed to load patient data:', error);
    }
  };

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 py-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <div className="w-10 h-10 bg-primary-100 rounded-full flex items-center justify-center">
                <Users className="w-6 h-6 text-primary-600" />
              </div>
              <div>
                <h1 className="text-2xl font-bold text-gray-900">Caregiver Dashboard</h1>
                <p className="text-sm text-gray-600">Welcome back, {user?.full_name || user?.email}</p>
              </div>
            </div>
            <button
              onClick={handleLogout}
              className="flex items-center space-x-2 px-4 py-2 text-gray-700 hover:bg-gray-100 rounded-lg transition-colors"
            >
              <LogOut className="w-5 h-5" />
              <span>Logout</span>
            </button>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 py-8 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          {/* Patient List Sidebar */}
          <div className="lg:col-span-1">
            <div className="bg-white rounded-lg shadow-sm p-4">
              <div className="flex items-center justify-between mb-4">
                <h2 className="font-semibold text-gray-900">Patients</h2>
                <button
                  className="p-2 text-primary-600 hover:bg-primary-50 rounded-lg"
                  onClick={() => navigate('/caregiver/patients/new')}
                >
                  <Plus className="w-5 h-5" />
                </button>
              </div>
              <div className="space-y-2">
                {patients.map((patient) => (
                  <button
                    key={patient.id}
                    onClick={() => setSelectedPatient(patient)}
                    className={`w-full text-left p-3 rounded-lg transition-colors ${
                      selectedPatient?.id === patient.id
                        ? 'bg-primary-50 border-2 border-primary-200'
                        : 'bg-gray-50 hover:bg-gray-100 border-2 border-transparent'
                    }`}
                  >
                    <div className="font-medium text-gray-900">{patient.name}</div>
                    <div className="text-sm text-gray-600">Age: {patient.age || 'N/A'}</div>
                  </button>
                ))}
                {patients.length === 0 && (
                  <p className="text-sm text-gray-500 text-center py-4">No patients yet</p>
                )}
              </div>
            </div>
          </div>

          {/* Main Content */}
          <div className="lg:col-span-3">
            {selectedPatient ? (
              <>
                {/* Patient Header */}
                <div className="bg-white rounded-lg shadow-sm p-6 mb-6">
                  <h2 className="text-2xl font-bold text-gray-900 mb-2">{selectedPatient.name}</h2>
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                    <div>
                      <span className="text-gray-600">Age:</span>
                      <span className="ml-2 font-medium">{selectedPatient.age || 'N/A'}</span>
                    </div>
                    <div>
                      <span className="text-gray-600">Email:</span>
                      <span className="ml-2 font-medium">{selectedPatient.email || 'N/A'}</span>
                    </div>
                    <div>
                      <span className="text-gray-600">Phone:</span>
                      <span className="ml-2 font-medium">{selectedPatient.phone_number || 'N/A'}</span>
                    </div>
                    <div>
                      <span className="text-gray-600">Contact:</span>
                      <span className="ml-2 font-medium">{selectedPatient.contact_info || 'N/A'}</span>
                    </div>
                  </div>
                </div>

                {/* Tabs */}
                <div className="bg-white rounded-lg shadow-sm overflow-hidden">
                  <div className="border-b border-gray-200">
                    <nav className="flex -mb-px">
                      <button
                        onClick={() => setActiveTab('medications')}
                        className={`flex items-center space-x-2 px-6 py-3 border-b-2 font-medium text-sm ${
                          activeTab === 'medications'
                            ? 'border-primary-500 text-primary-600'
                            : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                        }`}
                      >
                        <Pill className="w-5 h-5" />
                        <span>Medications ({medications.length})</span>
                      </button>
                      <button
                        onClick={() => setActiveTab('schedule')}
                        className={`flex items-center space-x-2 px-6 py-3 border-b-2 font-medium text-sm ${
                          activeTab === 'schedule'
                            ? 'border-primary-500 text-primary-600'
                            : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                        }`}
                      >
                        <Calendar className="w-5 h-5" />
                        <span>Today's Schedule ({schedule.length})</span>
                      </button>
                      <button
                        onClick={() => setActiveTab('adherence')}
                        className={`flex items-center space-x-2 px-6 py-3 border-b-2 font-medium text-sm ${
                          activeTab === 'adherence'
                            ? 'border-primary-500 text-primary-600'
                            : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                        }`}
                      >
                        <TrendingUp className="w-5 h-5" />
                        <span>Adherence</span>
                      </button>
                    </nav>
                  </div>

                  <div className="p-6">
                    {/* Medications Tab */}
                    {activeTab === 'medications' && (
                      <div className="space-y-4">
                        <div className="flex justify-between items-center mb-4">
                          <h3 className="text-lg font-semibold">Medications</h3>
                          <button className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 flex items-center space-x-2">
                            <Plus className="w-5 h-5" />
                            <span>Add Medication</span>
                          </button>
                        </div>
                        {medications.length > 0 ? (
                          medications.map((med) => (
                            <div key={med.id} className="border border-gray-200 rounded-lg p-4">
                              <div className="flex justify-between items-start">
                                <div>
                                  <h4 className="font-semibold text-gray-900">{med.name}</h4>
                                  <p className="text-sm text-gray-600 mt-1">{med.dosage} - {med.frequency}</p>
                                  {med.instructions && (
                                    <p className="text-sm text-gray-500 mt-2">{med.instructions}</p>
                                  )}
                                  {med.scheduled_times && med.scheduled_times.length > 0 && (
                                    <div className="mt-2 flex flex-wrap gap-2">
                                      {med.scheduled_times.map((time, idx) => (
                                        <span key={idx} className="px-2 py-1 bg-blue-100 text-blue-700 text-xs rounded">
                                          {time}
                                        </span>
                                      ))}
                                    </div>
                                  )}
                                </div>
                                <span className={`px-3 py-1 rounded-full text-xs font-medium ${
                                  med.active ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-700'
                                }`}>
                                  {med.active ? 'Active' : 'Inactive'}
                                </span>
                              </div>
                            </div>
                          ))
                        ) : (
                          <p className="text-center text-gray-500 py-8">No medications prescribed yet</p>
                        )}
                      </div>
                    )}

                    {/* Schedule Tab */}
                    {activeTab === 'schedule' && (
                      <div className="space-y-4">
                        <h3 className="text-lg font-semibold mb-4">Today's Schedule</h3>
                        {schedule.length > 0 ? (
                          schedule.map((item, idx) => (
                            <div key={idx} className="flex items-center justify-between border border-gray-200 rounded-lg p-4">
                              <div className="flex items-center space-x-4">
                                <div className="flex-shrink-0">
                                  <ClipboardList className="w-6 h-6 text-gray-400" />
                                </div>
                                <div>
                                  <h4 className="font-semibold text-gray-900">{item.medication_name}</h4>
                                  <p className="text-sm text-gray-600">{item.dosage}</p>
                                  <p className="text-xs text-gray-500 mt-1">
                                    {new Date(item.scheduled_time).toLocaleTimeString('en-US', {
                                      hour: '2-digit',
                                      minute: '2-digit',
                                    })}
                                  </p>
                                </div>
                              </div>
                              <span className={`px-3 py-1 rounded-full text-xs font-medium ${
                                item.status === 'taken'
                                  ? 'bg-green-100 text-green-700'
                                  : item.status === 'missed'
                                  ? 'bg-red-100 text-red-700'
                                  : 'bg-yellow-100 text-yellow-700'
                              }`}>
                                {item.status.charAt(0).toUpperCase() + item.status.slice(1)}
                              </span>
                            </div>
                          ))
                        ) : (
                          <p className="text-center text-gray-500 py-8">No scheduled doses for today</p>
                        )}
                      </div>
                    )}

                    {/* Adherence Tab */}
                    {activeTab === 'adherence' && adherence && (
                      <div className="space-y-6">
                        <h3 className="text-lg font-semibold">7-Day Adherence Summary</h3>
                        
                        {/* Adherence Rate */}
                        <div className="bg-gradient-to-r from-primary-50 to-primary-100 rounded-lg p-6">
                          <div className="text-center">
                            <div className="text-4xl font-bold text-primary-600 mb-2">
                              {adherence.adherence_rate.toFixed(1)}%
                            </div>
                            <div className="text-sm text-gray-600">Overall Adherence Rate</div>
                          </div>
                        </div>

                        {/* Stats Grid */}
                        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                          <div className="bg-white border border-gray-200 rounded-lg p-4">
                            <div className="text-2xl font-bold text-gray-900">{adherence.total_doses}</div>
                            <div className="text-sm text-gray-600">Total Doses</div>
                          </div>
                          <div className="bg-white border border-gray-200 rounded-lg p-4">
                            <div className="text-2xl font-bold text-green-600">{adherence.taken}</div>
                            <div className="text-sm text-gray-600">Taken</div>
                          </div>
                          <div className="bg-white border border-gray-200 rounded-lg p-4">
                            <div className="text-2xl font-bold text-red-600">{adherence.missed}</div>
                            <div className="text-sm text-gray-600">Missed</div>
                          </div>
                          <div className="bg-white border border-gray-200 rounded-lg p-4">
                            <div className="text-2xl font-bold text-yellow-600">{adherence.pending}</div>
                            <div className="text-sm text-gray-600">Pending</div>
                          </div>
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              </>
            ) : (
              <div className="bg-white rounded-lg shadow-sm p-8 text-center">
                <Users className="w-16 h-16 text-gray-300 mx-auto mb-4" />
                <h3 className="text-lg font-semibold text-gray-900 mb-2">No Patient Selected</h3>
                <p className="text-gray-600 mb-4">Select a patient from the list or add a new one</p>
                <button
                  onClick={() => navigate('/caregiver/patients/new')}
                  className="px-6 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700"
                >
                  Add New Patient
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
