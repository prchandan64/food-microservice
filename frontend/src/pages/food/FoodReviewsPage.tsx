import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { foodApi } from '../../api/foodClient';
import { Restaurant, Review } from '../../types/food';
import {
  Star,
  CheckCircle2,
  UtensilsCrossed,
  Filter,
  ArrowRight,
  MessageSquare,
  Sparkles,
} from 'lucide-react';

const getFriendlyName = (name: string): string => {
  if (name.includes('Central Canteen')) return 'Central Canteen';
  if (name.includes('Shilp Café')) return 'Shilp Café';
  if (name.includes('Dragon Wok')) return 'Dragon Wok';
  if (name.includes('Green Bowl')) return 'Green Bowl';
  if (name.includes('Veerashyva')) return 'Veerashyva Idli';
  if (name.includes('Shreeshaila')) return 'Shreeshaila';
  if (name.includes('Cart-o-Cafe')) return 'Cart-o-Cafe';
  if (name.includes('Donne Biriyani')) return 'Donne Biriyani';
  if (name.includes('Yablaka')) return 'Yablaka Treats';
  if (name.includes('Raghavendra')) return 'Sri Raghavendra';
  if (name.includes('Halli Sobagu')) return 'Halli Sobagu';
  if (name.includes('Subway')) return 'Subway';
  return name.length > 18 ? name.slice(0, 16) + '...' : name;
};

export const FoodReviewsPage: React.FC = () => {
  const [restaurants, setRestaurants] = useState<Restaurant[]>([]);
  const [selectedRestaurantId, setSelectedRestaurantId] = useState<string>('all');
  const [reviews, setReviews] = useState<Review[]>([]);
  const [loading, setLoading] = useState<boolean>(true);

  useEffect(() => {
    const loadRestaurants = async () => {
      try {
        const data = await foodApi.listRestaurants();
        setRestaurants(data);
        if (data.length > 0) {
          // Load reviews for first restaurant or all
          loadReviewsFor(data[0].restaurant_id);
        }
      } catch (e) {
        console.error('Failed to load restaurants for reviews:', e);
      } finally {
        setLoading(false);
      }
    };
    loadRestaurants();
  }, []);

  const loadReviewsFor = async (rId: string) => {
    try {
      setLoading(true);
      const revs = await foodApi.getRestaurantReviews(rId);
      setReviews(revs);
      setSelectedRestaurantId(rId);
    } catch (e) {
      console.error('Failed to load reviews:', e);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto font-sans">
      {/* Banner */}
      <div className="bg-white rounded-3xl border border-slate-200 p-6 sm:p-8 shadow-xs">
        <div className="inline-flex items-center space-x-2 bg-amber-50 text-amber-900 border border-amber-200/60 px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider mb-2">
          <Star className="w-3.5 h-3.5 text-amber-600 fill-amber-400" />
          <span>Verified Dining Feedback</span>
        </div>
        <h1 className="text-2xl sm:text-3xl font-black text-slate-900 tracking-tight">
          Vidyashilp Campus Restaurant Reviews
        </h1>
        <p className="text-slate-500 text-xs sm:text-sm mt-1 max-w-2xl">
          Real dining ratings and feedback submitted by verified university students upon completing order counter pickups.
        </p>

        {/* Restaurant Selector Tabs */}
        <div className="flex flex-wrap gap-2 mt-5 pt-4 border-t border-slate-100">
          <button
            onClick={async () => {
              setSelectedRestaurantId('all');
              setLoading(true);
              try {
                // Gather reviews from primary campus spots
                const results = await Promise.all(
                  restaurants.slice(0, 4).map((r) => foodApi.getRestaurantReviews(r.restaurant_id).catch(() => []))
                );
                setReviews(results.flat());
              } catch (e) {
                console.error('Failed to load combined reviews:', e);
              } finally {
                setLoading(false);
              }
            }}
            className={`px-3 py-1.5 rounded-xl text-xs font-bold transition flex items-center space-x-1.5 ${
              selectedRestaurantId === 'all'
                ? 'bg-amber-600 text-white shadow-xs'
                : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
            }`}
          >
            <span>All Restaurants</span>
          </button>
          {restaurants.map((r) => (
            <button
              key={r.restaurant_id}
              onClick={() => loadReviewsFor(r.restaurant_id)}
              className={`px-3 py-1.5 rounded-xl text-xs font-bold transition flex items-center space-x-1.5 ${
                selectedRestaurantId === r.restaurant_id
                  ? 'bg-amber-600 text-white shadow-xs'
                  : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
              }`}
            >
              <span>{getFriendlyName(r.name)}</span>
              <span className="text-[10px] opacity-80">★ {Number(r.rating).toFixed(1)}</span>
            </button>
          ))}
        </div>
      </div>

      {/* Reviews List */}
      <div className="space-y-4">
        {loading ? (
          <div className="p-12 text-center text-xs text-slate-400 font-medium bg-white rounded-3xl border border-slate-200">
            Loading student reviews...
          </div>
        ) : reviews.length === 0 ? (
          <div className="p-12 text-center bg-white rounded-3xl border border-slate-200 space-y-3">
            <MessageSquare className="w-10 h-10 text-slate-300 mx-auto" />
            <h3 className="font-extrabold text-sm text-slate-800">No student reviews yet for this spot</h3>
            <p className="text-xs text-slate-500 max-w-md mx-auto">
              Be the first to review! Place an order, pick it up with your 6-digit verification code, and leave verified feedback.
            </p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {reviews.map((rev) => (
              <div
                key={rev.review_id}
                className="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <div className="flex items-center space-x-2">
                      <div className="w-8 h-8 rounded-full bg-gradient-to-tr from-amber-600 to-orange-500 text-white flex items-center justify-center font-bold text-xs">
                        {rev.user_full_name?.[0] || 'S'}
                      </div>
                      <div>
                        <div className="font-bold text-xs text-slate-900">{rev.user_full_name || 'Verified Student'}</div>
                        <div className="text-[10px] text-slate-400">
                          {new Date(rev.created_at).toLocaleDateString()}
                        </div>
                      </div>
                    </div>

                    <div className="flex items-center space-x-1 bg-amber-50 px-2 py-1 rounded-lg border border-amber-200/60">
                      <Star className="w-3.5 h-3.5 fill-amber-400 text-amber-500" />
                      <span className="text-xs font-black text-amber-900">{rev.rating}.0</span>
                    </div>
                  </div>

                  <p className="text-xs text-slate-700 leading-relaxed mt-3">
                    "{rev.comment}"
                  </p>
                </div>

                <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-[11px]">
                  <span className="inline-flex items-center space-x-1 text-emerald-700 font-bold bg-emerald-50 px-2 py-0.5 rounded-md">
                    <CheckCircle2 className="w-3 h-3 text-emerald-600" />
                    <span>Verified Order Pickup</span>
                  </span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
