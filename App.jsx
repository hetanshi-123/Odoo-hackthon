import { useState } from 'react';
import { BrowserRouter as Router, Routes, Route, Link, Navigate, useLocation } from 'react-router-dom';
import {
    LayoutDashboard, Truck, Users, MapPin,
    LogOut, ShieldCheck, Wrench, Fuel, ChevronRight
} from 'lucide-react';

import Dashboard from './pages/Dashboard';
import Vehicles from './pages/Vehicles';
import Drivers from './pages/Drivers';
import Trips from './pages/Trips';
import Maintenance from './pages/Maintenance';
import FuelRefillForm from './pages/FuelRefillForm';
import LoginPage from './pages/LoginPage';
import ResetPasswordPage from './pages/ResetPasswordPage';
import Analytics from './pages/Analytics';

const App = () => {
    const [user, setUser] = useState(JSON.parse(localStorage.getItem('user')));

    const handleLogout = () => {
        localStorage.removeItem('user');
        setUser(null);
    };

    if (!user) {
        return <LoginPage onLoginSuccess={(data) => setUser(data)} />;
    }

    const navigation = [
        { name: 'Dashboard', path: '/', icon: LayoutDashboard, roles: ['Admin', 'Manager', 'Dispatcher'] },
        { name: 'Trips', path: '/trips', icon: MapPin, roles: ['Admin', 'Manager', 'Dispatcher'] },
        { name: 'Vehicles', path: '/vehicles', icon: Truck, roles: ['Admin', 'Manager'] },
        { name: 'Drivers', path: '/drivers', icon: Users, roles: ['Admin', 'Manager'] },
        { name: 'Maintenance', path: '/maintenance', icon: Wrench, roles: ['Admin', 'Manager'] },
        { name: 'Fuel Intelligence', path: '/fuel', icon: Fuel, roles: ['Admin', 'Manager'] },
        { name: 'Analytics', path: '/analytics', icon: LayoutDashboard, roles: ['Admin', 'Manager'] },
    ];

    const allowedNav = navigation.filter(n => n.roles.includes(user.role));

    return (
        <Router>
            <div className="flex min-h-screen font-sans">
                {/* Modern Sidebar */}
                <aside className="w-80 bg-slate-900 text-white flex flex-col shadow-2xl relative z-40 animate-fade-in">
                    <div className="p-8">
                        <div className="flex items-center gap-4 bg-success/10 p-4 rounded-2xl border border-success/20 hover:border-success/40 transition-all">
                            <div className="p-2.5 bg-success rounded-xl shadow-lg">
                                <Truck size={26} className="text-white" />
                            </div>
                            <div>
                                <h1 className="text-2xl font-black tracking-tighter uppercase leading-none text-white" style={{ color: 'white', fontSize: '1.35rem' }}>FleetFlow</h1>
                                <p className="text-[11px] text-green-400 font-bold uppercase tracking-widest px-0.5 mt-1">Control Terminal</p>
                            </div>
                        </div>
                    </div>

                    <nav className="flex-1 px-5 space-y-1.5">
                        <p className="text-[9px] font-black text-slate-500 uppercase tracking-[0.2em] px-4 pb-2">Navigation</p>
                        {allowedNav.map((item) => (
                            <SidebarLink key={item.name} item={item} />
                        ))}
                    </nav>

                    <div className="p-6 border-t border-white/10 space-y-3">
                        <div className="bg-success/10 p-4 rounded-2xl flex items-center gap-4 border border-success/20 group cursor-default hover:bg-success/15 transition-all">
                            <div className="w-11 h-11 rounded-xl bg-gradient-to-br from-success to-forest flex items-center justify-center font-black text-xl text-white shadow-inner group-hover:scale-110 transition-transform">
                                {(user.username || 'U').charAt(0).toUpperCase()}
                            </div>
                            <div className="flex-1 overflow-hidden">
                                <p className="text-sm font-black text-white truncate">{user.username}</p>
                                <p className="text-[10px] text-green-400 font-medium truncate">{user.email}</p>
                                <div className="flex items-center gap-1.5 text-[9px] text-green-300 font-black uppercase tracking-widest mt-0.5">
                                    <ShieldCheck size={10} /> {user.role}
                                </div>
                            </div>
                        </div>
                        <button
                            onClick={handleLogout}
                            className="w-full flex items-center justify-center gap-3 bg-red-500/10 hover:bg-red-500 text-red-400 hover:text-white p-4 rounded-2xl font-bold transition-all text-sm group"
                        >
                            <LogOut size={18} className="group-hover:-translate-x-1 transition-transform" />
                            Sign Out Terminal
                        </button>
                    </div>
                </aside>

                {/* Main Viewport */}
                <main className="flex-1 p-10 overflow-y-auto max-h-screen bg-gradient-to-br from-green-50/60 via-slate-50 to-emerald-50/40">
                    <div className="max-w-7xl mx-auto pb-10">
                        <Routes>
                            <Route path="/" element={<Dashboard />} />
                            <Route path="/trips" element={<Trips />} />

                            {/* Guarded Routes */}
                            <Route
                                path="/vehicles"
                                element={['Admin', 'Manager'].includes(user.role) ? <Vehicles /> : <Navigate to="/" />}
                            />
                            <Route
                                path="/drivers"
                                element={['Admin', 'Manager'].includes(user.role) ? <Drivers /> : <Navigate to="/" />}
                            />
                            <Route
                                path="/maintenance"
                                element={['Admin', 'Manager'].includes(user.role) ? <Maintenance /> : <Navigate to="/" />}
                            />
                            <Route
                                path="/fuel"
                                element={['Admin', 'Manager'].includes(user.role) ? <FuelRefillForm /> : <Navigate to="/" />}
                            />
                            <Route
                                path="/analytics"
                                element={['Admin', 'Manager'].includes(user.role) ? <Analytics /> : <Navigate to="/" />}
                            />
                            <Route path="/reset-password" element={<ResetPasswordPage />} />
                            <Route path="*" element={<Navigate to="/" />} />
                        </Routes>
                    </div>
                </main>
            </div>
        </Router>
    );
};

const SidebarLink = ({ item }) => {
    const location = useLocation();
    const isActive = location.pathname === item.path;

    return (
        <Link
            to={item.path}
            className={`flex items-center justify-between p-4 rounded-2xl font-bold transition-all group animate-slide-up ${isActive
                    ? 'bg-success text-white'
                    : 'text-slate-400 hover:text-white hover:bg-white/5'
                }`}
        >
            <div className="flex items-center gap-4">
                <item.icon size={20} className={isActive ? 'text-white' : 'text-slate-500 group-hover:text-success'} />
                <span className="text-[15px] font-bold">{item.name}</span>
            </div>
            {isActive && <ChevronRight size={16} className="text-white/50" />}
        </Link>
    );
};

export default App;
