import axios from 'axios';

const api = axios.create({
    baseURL: 'http://localhost:8000', // Direct link for simpler hackathon setup
});

// Auth
export const login = (credentials) => api.post('/auth/login', credentials);
export const register = (data) => api.post('/auth/register', data);
export const forgotPassword = (email) => api.post('/auth/forgot-password', { email });
export const resetPassword = (data) => api.post('/auth/reset-password', data);

// Vehicles
export const getVehicles = () => api.get('/vehicles/');
export const createVehicle = (data) => api.post('/vehicles/', data);
export const updateVehicle = (id, data) => api.put(`/vehicles/${id}`, data);
export const updateVehicleStatus = (id, status) => api.patch(`/vehicles/${id}/status`, { status });
export const deleteVehicle = (id) => api.delete(`/vehicles/${id}`);

// Drivers
export const getDrivers = () => api.get('/drivers/');
export const createDriver = (data) => api.post('/drivers/', data);
export const deleteDriver = (id) => api.delete(`/drivers/${id}`);

// Trips
export const getTrips = () => api.get('/trips/');
export const createTrip = (data) => api.post('/trips/', data);
export const completeTrip = (id, odometer_end) => api.patch(`/trips/${id}/complete`, { odometer_end });

// Maintenance & Fuel
export const createMaintenance = (data) => api.post('/maintenance/', data);
export const getMaintenanceLogs = () => api.get('/maintenance/');
export const completeMaintenance = (id) => api.patch(`/maintenance/${id}/complete`);
export const createFuelRefill = (data) => api.post('/fuel-refills/', data);
export const getFuelRefills = () => api.get('/fuel-refills/');

// Analytics & Dashboard
export const getAnalyticsKPIs = () => api.get('/analytics/');
export const getFuelEfficiency = () => api.get('/analytics/fuel-efficiency');
export const getVehicleROI = () => api.get('/analytics/roi');
export const getCostSummary = () => api.get('/analytics/cost-summary');
export const getAnalyticsInsights = () => api.get('/analytics/insights');
export const exportFleetReport = () => api.get('/analytics/export', { responseType: 'blob' });
export const sendAnalyticsReport = (email) => api.post('/analytics/send-report', { email });

export const getDashboardKPIs = () => api.get('/dashboard/kpis');
export const getFilteredFleet = (params) => api.get('/dashboard/fleet', { params });

export default api;
