import React, { useState } from 'react';
import { useFoodAuth } from '../../context/FoodAuthContext';
import {
  UtensilsCrossed,
  User,
  ChefHat,
  ShieldAlert,
  Sparkles,
  ArrowRight,
  X,
  Lock,
  Mail,
  CheckCircle2,
} from 'lucide-react';

interface FoodAuthModalProps {
  isOpen: boolean;
  onClose: () => void;
  defaultTab?: 'demo' | 'credentials';
}

export const FoodAuthModal: React.FC<FoodAuthModalProps> = ({
  isOpen,
  onClose,
  defaultTab = 'demo',
}) => {
  const { demoLogin, loginWithCredentials, isLoading } = useFoodAuth();
  const [tab, setTab] = useState<'demo' | 'credentials'>(defaultTab);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | null>(null);

  if (!isOpen) return null;

  const handleDemoSelect = async (persona: 'student_alex' | 'student_maya' | 'vendor_chef' | 'admin_sarah') => {
    try {
      setError(null);
      await demoLogin(persona);
      onClose();
    } catch (err: any) {
      setError(err.message || 'Demo authentication failed');
    }
  };

  const handleCredentialsSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!email.trim()) {
      setError('Please enter your email or student ID');
      return;
    }
    try {
      setError(null);
      await loginWithCredentials(email, password || 'password123');
      onClose();
    } catch (err: any) {
      setError(err.message || 'Login failed. Check your credentials.');
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-sm animate-fadeIn">
      <div className="relative w-full max-w-lg bg-white rounded-3xl shadow-2xl border border-amber-100 overflow-hidden font-sans">
        {/* Header Banner */}
        <div className="bg-gradient-to-r from-amber-600 via-orange-600 to-rose-600 p-6 text-white relative">
          <button
            onClick={onClose}
            className="absolute top-4 right-4 p-1.5 rounded-full bg-white/20 hover:bg-white/30 text-white transition"
          >
            <X className="w-5 h-5" />
          </button>
          <div className="flex items-center space-x-3 mb-2">
            <div className="w-10 h-10 rounded-2xl bg-white/20 backdrop-blur-md flex items-center justify-center shadow-inner">
              <UtensilsCrossed className="w-5 h-5 text-white" />
            </div>
            <div>
              <span className="text-[11px] font-bold uppercase tracking-wider text-amber-200 block">
                Vidyashilp University
              </span>
              <h2 className="text-xl font-extrabold text-white">Campus Food Portal Sign In</h2>
            </div>
          </div>
          <p className="text-amber-100 text-xs">
            Sign in as student to order meals, or access vendor kitchen queues and admin tools.
          </p>
        </div>

        {/* Tab Switcher */}
        <div className="flex border-b border-slate-100 bg-slate-50/80 px-6 pt-3">
          <button
            onClick={() => { setTab('demo'); setError(null); }}
            className={`pb-3 px-4 text-xs font-bold transition border-b-2 flex items-center space-x-1.5 ${
              tab === 'demo'
                ? 'border-amber-600 text-amber-700'
                : 'border-transparent text-slate-500 hover:text-slate-800'
            }`}
          >
            <Sparkles className="w-3.5 h-3.5" />
            <span>Academic Demo Personas</span>
          </button>
          <button
            onClick={() => { setTab('credentials'); setError(null); }}
            className={`pb-3 px-4 text-xs font-bold transition border-b-2 flex items-center space-x-1.5 ${
              tab === 'credentials'
                ? 'border-amber-600 text-amber-700'
                : 'border-transparent text-slate-500 hover:text-slate-800'
            }`}
          >
            <Lock className="w-3.5 h-3.5" />
            <span>Standard Login</span>
          </button>
        </div>

        {error && (
          <div className="mx-6 mt-4 p-3 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-xs font-semibold">
            {error}
          </div>
        )}

        <div className="p-6">
          {tab === 'demo' ? (
            <div className="space-y-3">
              <p className="text-xs text-slate-500 font-medium mb-3">
                Select an authorized university test persona to verify role-based features immediately:
              </p>

              {/* Student Alex */}
              <button
                onClick={() => handleDemoSelect('student_alex')}
                disabled={isLoading}
                className="w-full text-left p-3.5 rounded-2xl border border-slate-200 hover:border-amber-500 hover:bg-amber-50/60 transition group flex items-center justify-between"
              >
                <div className="flex items-center space-x-3">
                  <div className="w-10 h-10 rounded-xl bg-amber-100 text-amber-700 flex items-center justify-center font-bold text-sm">
                    AC
                  </div>
                  <div>
                    <div className="flex items-center space-x-2">
                      <span className="font-bold text-slate-900 text-sm">Alex Chen</span>
                      <span className="px-2 py-0.5 rounded-full text-[10px] font-extrabold bg-blue-100 text-blue-700">
                        STUDENT
                      </span>
                    </div>
                    <span className="text-[11px] text-slate-500 block">
                      alex.chen@vidyashilp.edu.in • Order meals, live pickup pass
                    </span>
                  </div>
                </div>
                <ArrowRight className="w-4 h-4 text-slate-400 group-hover:text-amber-600 group-hover:translate-x-1 transition" />
              </button>

              {/* Student Maya */}
              <button
                onClick={() => handleDemoSelect('student_maya')}
                disabled={isLoading}
                className="w-full text-left p-3.5 rounded-2xl border border-slate-200 hover:border-amber-500 hover:bg-amber-50/60 transition group flex items-center justify-between"
              >
                <div className="flex items-center space-x-3">
                  <div className="w-10 h-10 rounded-xl bg-rose-100 text-rose-700 flex items-center justify-center font-bold text-sm">
                    MP
                  </div>
                  <div>
                    <div className="flex items-center space-x-2">
                      <span className="font-bold text-slate-900 text-sm">Maya Patel</span>
                      <span className="px-2 py-0.5 rounded-full text-[10px] font-extrabold bg-blue-100 text-blue-700">
                        STUDENT
                      </span>
                    </div>
                    <span className="text-[11px] text-slate-500 block">
                      maya.patel@vidyashilp.edu.in • Food ordering & verified reviews
                    </span>
                  </div>
                </div>
                <ArrowRight className="w-4 h-4 text-slate-400 group-hover:text-amber-600 group-hover:translate-x-1 transition" />
              </button>

              {/* Vendor Chef Rajesh */}
              <button
                onClick={() => handleDemoSelect('vendor_chef')}
                disabled={isLoading}
                className="w-full text-left p-3.5 rounded-2xl border border-amber-300 bg-amber-50/40 hover:border-amber-600 hover:bg-amber-100/50 transition group flex items-center justify-between"
              >
                <div className="flex items-center space-x-3">
                  <div className="w-10 h-10 rounded-xl bg-orange-600 text-white flex items-center justify-center font-bold text-sm shadow-sm">
                    <ChefHat className="w-5 h-5" />
                  </div>
                  <div>
                    <div className="flex items-center space-x-2">
                      <span className="font-bold text-slate-900 text-sm">Chef Rajesh Sharma</span>
                      <span className="px-2 py-0.5 rounded-full text-[10px] font-extrabold bg-amber-200 text-amber-900">
                        VENDOR (Canteen)
                      </span>
                    </div>
                    <span className="text-[11px] text-slate-600 block">
                      Manage kitchen order queue, stock, verify 6-digit pickup code
                    </span>
                  </div>
                </div>
                <ArrowRight className="w-4 h-4 text-slate-400 group-hover:text-orange-600 group-hover:translate-x-1 transition" />
              </button>

              {/* Admin Sarah */}
              <button
                onClick={() => handleDemoSelect('admin_sarah')}
                disabled={isLoading}
                className="w-full text-left p-3.5 rounded-2xl border border-slate-200 hover:border-slate-800 hover:bg-slate-50 transition group flex items-center justify-between"
              >
                <div className="flex items-center space-x-3">
                  <div className="w-10 h-10 rounded-xl bg-slate-900 text-white flex items-center justify-center font-bold text-sm">
                    <ShieldAlert className="w-5 h-5" />
                  </div>
                  <div>
                    <div className="flex items-center space-x-2">
                      <span className="font-bold text-slate-900 text-sm">Sarah Jenkins</span>
                      <span className="px-2 py-0.5 rounded-full text-[10px] font-extrabold bg-slate-200 text-slate-800">
                        ADMIN
                      </span>
                    </div>
                    <span className="text-[11px] text-slate-500 block">
                      Campus dining manager • Stall applications & platform controls
                    </span>
                  </div>
                </div>
                <ArrowRight className="w-4 h-4 text-slate-400 group-hover:text-slate-900 group-hover:translate-x-1 transition" />
              </button>
            </div>
          ) : (
            <form onSubmit={handleCredentialsSubmit} className="space-y-4">
              <div>
                <label className="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
                  Vidyashilp Email / Username
                </label>
                <div className="relative">
                  <Mail className="w-4 h-4 text-slate-400 absolute left-3.5 top-3" />
                  <input
                    type="text"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="student.name@vidyashilp.edu.in"
                    className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-slate-200 text-xs font-semibold focus:outline-none focus:ring-2 focus:ring-amber-500"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
                  Password
                </label>
                <div className="relative">
                  <Lock className="w-4 h-4 text-slate-400 absolute left-3.5 top-3" />
                  <input
                    type="password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder="Enter your password"
                    className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-slate-200 text-xs font-semibold focus:outline-none focus:ring-2 focus:ring-amber-500"
                  />
                </div>
              </div>

              <button
                type="submit"
                disabled={isLoading}
                className="w-full py-3 rounded-xl bg-amber-600 hover:bg-amber-700 text-white font-bold text-xs transition shadow-md shadow-amber-600/20"
              >
                {isLoading ? 'Signing In...' : 'Sign In to Food Portal'}
              </button>
            </form>
          )}
        </div>
      </div>
    </div>
  );
};
