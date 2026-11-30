import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { foodApi } from '../../api/foodClient';
import { Restaurant, TransitStopsResult } from '../../types/food';
import {
  Bus,
  MapPin,
  Clock,
  ArrowRight,
  Store,
  CheckCircle2,
  AlertTriangle,
  RotateCcw,
  Sparkles,
  UtensilsCrossed,
} from 'lucide-react';

export const FoodPickupPlanningPage: React.FC = () => {
  const navigate = useNavigate();

  const [transitData, setTransitData] = useState<TransitStopsResult | null>(null);
  const [selectedStopId, setSelectedStopId] = useState<string | null>(null);
  const [restaurantsNearStop, setRestaurantsNearStop] = useState<Restaurant[]>([]);
  const [loadingStops, setLoadingStops] = useState<boolean>(true);
  const [loadingRestaurants, setLoadingRestaurants] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  const fetchStops = async () => {
    try {
      setLoadingStops(true);
      setError(null);
      const res = await foodApi.getTransitStops();
      setTransitData(res);

      // Default select first available stop if present
      if (res.stops && res.stops.length > 0) {
        setSelectedStopId(res.stops[0].stop_id);
      }
    } catch (err: any) {
      console.warn('Transit stop retrieval failed:', err);
      setError('Transportation service is temporarily unavailable. Displaying standalone dining halls.');
    } finally {
      setLoadingStops(false);
    }
  };

  useEffect(() => {
    fetchStops();
  }, []);

  // Fetch restaurants when a stop is selected
  useEffect(() => {
    if (!selectedStopId) return;

    const loadRestaurantsForStop = async () => {
      try {
        setLoadingRestaurants(true);
        const data = await foodApi.getRestaurantsNearStop(selectedStopId);
        setRestaurantsNearStop(data);
      } catch (err: any) {
        console.error('Failed to load restaurants for stop:', err);
      } finally {
        setLoadingRestaurants(false);
      }
    };

    loadRestaurantsForStop();
  }, [selectedStopId]);

  // Auto-select first stop once loaded
  useEffect(() => {
    if (transitData?.stops && transitData.stops.length > 0 && !selectedStopId) {
      setSelectedStopId(transitData.stops[0].stop_id);
    }
  }, [transitData, selectedStopId]);

  const selectedStop = transitData?.stops.find((s) => s.stop_id === selectedStopId);
  const selectedStopName = selectedStop ? (selectedStop.name || (selectedStop as any).stop_name || 'Campus Transit Point') : null;
  const selectedStopCode = selectedStop ? (selectedStop.code || (selectedStop as any).stop_code || 'VU-POINT') : null;

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 py-6 space-y-6 font-sans">
      {/* 1. Header Hero Card */}
      <div className="rounded-3xl bg-gradient-to-r from-emerald-700 via-teal-700 to-cyan-800 text-white p-8 sm:p-10 shadow-xl space-y-3">
        <div className="inline-flex items-center space-x-2 bg-white/20 backdrop-blur-md px-3 py-1 rounded-full text-xs font-semibold tracking-wide uppercase">
          <Bus className="w-3.5 h-3.5 text-emerald-300" />
          <span>Cross-Microservice Integration</span>
        </div>
        <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight">
          Transit Stop Meal Pickup Planning
        </h1>
        <p className="text-xs sm:text-sm text-emerald-100 max-w-2xl leading-relaxed">
          Order food while you are on the campus bus or shuttle. Pick it up piping hot right as you disembark at your campus terminal without waiting in line!
        </p>
      </div>

      {/* 2. Failure Isolation Warning Banner (if Transportation is unreachable) */}
      {(transitData?.status === 'UNAVAILABLE' || transitData?.status === 'FALLBACK_STANDALONE') && (
        <div className="bg-amber-50 border border-amber-300 text-amber-900 rounded-2xl p-4 flex items-start space-x-3 text-xs shadow-sm">
          <AlertTriangle className="w-5 h-5 text-amber-600 flex-shrink-0 mt-0.5" />
          <div>
            <div className="font-bold">Campus Standalone Transit Notice</div>
            <div className="text-amber-800 text-[11px] mt-0.5">
              Transportation microservice is offline ({transitData.error}).
              Operating in resilient standalone mode with verified Vidyashilp campus shuttle terminals.
            </div>
          </div>
        </div>
      )}

      {/* 3. Stop Selector & Associated Kitchens */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Left Column: Transit Stops Selector */}
        <div className="bg-white rounded-2xl border border-slate-200 p-5 space-y-4 shadow-sm">
          <div className="flex items-center justify-between border-b border-slate-100 pb-2">
            <div className="flex items-center space-x-2 text-slate-900 font-bold text-sm">
              <Bus className="w-4 h-4 text-emerald-600" />
              <span>Campus Transit Stops</span>
            </div>
            <button
              onClick={fetchStops}
              className="text-slate-400 hover:text-slate-700 p-1"
              title="Refresh Stops"
            >
              <RotateCcw className="w-3.5 h-3.5" />
            </button>
          </div>

          {loadingStops ? (
            <div className="py-8 text-center">
              <div className="inline-block animate-spin rounded-full h-6 w-6 border-2 border-emerald-600 border-t-transparent" />
              <p className="text-xs text-slate-400 mt-2">Connecting to Transportation service...</p>
            </div>
          ) : !transitData?.stops || transitData.stops.length === 0 ? (
            <div className="p-4 text-center text-xs text-slate-500 bg-slate-50 rounded-xl">
              No live bus stops reported by Transportation service.
            </div>
          ) : (
            <div className="space-y-2 max-h-[480px] overflow-y-auto pr-1">
              {transitData.stops.map((stop) => {
                const isSelected = stop.stop_id === selectedStopId;
                const stopName = stop.name || (stop as any).stop_name || 'Vidyashilp Campus Transit Stop';
                const stopCode = stop.code || (stop as any).stop_code || 'VU-STOP';

                return (
                  <button
                    key={stop.stop_id}
                    type="button"
                    onClick={() => setSelectedStopId(stop.stop_id)}
                    className={`w-full text-left p-3 rounded-xl border transition flex items-start justify-between ${
                      isSelected
                        ? 'border-emerald-500 bg-emerald-50 text-emerald-950 font-bold shadow-xs'
                        : 'border-slate-200 hover:bg-slate-50 text-slate-700'
                    }`}
                  >
                    <div className="space-y-0.5">
                      <div className="text-xs font-bold text-slate-900">{stopName}</div>
                      <div className="text-[10px] text-slate-500 font-mono">{stopCode}</div>
                    </div>
                    {isSelected && (
                      <CheckCircle2 className="w-4 h-4 text-emerald-600 flex-shrink-0 mt-0.5" />
                    )}
                  </button>
                );
              })}
            </div>
          )}
        </div>

        {/* Right Column: Restaurants Near Selected Stop */}
        <div className="md:col-span-2 space-y-4">
          <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-100 pb-3">
              <div>
                <span className="text-[10px] font-bold uppercase tracking-wider text-emerald-700 block">
                  Disembarking Destination
                </span>
                <h2 className="text-base font-extrabold text-slate-900">
                  {selectedStopName || 'Select a Transit Stop'}
                </h2>
              </div>
              {selectedStopCode && (
                <span className="text-xs font-mono font-bold bg-slate-100 text-slate-700 px-2.5 py-1 rounded-md self-start">
                  {selectedStopCode}
                </span>
              )}
            </div>

            {loadingRestaurants ? (
              <div className="py-12 text-center">
                <div className="inline-block animate-spin rounded-full h-6 w-6 border-2 border-emerald-600 border-t-transparent" />
                <p className="text-xs text-slate-400 mt-2">Locating kitchens within walking distance...</p>
              </div>
            ) : restaurantsNearStop.length === 0 ? (
              <div className="p-8 text-center space-y-2 bg-slate-50 rounded-xl">
                <Store className="w-8 h-8 text-slate-300 mx-auto" />
                <p className="text-xs font-semibold text-slate-600">
                  No registered restaurants linked directly to this transit stop yet.
                </p>
                <Link
                  to="/food"
                  className="inline-block text-xs text-emerald-700 font-bold hover:underline"
                >
                  Browse all campus restaurants instead →
                </Link>
              </div>
            ) : (
              <div className="space-y-3">
                <p className="text-xs text-slate-500">
                  Found {restaurantsNearStop.length} eateries within walking distance of this bus terminal:
                </p>

                {restaurantsNearStop.map((r) => (
                  <div
                    key={r.restaurant_id}
                    onClick={() => navigate(`/food/restaurants/${r.restaurant_id}`)}
                    className="p-4 rounded-xl border border-slate-200 hover:border-emerald-400 hover:shadow-md transition cursor-pointer flex flex-col sm:flex-row sm:items-center justify-between gap-4 group"
                  >
                    <div className="space-y-1">
                      <div className="flex items-center space-x-2">
                        <span className="font-bold text-sm text-slate-900 group-hover:text-emerald-700 transition">
                          {r.name}
                        </span>
                        <span className="text-[10px] font-bold bg-amber-100 text-amber-800 px-2 py-0.5 rounded">
                          {r.cuisine_type}
                        </span>
                      </div>
                      <p className="text-xs text-slate-500 line-clamp-1">{r.location}</p>
                      <div className="flex items-center space-x-3 text-[11px] text-slate-400">
                        <span>★ {Number(r.rating).toFixed(2)} rating</span>
                        <span>• ~{r.estimated_prep_time_minutes} min prep time</span>
                      </div>
                    </div>

                    <div className="flex items-center space-x-3 self-end sm:self-center">
                      <span className="text-xs font-bold text-emerald-700 bg-emerald-50 px-3 py-1.5 rounded-lg border border-emerald-100">
                        Order for Arrival
                      </span>
                      <ArrowRight className="w-4 h-4 text-emerald-600 group-hover:translate-x-1 transition" />
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
