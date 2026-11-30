import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { useFoodAuth } from '../../context/FoodAuthContext';
import {
  UtensilsCrossed,
  MapPin,
  ShoppingBag,
  Clock,
  Sparkles,
  Bus,
  Star,
  ChefHat,
  ShieldAlert,
  User,
  CheckCircle2,
  Lock,
  Layers,
  ArrowRight,
  X,
} from 'lucide-react';

interface FoodSidebarProps {
  isOpen: boolean;
  onClose: () => void;
}

export const FoodSidebar: React.FC<FoodSidebarProps> = ({ isOpen, onClose }) => {
  const { user, role, isAuthenticated, demoLogin } = useFoodAuth();
  const location = useLocation();

  const isActive = (path: string) => {
    if (path === '/food' && location.pathname === '/food') return true;
    if (path !== '/food' && location.pathname.startsWith(path)) return true;
    return false;
  };

  const navLinks = [
    { label: 'Explore Dining', path: '/food', icon: UtensilsCrossed, badge: '12' },
    { label: 'Campus Food Map', path: '/food/map', icon: MapPin },
    { label: 'My Cart', path: '/food/cart', icon: ShoppingBag },
    { label: 'My Orders & Pass', path: '/food/orders', icon: Clock },
    { label: 'Recommendations', path: '/food/recommendations', icon: Sparkles, badge: 'AI' },
    { label: 'Transit Meal Planning', path: '/food/pickup', icon: MapPin },
    { label: 'Verified Reviews', path: '/food/reviews', icon: Star },
  ];

  return (
    <>
      {/* Mobile Backdrop */}
      {isOpen && (
        <div
          onClick={onClose}
          className="fixed inset-0 z-50 bg-slate-900/50 backdrop-blur-xs lg:hidden"
        />
      )}

      {/* Sidebar Container */}
      <aside
        className={`fixed lg:sticky top-0 lg:top-16 left-0 z-50 lg:z-30 h-full lg:h-[calc(100vh-4rem)] w-64 bg-white border-r border-slate-200/80 flex flex-col justify-between transition-transform duration-200 font-sans shadow-xl lg:shadow-none ${
          isOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'
        }`}
      >
        <div className="flex-1 overflow-y-auto px-4 py-5 space-y-6">
          {/* Mobile-Only Drawer Header with Close Button */}
          <div className="flex lg:hidden items-center justify-between pb-3 border-b border-slate-100">
            <div className="flex items-center space-x-2">
              <div className="w-8 h-8 rounded-xl bg-gradient-to-tr from-amber-600 to-orange-500 text-white flex items-center justify-center font-bold text-xs shadow-xs">
                <UtensilsCrossed className="w-4 h-4" />
              </div>
              <span className="font-extrabold text-sm text-slate-900">Campus Navigation</span>
            </div>
            <button
              onClick={onClose}
              aria-label="Close navigation"
              className="p-1.5 rounded-lg text-slate-400 hover:text-slate-700 hover:bg-slate-100 transition"
            >
              <X className="w-5 h-5" />
            </button>
          </div>
          {/* Section 1: Student Dining Discovery */}
          <div>
            <div className="px-2 mb-2 text-[10px] font-extrabold uppercase tracking-wider text-amber-800/70">
              Campus Dining
            </div>
            <div className="space-y-1">
              {navLinks.map((item) => {
                const Icon = item.icon;
                const active = isActive(item.path);
                return (
                  <Link
                    key={item.path}
                    to={item.path}
                    onClick={onClose}
                    className={`flex items-center justify-between px-3 py-2.5 rounded-xl text-xs font-bold transition group ${
                      active
                        ? 'bg-amber-100 text-amber-950 font-black shadow-xs border border-amber-200/80'
                        : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100/80'
                    }`}
                  >
                    <div className="flex items-center space-x-3">
                      <Icon
                        className={`w-4 h-4 transition ${
                          active ? 'text-amber-700' : 'text-slate-400 group-hover:text-slate-600'
                        }`}
                      />
                      <span>{item.label}</span>
                    </div>
                    {item.badge && (
                      <span
                        className={`text-[10px] px-1.5 py-0.5 rounded-md font-extrabold ${
                          active ? 'bg-amber-200 text-amber-900' : 'bg-slate-100 text-slate-500'
                        }`}
                      >
                        {item.badge}
                      </span>
                    )}
                  </Link>
                );
              })}
            </div>
          </div>

          {/* Section 2: Vendor Operations */}
          <div>
            <div className="px-2 mb-2 text-[10px] font-extrabold uppercase tracking-wider text-orange-800/70 flex items-center justify-between">
              <span>Kitchen Operations</span>
              {role !== 'VENDOR' && role !== 'ADMIN' && (
                <span className="text-[9px] text-slate-400 font-medium">Vendor/Admin</span>
              )}
            </div>
            <div className="space-y-1">
              <Link
                to="/food/vendor"
                onClick={onClose}
                className={`flex items-center justify-between px-3 py-2.5 rounded-xl text-xs font-bold transition group ${
                  isActive('/food/vendor')
                    ? 'bg-orange-100 text-orange-950 font-black shadow-xs border border-orange-200'
                    : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100/80'
                }`}
              >
                <div className="flex items-center space-x-3">
                  <ChefHat
                    className={`w-4 h-4 transition ${
                      isActive('/food/vendor') ? 'text-orange-600' : 'text-slate-400 group-hover:text-orange-600'
                    }`}
                  />
                  <span>Vendor Kitchen Portal</span>
                </div>
                <span className="text-[10px] px-1.5 py-0.5 rounded-md bg-orange-100 text-orange-800 font-extrabold">
                  Live
                </span>
              </Link>
            </div>
          </div>

          {/* Section 3: Campus Food Governance */}
          <div>
            <div className="px-2 mb-2 text-[10px] font-extrabold uppercase tracking-wider text-purple-800/70 flex items-center justify-between">
              <span>Administration</span>
              {role !== 'ADMIN' && (
                <span className="text-[9px] text-slate-400 font-medium">Admin Only</span>
              )}
            </div>
            <div className="space-y-1">
              <Link
                to="/food/admin"
                onClick={onClose}
                className={`flex items-center justify-between px-3 py-2.5 rounded-xl text-xs font-bold transition group ${
                  isActive('/food/admin')
                    ? 'bg-purple-100 text-purple-950 font-black shadow-xs border border-purple-200'
                    : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100/80'
                }`}
              >
                <div className="flex items-center space-x-3">
                  <ShieldAlert
                    className={`w-4 h-4 transition ${
                      isActive('/food/admin') ? 'text-purple-600' : 'text-slate-400 group-hover:text-purple-600'
                    }`}
                  />
                  <span>Food Governance</span>
                </div>
              </Link>
            </div>
          </div>
        </div>

        {/* Bottom Section: Active Persona Card */}
        <div className="p-3 border-t border-slate-200/80 bg-slate-50/80">
          <div className="p-3 rounded-2xl bg-white border border-slate-200 shadow-2xs">
            <div className="flex items-center justify-between mb-2">
              <span className="text-[10px] font-extrabold uppercase tracking-wider text-slate-400">
                Active Session
              </span>
              <span className={`text-[10px] font-extrabold px-1.5 py-0.5 rounded-full ${
                role === 'ADMIN'
                  ? 'bg-purple-100 text-purple-800'
                  : role === 'VENDOR'
                  ? 'bg-orange-100 text-orange-800'
                  : 'bg-amber-100 text-amber-800'
              }`}>
                {role}
              </span>
            </div>

            <div className="text-xs font-extrabold text-slate-900 truncate">
              {isAuthenticated && user ? user.full_name : 'Guest User'}
            </div>
            <div className="text-[10px] text-slate-500 truncate mb-2">
              {isAuthenticated && user ? user.email : 'Sign in to place food orders'}
            </div>

            {/* Quick Demo Switcher Links */}
            <div className="pt-2 border-t border-slate-100 flex items-center justify-between text-[11px] font-bold">
              <button
                onClick={() => demoLogin('student_alex')}
                className="text-amber-700 bg-amber-50 hover:bg-amber-100 px-2 py-0.5 rounded-md transition"
              >
                Alex
              </button>
              <button
                onClick={() => demoLogin('vendor_chef')}
                className="text-orange-700 bg-orange-50 hover:bg-orange-100 px-2 py-0.5 rounded-md transition"
              >
                Chef
              </button>
              <button
                onClick={() => demoLogin('admin_sarah')}
                className="text-purple-700 bg-purple-50 hover:bg-purple-100 px-2 py-0.5 rounded-md transition"
              >
                Admin
              </button>
            </div>
          </div>
        </div>
      </aside>
    </>
  );
};
