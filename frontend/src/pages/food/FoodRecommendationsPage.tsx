import React, { useState, useEffect } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { foodApi } from '../../api/foodClient';
import { RecommendationResponse, RestaurantRecommendation, MenuItem } from '../../types/food';
import {
  Sparkles,
  Filter,
  CheckCircle2,
  Clock,
  ArrowRight,
  Plus,
  Star,
  Info,
  Banknote,
  RotateCcw,
} from 'lucide-react';

export const FoodRecommendationsPage: React.FC = () => {
  const navigate = useNavigate();

  const [dietary, setDietary] = useState<string>('ANY');
  const [cuisine, setCuisine] = useState<string>('All');
  const [maxBudget, setMaxBudget] = useState<number>(200);
  const [maxPrepTime, setMaxPrepTime] = useState<number>(20);

  const [recommendations, setRecommendations] = useState<RecommendationResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [addingItem, setAddingItem] = useState<string | null>(null);

  const fetchRecommendations = async () => {
    try {
      setLoading(true);
      const res = await foodApi.getRecommendations({
        dietary: dietary !== 'ANY' ? dietary : undefined,
        cuisine: cuisine !== 'All' ? cuisine : undefined,
        max_budget: maxBudget > 0 ? maxBudget : undefined,
        max_prep_time: maxPrepTime > 0 ? maxPrepTime : undefined,
      });
      setRecommendations(res);
    } catch (err: any) {
      console.error('Failed to load recommendations:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchRecommendations();
  }, [dietary, cuisine, maxBudget, maxPrepTime]);

  const handleQuickAdd = async (item: MenuItem) => {
    try {
      setAddingItem(item.item_id);
      await foodApi.addToCart(item.item_id, 1);
      navigate('/food/cart');
    } catch (err: any) {
      alert(err.message || 'Could not add to cart');
    } finally {
      setAddingItem(null);
    }
  };

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 py-6 space-y-6 font-sans">
      {/* Header */}
      <div className="rounded-3xl bg-gradient-to-r from-amber-600 via-orange-600 to-rose-600 text-white p-8 sm:p-10 shadow-xl space-y-3">
        <div className="inline-flex items-center space-x-2 bg-white/20 backdrop-blur-md px-3 py-1 rounded-full text-xs font-semibold tracking-wide uppercase">
          <Sparkles className="w-3.5 h-3.5 text-amber-200" />
          <span>Explainable Academic AI Scoring</span>
        </div>
        <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight">
          Smart Campus Meal Recommendations
        </h1>
        <p className="text-xs sm:text-sm text-amber-100 max-w-2xl leading-relaxed">
          Powered by Multi-Criteria Academic Scoring (MCA-SE). Dynamically matches your dietary constraints, schedule intervals, budget ceilings, and past university order preferences with full mathematical explainability.
        </p>
      </div>

      {/* Preferences Slider & Filters */}
      <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-4 text-xs">
        <div className="flex items-center justify-between border-b border-slate-100 pb-2">
          <div className="flex items-center space-x-2 font-bold text-slate-900 text-sm">
            <Filter className="w-4 h-4 text-amber-600" />
            <span>Customize Criteria</span>
          </div>
          <button
            onClick={fetchRecommendations}
            className="text-slate-500 hover:text-slate-800 flex items-center space-x-1"
          >
            <RotateCcw className="w-3.5 h-3.5" />
            <span>Recalculate</span>
          </button>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {/* Dietary */}
          <div className="space-y-1.5">
            <label className="font-bold text-slate-700">Dietary Restriction</label>
            <select
              value={dietary}
              onChange={(e) => setDietary(e.target.value)}
              className="w-full rounded-xl border border-slate-300 p-2 text-xs focus:ring-2 focus:ring-amber-500"
            >
              <option value="ANY">Any Diet</option>
              <option value="VEG">Vegetarian Only</option>
              <option value="VEGAN">Strictly Vegan</option>
              <option value="NON_VEG">Non-Vegetarian</option>
            </select>
          </div>

          {/* Cuisine */}
          <div className="space-y-1.5">
            <label className="font-bold text-slate-700">Cuisine Style</label>
            <select
              value={cuisine}
              onChange={(e) => setCuisine(e.target.value)}
              className="w-full rounded-xl border border-slate-300 p-2 text-xs focus:ring-2 focus:ring-amber-500 font-medium"
            >
              <option value="All">All Campus Cuisines</option>
              <option value="South Indian">South Indian & Thalis</option>
              <option value="Bakery">Artisan Bakery & Coffee</option>
              <option value="Asian">Asian Street Food & Dim Sum</option>
              <option value="Bowls">Salad Bowls & Juices</option>
              <option value="Thatte Idli">Traditional Thatte Idli</option>
              <option value="Jolada Rotti">North Karnataka Jolada Rotti</option>
              <option value="Biriyani">Donne Biryani & Kebabs</option>
              <option value="Fast Food">Sandwiches & Subs</option>
            </select>
          </div>

          {/* Max Budget */}
          <div className="space-y-1.5">
            <div className="flex justify-between font-bold text-slate-700">
              <span>Max Meal Budget</span>
              <span className="text-amber-700">₹{maxBudget}</span>
            </div>
            <input
              type="range"
              min={50}
              max={400}
              step={10}
              value={maxBudget}
              onChange={(e) => setMaxBudget(Number(e.target.value))}
              className="w-full accent-amber-600"
            />
          </div>

          {/* Max Prep Time */}
          <div className="space-y-1.5">
            <div className="flex justify-between font-bold text-slate-700">
              <span>Max Wait Time</span>
              <span className="text-amber-700">{maxPrepTime} mins</span>
            </div>
            <input
              type="range"
              min={5}
              max={45}
              step={5}
              value={maxPrepTime}
              onChange={(e) => setMaxPrepTime(Number(e.target.value))}
              className="w-full accent-amber-600"
            />
          </div>
        </div>
      </div>

      {/* Results */}
      <div>
        <h2 className="text-lg font-bold text-slate-900 mb-3">
          Recommended Campus Kitchens ({recommendations?.recommendations.length || 0})
        </h2>

        {loading ? (
          <div className="py-16 text-center">
            <div className="inline-block animate-spin rounded-full h-8 w-8 border-4 border-amber-600 border-t-transparent" />
            <p className="mt-3 text-xs text-slate-500 font-medium">Scoring matching menu options...</p>
          </div>
        ) : !recommendations || recommendations.recommendations.length === 0 ? (
          <div className="bg-white rounded-2xl border border-slate-200 p-12 text-center text-xs text-slate-500">
            No meals scored high enough for these strict constraints. Try expanding your budget ceiling or wait time.
          </div>
        ) : (
          <div className="space-y-4">
            {recommendations.recommendations.map((rec) => (
              <div
                key={rec.restaurant.restaurant_id}
                className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-4 hover:border-amber-400 transition"
              >
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-slate-100">
                  <div>
                    <div className="flex items-center space-x-2">
                      <h3 className="font-extrabold text-base text-slate-900">
                        {rec.restaurant.name}
                      </h3>
                      <span className="text-[10px] font-bold bg-amber-100 text-amber-800 px-2 py-0.5 rounded">
                        {rec.restaurant.cuisine_type}
                      </span>
                    </div>
                    <div className="text-xs text-slate-500 mt-0.5">{rec.restaurant.location}</div>
                  </div>

                  {/* Match Score Badge */}
                  <div className="flex items-center space-x-2 bg-emerald-50 border border-emerald-200 px-3.5 py-1.5 rounded-xl self-start sm:self-auto">
                    <Sparkles className="w-4 h-4 text-emerald-600" />
                    <div>
                      <span className="text-[9px] font-bold uppercase text-emerald-700 block leading-none">
                        Algorithm Match
                      </span>
                      <span className="text-sm font-black text-emerald-900">
                        {rec.overall_score}%
                      </span>
                    </div>
                  </div>
                </div>

                {/* Explainable Match Reasons */}
                <div className="space-y-1.5">
                  <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400 block">
                    Transparent Recommendation Reasons:
                  </span>
                  <div className="flex flex-wrap gap-1.5">
                    {rec.reasons.map((reason, idx) => (
                      <span
                        key={idx}
                        className="inline-flex items-center space-x-1 text-[11px] bg-slate-100 text-slate-700 px-2.5 py-1 rounded-lg"
                      >
                        <CheckCircle2 className="w-3 h-3 text-emerald-600" />
                        <span>{reason}</span>
                      </span>
                    ))}
                  </div>
                </div>

                {/* Suggested Items for this restaurant */}
                {rec.suggested_items.length > 0 && (
                  <div className="space-y-2 pt-2 border-t border-slate-100">
                    <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400 block">
                      Recommended Picks:
                    </span>
                    <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                      {rec.suggested_items.map((item) => (
                        <div
                          key={item.item_id}
                          className="bg-slate-50 rounded-xl p-3 flex flex-col justify-between border border-slate-200"
                        >
                          <div className="space-y-1">
                            <div className="font-bold text-xs text-slate-900 truncate">
                              {item.name}
                            </div>
                            <div className="text-xs font-semibold text-amber-700">
                              ₹{Number(item.price).toFixed(2)}
                            </div>
                          </div>
                          <button
                            type="button"
                            onClick={() => handleQuickAdd(item)}
                            disabled={addingItem === item.item_id}
                            className="mt-2 text-xs bg-amber-600 hover:bg-amber-700 text-white font-bold py-1 px-2 rounded-lg transition flex items-center justify-center space-x-1"
                          >
                            <Plus className="w-3 h-3" />
                            <span>Quick Add & Order</span>
                          </button>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
