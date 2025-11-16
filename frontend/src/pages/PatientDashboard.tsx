import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { patientService } from '../services/patientService';
import { Medication, ScheduleItem, AdherenceSummary } from '../types';
import { Pill, Calendar, TrendingUp, LogOut, Check, X, Clock } from 'lucide-react';

export const PatientDashboard: React.FC = () => {
  const { patient, logout } = useAuth();
  const navigate = useNavigate();
  const [medications, setMedications] = useState<Medication[]>([]);
  const [schedule, setSchedule] = useState<ScheduleItem[]>([]);
  const [adherence, setAdherence] = useState<AdherenceSummary | null>(null);
  const [activeTab, setActiveTab] = useState<'schedule' | 'medications' | 'adherence'>('schedule');
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [meds, sched, adh] = await Promise.all([
        patientService.getMyMedications(),
        patientService.getTodaySchedule(),
        patientService.getAdherence(7),
      ]);
      setMedications(meds);
      setSchedule(sched);
      setAdherence(adh);
    } catch (error) {
      console.error('Failed to load data:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleMarkDose = async (item: ScheduleItem, status: 'taken' | 'missed') => {
    try {
      await patientService.markDose({
        medication_id: item.medication_id,
        scheduled_time: item.scheduled_time,
        status,
      });
      // Reload schedule and adherence
      const [sched, adh] = await Promise.all([
        patientService.getTodaySchedule(),
        patientService.getAdherence(7),
      ]);
      setSchedule(sched);
      setAdherence(adh);
    } catch (error) {
      console.error('Failed to mark dose:', error);
      alert('Failed to update dose status');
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
                <Pill className="w-6 h-6 text-primary-600" />
              </div>
              <div>
                <h1 className="text-2xl font-bold text-gray-900">My Medications</h1>
                <p className="text-sm text-gray-600">Welcome, {patient?.name}</p>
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

      <div className="max-w-6xl mx-auto px-4 py-8 sm:px-6 lg:px-8">
        {/* Summary Cards */}
        {adherence && (
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
            <div className="bg-white rounded-lg shadow-sm p-6 border-l-4 border-primary-500">
              <div className="text-3xl font-bold text-primary-600 mb-1">{adherence.adherence_rate.toFixed(0)}%</div>
              <div className="text-sm text-gray-600">Adherence Rate</div>
            </div>
            <div className="bg-white rounded-lg shadow-sm p-6 border-l-4 border-green-500">
              <div className="text-3xl font-bold text-green-600 mb-1">{adherence.taken}</div>
              <div className="text-sm text-gray-600">Doses Taken</div>
            </div>
            <div className="bg-white rounded-lg shadow-sm p-6 border-l-4 border-red-500">
              <div className="text-3xl font-bold text-red-600 mb-1">{adherence.missed}</div>
              <div className="text-sm text-gray-600">Doses Missed</div>
            </div>
            <div className="bg-white rounded-lg shadow-sm p-6 border-l-4 border-yellow-500">
              <div className="text-3xl font-bold text-yellow-600 mb-1">{adherence.pending}</div>
              <div className="text-sm text-gray-600">Pending</div>
            </div>
          </div>
        )}

        {/* Tabs */}
        <div className="bg-white rounded-lg shadow-sm overflow-hidden">
          <div className="border-b border-gray-200">
            <nav className="flex -mb-px">
              <button
                onClick={() => setActiveTab('schedule')}
                className={`flex items-center space-x-2 px-6 py-3 border-b-2 font-medium text-sm ${
                  activeTab === 'schedule'
                    ? 'border-primary-500 text-primary-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                <Calendar className="w-5 h-5" />
                <span>Today's Schedule</span>
              </button>
              <button
                onClick={() => setActiveTab('medications')}
                className={`flex items-center space-x-2 px-6 py-3 border-b-2 font-medium text-sm ${
                  activeTab === 'medications'
                    ? 'border-primary-500 text-primary-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                <Pill className="w-5 h-5" />
                <span>All Medications</span>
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
                <span>My Progress</span>
              </button>
            </nav>
          </div>

          <div className="p-6">
            {/* Today's Schedule Tab */}
            {activeTab === 'schedule' && (
              <div className="space-y-4">
                <h3 className="text-lg font-semibold mb-4">Today's Medication Schedule</h3>
                {schedule.length > 0 ? (
                  schedule.map((item, idx) => (
                    <div key={idx} className="border border-gray-200 rounded-lg p-4">
                      <div className="flex items-center justify-between">
                        <div className="flex items-center space-x-4 flex-1">
                          <div className={`w-12 h-12 rounded-full flex items-center justify-center ${
                            item.status === 'taken' ? 'bg-green-100' :
                            item.status === 'missed' ? 'bg-red-100' : 'bg-yellow-100'
                          }`}>
                            {item.status === 'taken' ? <Check className="w-6 h-6 text-green-600" /> :
                             item.status === 'missed' ? <X className="w-6 h-6 text-red-600" /> :
                             <Clock className="w-6 h-6 text-yellow-600" />}
                          </div>
                          <div className="flex-1">
                            <h4 className="font-semibold text-gray-900">{item.medication_name}</h4>
                            <p className="text-sm text-gray-600">{item.dosage}</p>
                            <p className="text-sm text-gray-500 mt-1">
                              {new Date(item.scheduled_time).toLocaleTimeString('en-US', {
                                hour: '2-digit',
                                minute: '2-digit',
                              })}
                            </p>
                            {item.instructions && (
                              <p className="text-xs text-gray-500 mt-1">{item.instructions}</p>
                            )}
                          </div>
                        </div>
                        
                        {item.status === 'pending' && (
                          <div className="flex space-x-2">
                            <button
                              onClick={() => handleMarkDose(item, 'taken')}
                              className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 flex items-center space-x-2"
                            >
                              <Check className="w-4 h-4" />
                              <span>Taken</span>
                            </button>
                            <button
                              onClick={() => handleMarkDose(item, 'missed')}
                              className="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 flex items-center space-x-2"
                            >
                              <X className="w-4 h-4" />
                              <span>Missed</span>
                            </button>
                          </div>
                        )}

                        {item.status !== 'pending' && (
                          <span className={`px-4 py-2 rounded-lg text-sm font-medium ${
                            item.status === 'taken' ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'
                          }`}>
                            {item.status === 'taken' ? 'Completed' : 'Missed'}
                          </span>
                        )}
                      </div>
                    </div>
                  ))
                ) : (
                  <div className="text-center py-12">
                    <Calendar className="w-16 h-16 text-gray-300 mx-auto mb-4" />
                    <p className="text-gray-500">No medications scheduled for today</p>
                  </div>
                )}
              </div>
            )}

            {/* All Medications Tab */}
            {activeTab === 'medications' && (
              <div className="space-y-4">
                <h3 className="text-lg font-semibold mb-4">My Medications</h3>
                {medications.length > 0 ? (
                  medications.map((med) => (
                    <div key={med.id} className="border border-gray-200 rounded-lg p-4">
                      <div className="flex justify-between items-start">
                        <div className="flex-1">
                          <h4 className="font-semibold text-gray-900">{med.name}</h4>
                          <p className="text-sm text-gray-600 mt-1">{med.dosage} - {med.frequency}</p>
                          {med.instructions && (
                            <p className="text-sm text-gray-500 mt-2">{med.instructions}</p>
                          )}
                          {med.scheduled_times && med.scheduled_times.length > 0 && (
                            <div className="mt-3">
                              <p className="text-sm text-gray-600 mb-2">Scheduled times:</p>
                              <div className="flex flex-wrap gap-2">
                                {med.scheduled_times.map((time, idx) => (
                                  <span key={idx} className="px-3 py-1 bg-primary-100 text-primary-700 text-sm rounded-full">
                                    {time}
                                  </span>
                                ))}
                              </div>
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
                  <div className="text-center py-12">
                    <Pill className="w-16 h-16 text-gray-300 mx-auto mb-4" />
                    <p className="text-gray-500">No medications prescribed yet</p>
                  </div>
                )}
              </div>
            )}

            {/* Adherence Tab */}
            {activeTab === 'adherence' && adherence && (
              <div className="space-y-6">
                <h3 className="text-lg font-semibold">7-Day Progress</h3>
                
                <div className="bg-gradient-to-r from-primary-50 to-primary-100 rounded-lg p-8 text-center">
                  <div className="text-5xl font-bold text-primary-600 mb-2">
                    {adherence.adherence_rate.toFixed(1)}%
                  </div>
                  <div className="text-lg text-gray-700">Overall Adherence Rate</div>
                  <p className="text-sm text-gray-600 mt-2">Keep up the good work!</p>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="bg-white border-2 border-green-200 rounded-lg p-6">
                    <div className="text-3xl font-bold text-green-600 mb-2">{adherence.taken}</div>
                    <div className="text-sm text-gray-600">Doses Taken</div>
                    <div className="mt-2 w-full bg-gray-200 rounded-full h-2">
                      <div 
                        className="bg-green-600 h-2 rounded-full"
                        style={{ width: `${(adherence.taken / adherence.total_doses) * 100}%` }}
                      ></div>
                    </div>
                  </div>

                  <div className="bg-white border-2 border-red-200 rounded-lg p-6">
                    <div className="text-3xl font-bold text-red-600 mb-2">{adherence.missed}</div>
                    <div className="text-sm text-gray-600">Doses Missed</div>
                    <div className="mt-2 w-full bg-gray-200 rounded-full h-2">
                      <div 
                        className="bg-red-600 h-2 rounded-full"
                        style={{ width: `${(adherence.missed / adherence.total_doses) * 100}%` }}
                      ></div>
                    </div>
                  </div>

                  <div className="bg-white border-2 border-yellow-200 rounded-lg p-6">
                    <div className="text-3xl font-bold text-yellow-600 mb-2">{adherence.pending}</div>
                    <div className="text-sm text-gray-600">Pending Doses</div>
                    <div className="mt-2 w-full bg-gray-200 rounded-full h-2">
                      <div 
                        className="bg-yellow-600 h-2 rounded-full"
                        style={{ width: `${(adherence.pending / adherence.total_doses) * 100}%` }}
                      ></div>
                    </div>
                  </div>
                </div>

                <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                  <p className="text-sm text-blue-900">
                    <strong>Tip:</strong> Taking your medications on time helps ensure they work effectively. 
                    Set reminders on your phone if needed!
                  </p>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
