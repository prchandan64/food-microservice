import React, { useState, useEffect } from 'react';
import { foodApi } from '../../api/foodClient';
import { useFoodAuth } from '../../context/FoodAuthContext';
import {
  RestaurantApplication,
  Restaurant,
  FoodPlatformOverview,
} from '../../types/food';
import {
  ShieldAlert,
  CheckCircle2,
  XCircle,
  Clock,
  Store,
  DollarSign,
  TrendingUp,
  RotateCcw,
  AlertCircle,
  Building,
  ShieldCheck,
} from 'lucide-react';

export const FoodAdminPage: React.FC = () => {
  const { user, isAuthenticated, demoLogin, openAuthModal } = useFoodAuth();
  const [applications, setApplications] = useState<RestaurantApplication[]>([]);
  const [restaurants, setRestaurants] = useState<Restaurant[]>([]);
  const [overview, setOverview] = useState<FoodPlatformOverview | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [actionLoading, setActionLoading] = useState<string | null>(null);

  // Review modal
  const [evaluatingAppId, setEvaluatingAppId] = useState<string | null>(null);
  const [decision, setDecision] = useState<'APPROVED' | 'REJECTED'>('APPROVED');
  const [adminNotes, setAdminNotes] = useState<string>('Meets campus hygiene and nutritional guidelines.');

  const fetchAdminData = async () => {
    try {
      setLoading(true);
      const [apps, rests, ov] = await Promise.all([
        foodApi.getAdminApplications('ALL'),
        foodApi.listRestaurants(),
        foodApi.getFoodOverview(),
      ]);
      setApplications(apps);
      setRestaurants(rests);
      setOverview(ov);
    } catch (err: any) {
      console.error('Failed to load food admin data:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (isAuthenticated && user?.role === 'ADMIN') {
      fetchAdminData();
    } else {
      setLoading(false);
    }
  }, [isAuthenticated, user?.user_id, user?.role]);

  const handleReviewSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!evaluatingAppId) return;

    try {
      setActionLoading(evaluatingAppId);
      await foodApi.reviewApplication(evaluatingAppId, decision, adminNotes);
      setEvaluatingAppId(null);
      fetchAdminData();
    } catch (err: any) {
      alert(err.message || 'Failed to submit review');
    } finally {
      setActionLoading(null);
    }
  };

  const handleToggleRestaurant = async (restaurantId: string, currentActive: boolean) => {
    try {
      setActionLoading(restaurantId);
      await foodApi.toggleRestaurantStatus(restaurantId, !currentActive);
      fetchAdminData();
    } catch (err: any) {
      alert(err.message || 'Failed to update restaurant status');
    } finally {
      setActionLoading(null);
    }
  };

  if (!isAuthenticated || user?.role !== 'ADMIN') {
    return (
      <div className="max-w-3xl mx-auto px-4 py-12 font-sans space-y-6">
        <div className="bg-white rounded-3xl border border-slate-200 p-8 sm:p-10 text-center shadow-lg space-y-5">
          <div className="w-16 h-16 bg-amber-50 border border-amber-100 text-amber-700 rounded-2xl flex items-center justify-center mx-auto shadow-xs">
            <ShieldAlert className="w-8 h-8" />
          </div>
          <div>
            <span className="text-[11px] font-black uppercase tracking-wider text-amber-700 bg-amber-50 px-3 py-1 rounded-full border border-amber-200/60">
              Campus Administration
            </span>
            <h2 className="text-2xl font-extrabold text-slate-900 mt-3">
              Administrator Privileges Required
            </h2>
            <p className="text-xs sm:text-sm text-slate-600 max-w-lg mx-auto mt-2 leading-relaxed">
              Stall license reviews, regulatory inspections, hygiene approvals, and campus-wide revenue analytics are restricted to authorized university administrators.
            </p>
          </div>

          <div className="bg-slate-50 border border-slate-200 rounded-2xl p-4 text-xs text-slate-600 max-w-md mx-auto flex items-center justify-between">
            <span className="font-medium text-slate-500">Current Session:</span>
            <span className="font-extrabold text-slate-800">
              {isAuthenticated ? `${user?.full_name} (${user?.role})` : 'Unauthenticated Guest'}
            </span>
          </div>

          <div className="pt-2 flex flex-col sm:flex-row items-center justify-center gap-3">
            <button
              onClick={() => demoLogin('admin_sarah')}
              className="w-full sm:w-auto px-6 py-3 bg-amber-600 hover:bg-amber-700 text-white font-bold text-xs rounded-xl transition shadow-md flex items-center justify-center space-x-2"
            >
              <ShieldCheck className="w-4 h-4" />
              <span>Sign In as Sarah Jenkins (Campus Admin)</span>
            </button>
            <button
              onClick={openAuthModal}
              className="w-full sm:w-auto px-5 py-3 bg-white border border-slate-200 hover:bg-slate-50 text-slate-700 font-bold text-xs rounded-xl transition"
            >
              Switch Persona / Credentials
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-6 space-y-6 font-sans">
      {/* 1. Header */}
      <div className="rounded-3xl bg-slate-900 text-white p-8 shadow-xl space-y-3">
        <div className="inline-flex items-center space-x-2 bg-amber-500/20 text-amber-300 border border-amber-400/30 px-3 py-1 rounded-full text-xs font-semibold uppercase tracking-wider">
          <ShieldAlert className="w-3.5 h-3.5" />
          <span>Food Operations & Regulatory Command</span>
        </div>
        <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight">
          Food Microservice Administration
        </h1>
        <p className="text-xs sm:text-sm text-slate-300 max-w-2xl">
          Approve or reject vendor applications, manage campus dining facilities, and monitor platform transaction totals.
        </p>
      </div>

      {/* 2. Overview Metrics Cards */}
      {overview && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm flex flex-col justify-between min-h-[120px]">
            <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">
              Total Kitchens
            </span>
            <div className="text-2xl font-black text-slate-900">{overview.total_restaurants}</div>
            <div className="text-[11px] text-emerald-600 font-semibold">{overview.active_restaurants} currently active</div>
          </div>

          <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm flex flex-col justify-between min-h-[120px]">
            <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">
              Pending Applications
            </span>
            <div className="text-2xl font-black text-amber-600">{overview.pending_applications}</div>
            <div className="text-[11px] text-slate-400">Awaiting evaluation</div>
          </div>

          <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm flex flex-col justify-between min-h-[120px]">
            <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">
              Total Orders
            </span>
            <div className="text-2xl font-black text-indigo-700">{overview.total_orders}</div>
            <div className="text-[11px] text-slate-500">{overview.completed_orders} completed pickups</div>
          </div>

          <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm flex flex-col justify-between min-h-[120px]">
            <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider whitespace-nowrap">
              Gross Food Volume
            </span>
            <div className="text-2xl font-black text-emerald-700">₹{Number(overview.total_revenue).toFixed(2)}</div>
            <div className="text-[11px] text-slate-400">Campus transactions</div>
          </div>
        </div>
      )}

      {/* 3. Pending & Recent Applications */}
      <div className="bg-white rounded-2xl border border-slate-200 p-6 space-y-4 shadow-sm">
        <div className="flex items-center justify-between border-b border-slate-100 pb-3">
          <div>
            <h2 className="text-base font-extrabold text-slate-900">Restaurant Vendor Applications</h2>
            <p className="text-xs text-slate-500">Review applications submitted by prospective campus food vendors</p>
          </div>
          <button
            onClick={fetchAdminData}
            className="inline-flex items-center space-x-1.5 text-xs text-slate-600 hover:text-slate-900 bg-slate-100 hover:bg-slate-200 px-3 py-1.5 rounded-xl transition font-semibold"
            title="Refresh Data"
          >
            <RotateCcw className="w-3.5 h-3.5" />
            <span>Refresh</span>
          </button>
        </div>

        {applications.length === 0 ? (
          <div className="py-8 text-center text-xs text-slate-400">No applications on file.</div>
        ) : (
          <div className="divide-y divide-slate-100">
            {applications.map((app) => (
              <div key={app.application_id} className="py-4 flex flex-col md:flex-row md:items-center justify-between gap-4 text-xs">
                <div className="space-y-1">
                  <div className="flex items-center space-x-2">
                    <span className="font-bold text-slate-900 text-sm">{app.restaurant_name}</span>
                    <span className="bg-slate-100 text-slate-700 font-semibold px-2 py-0.5 rounded text-[10px]">
                      {app.cuisine_type}
                    </span>
                    <span
                      className={`font-bold px-2 py-0.5 rounded text-[10px] ${
                        app.status === 'APPROVED'
                          ? 'bg-emerald-100 text-emerald-800'
                          : app.status === 'REJECTED'
                          ? 'bg-rose-100 text-rose-800'
                          : 'bg-amber-100 text-amber-800'
                      }`}
                    >
                      {app.status}
                    </span>
                  </div>
                  <div className="text-slate-500">
                    Applicant: <strong>{app.applicant_name}</strong> ({app.applicant_email}) • Phone: {app.contact_phone}
                  </div>
                  <div className="text-slate-500">Location: {app.location}</div>
                  {app.description && (
                    <div className="text-slate-600 italic">"{app.description}"</div>
                  )}
                  {app.admin_notes && (
                    <div className="text-[11px] text-indigo-700">Admin Note: {app.admin_notes}</div>
                  )}
                </div>

                {app.status === 'PENDING' && (
                  <button
                    onClick={() => {
                      setEvaluatingAppId(app.application_id);
                      setDecision('APPROVED');
                      setAdminNotes('Meets campus hygiene and student nutritional standards.');
                    }}
                    className="bg-amber-600 hover:bg-amber-700 text-white font-bold px-4 py-2 rounded-xl self-start md:self-center transition shadow-sm"
                  >
                    Evaluate Application
                  </button>
                )}
              </div>
            ))}
          </div>
        )}
      </div>

      {/* 4. Registered Restaurants Management */}
      <div className="bg-white rounded-2xl border border-slate-200 p-6 space-y-4 shadow-sm">
        <h2 className="text-base font-extrabold text-slate-900">Approved Campus Kitchens</h2>
        <div className="divide-y divide-slate-100 text-xs">
          {restaurants.map((r) => (
            <div key={r.restaurant_id} className="py-3 flex items-center justify-between gap-4">
              <div>
                <div className="font-bold text-slate-900 text-sm">{r.name}</div>
                <div className="text-slate-500">{r.cuisine_type} • {r.location} • ★ {Number(r.rating).toFixed(2)}</div>
              </div>

              <div className="flex items-center space-x-2">
                <span
                  className={`px-2.5 py-1 rounded-full font-bold text-[10px] ${
                    r.is_active
                      ? 'bg-emerald-100 text-emerald-800'
                      : 'bg-rose-100 text-rose-800'
                  }`}
                >
                  {r.is_active ? 'OPERATIONAL' : 'DEACTIVATED'}
                </span>
                <button
                  onClick={() => handleToggleRestaurant(r.restaurant_id, r.is_active)}
                  disabled={actionLoading === r.restaurant_id}
                  className="border border-slate-300 hover:bg-slate-50 font-bold px-3 py-1 rounded-lg text-slate-700 transition"
                >
                  {r.is_active ? 'Deactivate' : 'Activate'}
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* 5. Evaluation Modal */}
      {evaluatingAppId && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-xs flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-3xl border border-slate-200 max-w-md w-full p-6 space-y-4 shadow-2xl">
            <h3 className="font-bold text-sm text-slate-900">Evaluate Vendor Application</h3>

            <form onSubmit={handleReviewSubmit} className="space-y-3 text-xs">
              <div>
                <label className="font-bold text-slate-700 block mb-1">Decision</label>
                <div className="grid grid-cols-2 gap-2">
                  <button
                    type="button"
                    onClick={() => setDecision('APPROVED')}
                    className={`py-2 rounded-xl font-bold transition ${
                      decision === 'APPROVED'
                        ? 'bg-emerald-600 text-white shadow-sm'
                        : 'bg-slate-100 text-slate-700'
                    }`}
                  >
                    Approve & Launch
                  </button>
                  <button
                    type="button"
                    onClick={() => setDecision('REJECTED')}
                    className={`py-2 rounded-xl font-bold transition ${
                      decision === 'REJECTED'
                        ? 'bg-rose-600 text-white shadow-sm'
                        : 'bg-slate-100 text-slate-700'
                    }`}
                  >
                    Reject Application
                  </button>
                </div>
              </div>

              <div>
                <label className="font-bold text-slate-700 block mb-1">Administrative Notes</label>
                <textarea
                  value={adminNotes}
                  onChange={(e) => setAdminNotes(e.target.value)}
                  rows={3}
                  className="w-full rounded-xl border border-slate-300 p-2.5"
                />
              </div>

              <div className="flex justify-end space-x-2 pt-2">
                <button
                  type="button"
                  onClick={() => setEvaluatingAppId(null)}
                  className="px-4 py-2 font-bold text-slate-600 hover:bg-slate-100 rounded-xl"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={actionLoading !== null}
                  className="bg-amber-600 hover:bg-amber-700 text-white font-bold px-4 py-2 rounded-xl shadow-sm"
                >
                  Confirm Decision
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
