import React, { useState, useEffect } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useFoodAuth } from '../../context/FoodAuthContext';
import { foodApi } from '../../api/foodClient';
import { FoodAuthModal } from './FoodAuthModal';
import {
  UtensilsCrossed,
  ShoppingBag,
  Sparkles,
  MapPin,
  Clock,
  User,
  LogOut,
  ChevronDown,
  Menu,
  X,
  ChefHat,
  ShieldAlert,
  Star,
  Bus,
} from 'lucide-react';

interface FoodHeaderProps {
  onToggleSidebar?: () => void;
  sidebarOpen?: boolean;
}

export const FoodHeader: React.FC<FoodHeaderProps> = ({ onToggleSidebar, sidebarOpen }) => {
  const { user, role, isAuthenticated, logout, demoLogin } = useFoodAuth();
  const location = useLocation();
  const navigate = useNavigate();

  const [authModalOpen, setAuthModalOpen] = useState(false);
  const [profileDropdownOpen, setProfileDropdownOpen] = useState(false);
  const [cartCount, setCartCount] = useState<number>(0);

  // Poll or refresh cart count when authenticated
  useEffect(() => {
    if (!isAuthenticated) {
      setCartCount(0);
      return;
    }
    const updateCartBadge = async () => {
      try {
        const cart = await foodApi.getCart();
        setCartCount(cart?.total_items_count || 0);
      } catch {
        // Ignored if cart is empty
      }
    };
    updateCartBadge();
    const interval = setInterval(updateCartBadge, 8000);
    return () => clearInterval(interval);
  }, [isAuthenticated, location.pathname]);

  const isActive = (path: string) => {
    if (path === '/food' && location.pathname === '/food') return true;
    if (path !== '/food' && location.pathname.startsWith(path)) return true;
    return false;
  };

  return (
    <>
      <header className="sticky top-0 z-40 bg-white/95 backdrop-blur-md border-b border-slate-200/80 shadow-xs font-sans overflow-x-clip">
        <div className="max-w-7xl mx-auto px-4 sm:px-6">
          <div className="flex items-center justify-between h-16 gap-3">
            {/* Left: Mobile Toggle & Brand Logo */}
            <div className="flex items-center space-x-2 sm:space-x-3 shrink-0">
              {onToggleSidebar && (
                <button
                  onClick={onToggleSidebar}
                  title="Toggle Food Navigation"
                  className="p-2 rounded-xl text-slate-500 hover:text-slate-800 hover:bg-slate-100 transition lg:hidden shrink-0"
                >
                  {sidebarOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
                </button>
              )}

              <Link to="/food" className="flex items-center space-x-2.5 sm:space-x-3 group shrink-0">
                <div className="w-9 h-9 sm:w-10 sm:h-10 rounded-2xl bg-gradient-to-tr from-amber-600 via-orange-500 to-rose-500 text-white flex items-center justify-center shadow-md shadow-orange-500/20 group-hover:scale-105 transition-transform duration-200 shrink-0">
                  <UtensilsCrossed className="w-5 h-5" />
                </div>
                <div className="shrink-0">
                  <div className="flex items-center space-x-1.5">
                    <span className="text-[10px] font-extrabold tracking-wider uppercase text-amber-700 bg-amber-50 px-1.5 py-0.5 rounded-md border border-amber-200/60 whitespace-nowrap">
                      Vidyashilp University
                    </span>
                    <span className="text-[10px] text-slate-400 font-medium hidden sm:inline whitespace-nowrap">
                      • Food Service
                    </span>
                  </div>
                  <h1 className="text-sm sm:text-base md:text-lg font-black text-slate-900 tracking-tight leading-none mt-0.5 whitespace-nowrap">
                    Campus Food Service
                  </h1>
                </div>
              </Link>
            </div>

            {/* Middle: Desktop Nav Links (Visible on large screens) */}
            <nav className="hidden xl:flex items-center space-x-1 shrink-0">
              <Link
                to="/food"
                className={`px-3 py-1.5 rounded-xl text-xs font-bold transition whitespace-nowrap ${
                  isActive('/food') && location.pathname === '/food'
                    ? 'bg-amber-100 text-amber-900 font-extrabold shadow-2xs'
                    : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100'
                }`}
              >
                Explore Dining
              </Link>
              <Link
                to="/food/map"
                className={`px-3 py-1.5 rounded-xl text-xs font-bold transition flex items-center space-x-1.5 whitespace-nowrap ${
                  isActive('/food/map')
                    ? 'bg-amber-100 text-amber-900 font-extrabold shadow-2xs'
                    : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100'
                }`}
              >
                <MapPin className="w-3.5 h-3.5 text-amber-600" />
                <span>Campus Map</span>
              </Link>
              <Link
                to="/food/recommendations"
                className={`px-3 py-1.5 rounded-xl text-xs font-bold transition flex items-center space-x-1.5 whitespace-nowrap ${
                  isActive('/food/recommendations')
                    ? 'bg-amber-100 text-amber-900 font-extrabold shadow-2xs'
                    : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100'
                }`}
              >
                <Sparkles className="w-3.5 h-3.5 text-amber-600" />
                <span>Recommendations</span>
              </Link>
              <Link
                to="/food/pickup"
                className={`px-3 py-1.5 rounded-xl text-xs font-bold transition flex items-center space-x-1.5 whitespace-nowrap ${
                  isActive('/food/pickup')
                    ? 'bg-amber-100 text-amber-900 font-extrabold shadow-2xs'
                    : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100'
                }`}
              >
                <MapPin className="w-3.5 h-3.5 text-amber-600" />
                <span>Transit Meal Planning</span>
              </Link>
              <Link
                to="/food/reviews"
                className={`px-3 py-1.5 rounded-xl text-xs font-bold transition flex items-center space-x-1.5 whitespace-nowrap ${
                  isActive('/food/reviews')
                    ? 'bg-amber-100 text-amber-900 font-extrabold shadow-2xs'
                    : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100'
                }`}
              >
                <Star className="w-3.5 h-3.5 text-amber-600" />
                <span>Reviews</span>
              </Link>
            </nav>

            {/* Right: Cart Button & Authentication Controls */}
            <div className="flex items-center space-x-2 sm:space-x-3 shrink-0">
              {/* Shopping Cart Button */}
              <Link
                to="/food/cart"
                className="relative p-2.5 rounded-xl bg-slate-100 hover:bg-amber-100 text-slate-700 hover:text-amber-900 transition flex items-center justify-center group"
                title="View your food cart"
              >
                <ShoppingBag className="w-4 h-4 text-slate-600 group-hover:text-amber-800 transition" />
                {cartCount > 0 && (
                  <span className="absolute -top-1 -right-1 w-5 h-5 rounded-full bg-orange-600 text-white font-extrabold text-[10px] flex items-center justify-center shadow-sm animate-pulse">
                    {cartCount}
                  </span>
                )}
              </Link>

              {/* User Account / Sign In */}
              {isAuthenticated && user ? (
                <div className="relative">
                  <button
                    onClick={() => setProfileDropdownOpen(!profileDropdownOpen)}
                    className="flex items-center space-x-2 p-1.5 pr-2.5 rounded-xl border border-slate-200 hover:border-amber-400 bg-white hover:bg-amber-50/50 transition cursor-pointer"
                  >
                    <div className="w-7 h-7 rounded-lg bg-gradient-to-tr from-amber-600 to-orange-500 text-white flex items-center justify-center font-bold text-xs shadow-2xs">
                      {user.full_name?.[0] || 'U'}
                    </div>
                    <div className="text-left hidden sm:block">
                      <div className="text-xs font-bold text-slate-900 leading-tight truncate max-w-[110px]">
                        {user.full_name.split(' ')[0]}
                      </div>
                      <div className="text-[10px] font-extrabold uppercase tracking-wider text-amber-700 leading-none">
                        {role}
                      </div>
                    </div>
                    <ChevronDown className="w-3.5 h-3.5 text-slate-400" />
                  </button>

                  {/* Profile Dropdown */}
                  {profileDropdownOpen && (
                    <div className="absolute right-0 mt-2 w-64 bg-white rounded-2xl shadow-xl border border-slate-200 p-2 z-50 animate-fadeIn font-sans">
                      <div className="p-2.5 border-b border-slate-100 mb-1">
                        <div className="font-bold text-sm text-slate-900">{user.full_name}</div>
                        <div className="text-xs text-slate-500 truncate">{user.email}</div>
                        <div className="mt-1.5">
                          <span className="inline-block px-2 py-0.5 rounded-full text-[10px] font-extrabold bg-amber-100 text-amber-800 border border-amber-200">
                            Role: {role}
                          </span>
                        </div>
                      </div>

                      <div className="space-y-0.5">
                        <Link
                          to="/food/orders"
                          onClick={() => setProfileDropdownOpen(false)}
                          className="flex items-center space-x-2 px-3 py-2 rounded-xl text-xs font-bold text-slate-700 hover:bg-slate-100 transition"
                        >
                          <ShoppingBag className="w-4 h-4 text-slate-400" />
                          <span>My Food Orders</span>
                        </Link>

                        {(role === 'VENDOR' || role === 'ADMIN') && (
                          <Link
                            to="/food/vendor"
                            onClick={() => setProfileDropdownOpen(false)}
                            className="flex items-center space-x-2 px-3 py-2 rounded-xl text-xs font-bold text-orange-700 bg-orange-50/70 hover:bg-orange-100 transition"
                          >
                            <ChefHat className="w-4 h-4 text-orange-600" />
                            <span>Vendor Kitchen Portal</span>
                          </Link>
                        )}

                        {role === 'ADMIN' && (
                          <Link
                            to="/food/admin"
                            onClick={() => setProfileDropdownOpen(false)}
                            className="flex items-center space-x-2 px-3 py-2 rounded-xl text-xs font-bold text-purple-700 bg-purple-50/70 hover:bg-purple-100 transition"
                          >
                            <ShieldAlert className="w-4 h-4 text-purple-600" />
                            <span>Campus Food Admin</span>
                          </Link>
                        )}
                      </div>

                      {/* Quick Persona Switcher for Viva / Evaluation */}
                      <div className="mt-2 pt-2 border-t border-slate-100">
                        <div className="px-3 py-1 text-[10px] font-bold uppercase tracking-wider text-slate-400">
                          Switch Demo Persona
                        </div>
                        <div className="grid grid-cols-2 gap-1 px-1">
                          <button
                            onClick={() => { demoLogin('student_alex'); setProfileDropdownOpen(false); }}
                            className="text-left px-2 py-1.5 rounded-lg text-[11px] font-semibold text-slate-600 hover:bg-slate-100"
                          >
                            • Alex (Student)
                          </button>
                          <button
                            onClick={() => { demoLogin('vendor_chef'); setProfileDropdownOpen(false); }}
                            className="text-left px-2 py-1.5 rounded-lg text-[11px] font-semibold text-orange-700 hover:bg-orange-50"
                          >
                            • Chef (Vendor)
                          </button>
                          <button
                            onClick={() => { demoLogin('student_maya'); setProfileDropdownOpen(false); }}
                            className="text-left px-2 py-1.5 rounded-lg text-[11px] font-semibold text-slate-600 hover:bg-slate-100"
                          >
                            • Maya (Student)
                          </button>
                          <button
                            onClick={() => { demoLogin('admin_sarah'); setProfileDropdownOpen(false); }}
                            className="text-left px-2 py-1.5 rounded-lg text-[11px] font-semibold text-purple-700 hover:bg-purple-50"
                          >
                            • Sarah (Admin)
                          </button>
                        </div>
                      </div>

                      <div className="mt-2 pt-2 border-t border-slate-100">
                        <button
                          onClick={() => { logout(); setProfileDropdownOpen(false); }}
                          className="w-full flex items-center space-x-2 px-3 py-2 rounded-xl text-xs font-bold text-rose-600 hover:bg-rose-50 transition"
                        >
                          <LogOut className="w-4 h-4" />
                          <span>Sign Out</span>
                        </button>
                      </div>
                    </div>
                  )}
                </div>
              ) : (
                <button
                  onClick={() => setAuthModalOpen(true)}
                  className="inline-flex items-center space-x-1.5 bg-gradient-to-r from-amber-600 to-orange-600 hover:from-amber-700 hover:to-orange-700 text-white px-3.5 py-2 rounded-xl text-xs font-bold transition shadow-sm shadow-orange-500/20"
                >
                  <User className="w-3.5 h-3.5" />
                  <span>Sign In</span>
                </button>
              )}
            </div>
          </div>
        </div>
      </header>

      {/* Auth Modal */}
      <FoodAuthModal
        isOpen={authModalOpen}
        onClose={() => setAuthModalOpen(false)}
      />
    </>
  );
};
