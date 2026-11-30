import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { foodApi } from '../../api/foodClient';
import { Restaurant } from '../../types/food';
import {
  UtensilsCrossed,
  Search,
  Star,
  Clock,
  MapPin,
  Sparkles,
  ShoppingBag,
  Bus,
  Filter,
  CheckCircle2,
  ChevronRight,
  Flame,
  Leaf,
  Store,
  Navigation,
  ArrowUpDown,
  X,
} from 'lucide-react';

const DIETARY_TAGS = [
  { label: 'All Diets', value: 'ANY' },
  { label: 'Veg Only', value: 'VEG' },
  { label: 'Vegan', value: 'VEGAN' },
  { label: 'Non-Veg', value: 'NON_VEG' },
];

const getRestaurantBanner = (r: Restaurant) => {
  if (r.name.includes('Central Canteen')) {
    return 'https://images.unsplash.com/photo-1610192244261-3f33de3f55e4?auto=format&fit=crop&w=600&q=80';
  }
  return r.banner_url || 'https://images.unsplash.com/photo-1555396273-367ea4eb4db5?auto=format&fit=crop&w=600&q=80';
};

export const FoodHomePage: React.FC = () => {
  const navigate = useNavigate();
  const [restaurants, setRestaurants] = useState<Restaurant[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  // Filters
  const [search, setSearch] = useState<string>('');
  const [locationCategory, setLocationCategory] = useState<'ALL' | 'INSIDE_CAMPUS' | 'OUTSIDE_CAMPUS'>('ALL');
  const [selectedDietary, setSelectedDietary] = useState<string>('ANY');
  const [sortBy, setSortBy] = useState<string>('default');

  const fetchRestaurants = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await foodApi.listRestaurants({
        search: search.trim() || undefined,
        category: locationCategory !== 'ALL' ? locationCategory : undefined,
        dietary: selectedDietary !== 'ANY' ? selectedDietary : undefined,
        sort_by: sortBy !== 'default' ? sortBy : undefined,
      });
      setRestaurants(data);
    } catch (err: any) {
      console.error('Failed to load restaurants:', err);
      setError(err.message || 'Unable to load campus restaurants.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchRestaurants();
  }, [locationCategory, selectedDietary, sortBy]);

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    fetchRestaurants();
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto font-sans">
      {/* 1. Hero Campus Dining Banner */}
      <div className="relative overflow-hidden rounded-3xl bg-gradient-to-r from-amber-600 via-orange-600 to-rose-600 text-white shadow-xl p-6 sm:p-10">
        <div className="relative z-10 max-w-2xl space-y-4">
          <div className="inline-flex items-center space-x-2 bg-white/20 backdrop-blur-md px-3.5 py-1.5 rounded-full text-xs font-bold tracking-wide uppercase border border-white/20">
            <UtensilsCrossed className="w-3.5 h-3.5" />
            <span>Vidyashilp Campus Dining</span>
          </div>
          <h1 className="text-2xl sm:text-4xl font-black tracking-tight leading-tight">
            Nourishing Your Academic Journey
          </h1>
          <p className="text-amber-100 text-xs sm:text-sm leading-relaxed">
            Order fresh meals from verified dining spots inside our Bettenahalli campus, grab hot filter coffee between lectures, or explore authentic nearby eateries in Rajanukunte.
          </p>

          {/* Quick Action Badges */}
          <div className="flex flex-wrap gap-2 pt-2">
            <Link
              to="/food/map"
              className="inline-flex items-center space-x-1.5 bg-white text-amber-900 font-extrabold px-3.5 py-2 rounded-xl text-xs sm:text-sm hover:bg-amber-50 shadow-md transition"
            >
              <MapPin className="w-4 h-4 text-amber-600" />
              <span>Interactive Campus Map</span>
            </Link>
            <Link
              to="/food/recommendations"
              className="inline-flex items-center space-x-1.5 bg-amber-900/40 backdrop-blur-md text-white border border-white/30 font-bold px-3.5 py-2 rounded-xl text-xs sm:text-sm hover:bg-amber-900/60 transition"
            >
              <Sparkles className="w-4 h-4 text-amber-300" />
              <span>Smart Recommendations</span>
            </Link>
            <Link
              to="/food/orders"
              className="inline-flex items-center space-x-1.5 bg-white/10 hover:bg-white/20 border border-white/20 text-white font-medium px-3.5 py-2 rounded-xl text-xs sm:text-sm transition"
            >
              <ShoppingBag className="w-4 h-4" />
              <span>My Orders</span>
            </Link>
          </div>
        </div>

        {/* Decorative background shape */}
        <div className="absolute -right-10 -bottom-10 w-80 h-80 bg-white/10 rounded-full blur-2xl pointer-events-none" />
      </div>

      {/* 2. Search & Filter Bar */}
      <div className="bg-white rounded-3xl shadow-xs border border-slate-200 p-4 sm:p-6 space-y-4">
        {/* Search Input */}
        <form onSubmit={handleSearchSubmit} className="flex flex-col sm:flex-row gap-3">
          <div className="relative flex-1">
            <Search className="w-4 h-4 absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search by restaurant, dish name (Thatte Idli, Donne Biryani, Thali), or cuisine..."
              className="w-full pl-10 pr-10 py-2.5 rounded-2xl border border-slate-200 text-xs sm:text-sm font-semibold focus:outline-none focus:ring-2 focus:ring-amber-500 focus:border-transparent transition"
            />
            {search && (
              <button
                type="button"
                onClick={() => { setSearch(''); fetchRestaurants(); }}
                className="absolute right-3.5 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600"
              >
                <X className="w-4 h-4" />
              </button>
            )}
          </div>
          <button
            type="submit"
            className="bg-amber-600 hover:bg-amber-700 text-white text-xs sm:text-sm font-bold px-6 py-2.5 rounded-2xl shadow-sm transition"
          >
            Search Food
          </button>
        </form>

        {/* Location & Diet Filter Pills */}
        <div className="flex flex-wrap items-center justify-between gap-3 pt-3 border-t border-slate-100">
          {/* Location Category Tabs */}
          <div className="flex items-center space-x-1.5 bg-slate-100 p-1 rounded-2xl">
            <button
              onClick={() => setLocationCategory('ALL')}
              className={`px-3 py-1.5 rounded-xl text-xs font-bold transition ${
                locationCategory === 'ALL'
                  ? 'bg-white text-slate-900 shadow-2xs font-black'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              All Spots (12)
            </button>
            <button
              onClick={() => setLocationCategory('INSIDE_CAMPUS')}
              className={`px-3 py-1.5 rounded-xl text-xs font-bold transition flex items-center space-x-1.5 ${
                locationCategory === 'INSIDE_CAMPUS'
                  ? 'bg-emerald-600 text-white shadow-2xs font-black'
                  : 'text-slate-600 hover:text-emerald-700'
              }`}
            >
              <span className="w-2 h-2 rounded-full bg-emerald-300" />
              <span>Inside Campus (4)</span>
            </button>
            <button
              onClick={() => setLocationCategory('OUTSIDE_CAMPUS')}
              className={`px-3 py-1.5 rounded-xl text-xs font-bold transition flex items-center space-x-1.5 ${
                locationCategory === 'OUTSIDE_CAMPUS'
                  ? 'bg-orange-600 text-white shadow-2xs font-black'
                  : 'text-slate-600 hover:text-orange-700'
              }`}
            >
              <span className="w-2 h-2 rounded-full bg-orange-300" />
              <span>Outside Nearby (8)</span>
            </button>
          </div>

          {/* Right: Dietary & Sort Controls */}
          <div className="flex flex-wrap items-center gap-2">
            {/* Dietary */}
            <div className="flex items-center space-x-1 bg-slate-50 p-1 rounded-xl border border-slate-200">
              {DIETARY_TAGS.map((tag) => (
                <button
                  key={tag.value}
                  onClick={() => setSelectedDietary(tag.value)}
                  className={`px-2.5 py-1 rounded-lg text-xs font-bold transition ${
                    selectedDietary === tag.value
                      ? 'bg-amber-100 text-amber-900 border border-amber-200 shadow-2xs'
                      : 'text-slate-600 hover:text-slate-900'
                  }`}
                >
                  {tag.label}
                </button>
              ))}
            </div>

            {/* Sort Selector */}
            <div className="flex items-center space-x-1.5 text-xs text-slate-500 bg-slate-50 px-3 py-1.5 rounded-xl border border-slate-200 font-bold">
              <ArrowUpDown className="w-3.5 h-3.5 text-slate-400" />
              <select
                value={sortBy}
                onChange={(e) => setSortBy(e.target.value)}
                className="bg-transparent text-slate-800 text-xs font-bold focus:outline-none cursor-pointer"
              >
                <option value="default">Default Order</option>
                <option value="distance">Shortest Distance</option>
                <option value="rating">Highest Rated</option>
                <option value="prep_time">Fastest Prep</option>
                <option value="name">Name (A-Z)</option>
              </select>
            </div>
          </div>
        </div>
      </div>

      {/* 3. Restaurant Cards Grid */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-black text-slate-900 tracking-tight">
            {locationCategory === 'INSIDE_CAMPUS'
              ? 'Campus Canteens & Stalls'
              : locationCategory === 'OUTSIDE_CAMPUS'
              ? 'Nearby Bettenahalli & Rajanukunte Eateries'
              : 'All Campus & Nearby Dining'}
          </h2>
          <span className="text-xs text-slate-500 font-semibold">
            {restaurants.length} spots available
          </span>
        </div>

        {loading ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {[1, 2, 3, 4, 5, 6].map((i) => (
              <div key={i} className="bg-white rounded-3xl border border-slate-200 p-4 space-y-3 animate-pulse">
                <div className="w-full h-44 bg-slate-200 rounded-2xl" />
                <div className="h-5 bg-slate-200 rounded w-3/4" />
                <div className="h-4 bg-slate-200 rounded w-1/2" />
                <div className="h-10 bg-slate-200 rounded-2xl" />
              </div>
            ))}
          </div>
        ) : error ? (
          <div className="bg-rose-50 border border-rose-200 text-rose-800 p-8 rounded-3xl text-center space-y-3">
            <p className="font-bold text-sm">{error}</p>
            <button
              onClick={fetchRestaurants}
              className="bg-rose-600 hover:bg-rose-700 text-white text-xs font-bold px-5 py-2.5 rounded-xl transition"
            >
              Retry Connection
            </button>
          </div>
        ) : restaurants.length === 0 ? (
          <div className="bg-white border border-slate-200 rounded-3xl p-12 text-center space-y-3">
            <Store className="w-12 h-12 text-slate-300 mx-auto" />
            <h3 className="text-base font-bold text-slate-700">No restaurants match your filters</h3>
            <p className="text-xs text-slate-500 max-w-sm mx-auto">
              Try resetting your search keyword or switching dietary and location filters.
            </p>
            <button
              onClick={() => {
                setSearch('');
                setLocationCategory('ALL');
                setSelectedDietary('ANY');
                setSortBy('default');
              }}
              className="bg-slate-800 text-white text-xs font-bold px-4 py-2 rounded-xl hover:bg-slate-900 transition"
            >
              Reset Filters
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {restaurants.map((restaurant) => {
              const isInside = restaurant.category === 'INSIDE_CAMPUS';
              return (
                <div
                  key={restaurant.restaurant_id}
                  onClick={() => navigate(`/food/restaurants/${restaurant.slug || restaurant.restaurant_id}`)}
                  className="bg-white rounded-3xl border border-slate-200 hover:border-amber-400 hover:shadow-xl transition-all duration-200 overflow-hidden cursor-pointer group flex flex-col justify-between"
                >
                  <div>
                    {/* Banner Image */}
                    <div className="relative h-44 w-full bg-slate-100 overflow-hidden">
                      <img
                        src={getRestaurantBanner(restaurant)}
                        alt={restaurant.name}
                        className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
                      />
                      <div className="absolute inset-0 bg-gradient-to-t from-black/70 via-transparent to-transparent" />

                      {/* Top rating badge */}
                      <div className="absolute top-3 right-3 bg-white/95 backdrop-blur-sm px-2.5 py-1 rounded-full text-xs font-black text-slate-900 flex items-center space-x-1 shadow-md">
                        <Star className="w-3.5 h-3.5 fill-amber-400 text-amber-400" />
                        <span>{Number(restaurant.rating).toFixed(1)}</span>
                        <span className="text-[10px] text-slate-500 font-medium">({restaurant.review_count})</span>
                      </div>

                      {/* Location Category Badge */}
                      <div className="absolute top-3 left-3">
                        <span
                          className={`px-2.5 py-1 rounded-full text-[10px] font-extrabold uppercase tracking-wider shadow-md backdrop-blur-sm ${
                            isInside
                              ? 'bg-emerald-600/90 text-white'
                              : 'bg-orange-600/90 text-white'
                          }`}
                        >
                          {isInside ? '🏫 Inside Campus' : `📍 ${restaurant.distance_km} km away`}
                        </span>
                      </div>

                      {/* Bottom Cuisine on Image */}
                      <div className="absolute bottom-3 left-3 right-3 text-white">
                        <span className="text-xs font-bold text-amber-200 block truncate">
                          {restaurant.cuisine_type}
                        </span>
                      </div>
                    </div>

                    {/* Card Content */}
                    <div className="p-5 space-y-3">
                      <div>
                        <h3 className="text-base font-extrabold text-slate-900 group-hover:text-amber-700 transition line-clamp-1">
                          {restaurant.name}
                        </h3>
                        <p className="text-xs text-slate-500 line-clamp-2 mt-1 leading-relaxed">
                          {restaurant.description}
                        </p>
                      </div>

                      {/* Location & Prep Meta */}
                      <div className="pt-2 border-t border-slate-100 flex items-center justify-between text-xs text-slate-500">
                        <div className="flex items-center space-x-1.5 truncate max-w-[180px]">
                          <MapPin className="w-3.5 h-3.5 text-slate-400 flex-shrink-0" />
                          <span className="truncate">{restaurant.location}</span>
                        </div>
                        <div className="flex items-center space-x-1 font-semibold text-slate-600">
                          <Clock className="w-3.5 h-3.5 text-slate-400" />
                          <span>~{restaurant.estimated_prep_time_minutes}m</span>
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* Card Action Footer */}
                  <div className="px-5 pb-5 pt-0">
                    <div className="flex items-center justify-between pt-3 border-t border-slate-100">
                      <div>
                        <span className="text-[10px] text-slate-400 font-bold block uppercase tracking-wider">
                          Price Range
                        </span>
                        <span className="text-xs font-black text-slate-800">
                          {restaurant.price_range || '₹40 - ₹150'}
                        </span>
                      </div>

                      <div className="inline-flex items-center space-x-1.5 bg-amber-50 group-hover:bg-amber-600 text-amber-900 group-hover:text-white px-3.5 py-1.5 rounded-xl text-xs font-bold transition">
                        <span>View Menu & Order</span>
                        <ChevronRight className="w-4 h-4" />
                      </div>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
};
