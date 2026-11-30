import React, { useState, useEffect } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { useFoodAuth } from '../../context/FoodAuthContext';
import { foodApi } from '../../api/foodClient';
import { Restaurant, MenuCategory, MenuItem, Review } from '../../types/food';
import {
  ArrowLeft,
  Star,
  Clock,
  MapPin,
  ShoppingBag,
  Bus,
  Plus,
  Minus,
  Check,
  AlertCircle,
  Sparkles,
  Info,
  Calendar,
} from 'lucide-react';

export const RestaurantDetailPage: React.FC = () => {
  const { restaurantId } = useParams<{ restaurantId: string }>();
  const navigate = useNavigate();
  const { isAuthenticated, openAuthModal } = useFoodAuth();

  const [restaurant, setRestaurant] = useState<Restaurant | null>(null);
  const [categories, setCategories] = useState<MenuCategory[]>([]);
  const [reviews, setReviews] = useState<Review[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  // Active section tab
  const [activeTab, setActiveTab] = useState<'menu' | 'reviews'>('menu');
  const [selectedCategory, setSelectedCategory] = useState<string>('all');

  // Item quantities for quick add
  const [quantities, setQuantities] = useState<Record<string, number>>({});
  const [addedItemSuccess, setAddedItemSuccess] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);
  const [cartCount, setCartCount] = useState<number>(0);
  const [conflictModalOpen, setConflictModalOpen] = useState<boolean>(false);
  const [pendingItem, setPendingItem] = useState<{ item: MenuItem; qty: number } | null>(null);

  useEffect(() => {
    if (!restaurantId) return;

    const loadData = async () => {
      try {
        setLoading(true);
        setError(null);
        const [rData, cData, revData, cartData] = await Promise.all([
          foodApi.getRestaurant(restaurantId),
          foodApi.getRestaurantMenu(restaurantId),
          foodApi.getRestaurantReviews(restaurantId),
          foodApi.getCart().catch(() => null),
        ]);
        setRestaurant(rData);
        setCategories(cData);
        setReviews(revData);
        if (cartData) {
          setCartCount(cartData.total_items_count);
        }
      } catch (err: any) {
        console.error('Failed to load restaurant details:', err);
        setError(err.message || 'Restaurant not found or unavailable');
      } finally {
        setLoading(false);
      }
    };

    loadData();
  }, [restaurantId]);

  const handleQuantityChange = (itemId: string, delta: number) => {
    setQuantities((prev) => {
      const current = prev[itemId] || 1;
      const next = Math.max(1, current + delta);
      return { ...prev, [itemId]: next };
    });
  };

  const handleAddToCart = async (item: MenuItem) => {
    if (!isAuthenticated) {
      openAuthModal();
      return;
    }

    try {
      setActionError(null);
      const qty = quantities[item.item_id] || 1;
      const updatedCart = await foodApi.addToCart(item.item_id, qty);
      setCartCount(updatedCart.total_items_count);
      setAddedItemSuccess(item.item_id);
      setTimeout(() => setAddedItemSuccess(null), 2500);
    } catch (err: any) {
      console.error('Add to cart error:', err);
      if (err.message && (err.message.includes('409') || err.message.toLowerCase().includes('another restaurant') || err.message.toLowerCase().includes('single-restaurant'))) {
        setPendingItem({ item, qty: quantities[item.item_id] || 1 });
        setConflictModalOpen(true);
      } else {
        setActionError(err.message || 'Failed to add item to cart');
        setTimeout(() => setActionError(null), 5000);
      }
    }
  };

  const handleConfirmReplaceCart = async () => {
    if (!pendingItem) return;
    try {
      await foodApi.clearCart();
      const updatedCart = await foodApi.addToCart(pendingItem.item.item_id, pendingItem.qty);
      setCartCount(updatedCart.total_items_count);
      setAddedItemSuccess(pendingItem.item.item_id);
      setConflictModalOpen(false);
      setPendingItem(null);
      setTimeout(() => setAddedItemSuccess(null), 2500);
    } catch (err: any) {
      setActionError(err.message || 'Failed to replace cart with new item');
    }
  };

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto px-4 sm:px-6 py-12 text-center">
        <div className="inline-block animate-spin rounded-full h-8 w-8 border-4 border-amber-600 border-t-transparent" />
        <p className="mt-3 text-sm text-slate-500 font-medium">Loading restaurant menu & options...</p>
      </div>
    );
  }

  if (error || !restaurant) {
    return (
      <div className="max-w-2xl mx-auto px-4 py-16 text-center space-y-4">
        <AlertCircle className="w-12 h-12 text-rose-500 mx-auto" />
        <h2 className="text-xl font-bold text-slate-800">Restaurant Not Found</h2>
        <p className="text-sm text-slate-500">{error || 'This dining facility could not be retrieved.'}</p>
        <Link
          to="/food"
          className="inline-flex items-center space-x-2 bg-slate-900 text-white px-5 py-2.5 rounded-xl text-sm font-semibold hover:bg-slate-800 transition"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to All Restaurants</span>
        </Link>
      </div>
    );
  }

  // Dietary badge renderer
  const renderDietaryBadge = (type: string) => {
    switch (type) {
      case 'VEG':
        return (
          <span className="inline-flex items-center space-x-1 border border-emerald-600 px-1.5 py-0.5 rounded text-[10px] font-bold text-emerald-700 bg-emerald-50">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-600" />
            <span>VEG</span>
          </span>
        );
      case 'VEGAN':
        return (
          <span className="inline-flex items-center space-x-1 border border-teal-600 px-1.5 py-0.5 rounded text-[10px] font-bold text-teal-700 bg-teal-50">
            <span className="w-1.5 h-1.5 rounded-full bg-teal-600" />
            <span>VEGAN</span>
          </span>
        );
      case 'NON_VEG':
        return (
          <span className="inline-flex items-center space-x-1 border border-amber-800 px-1.5 py-0.5 rounded text-[10px] font-bold text-amber-900 bg-amber-50">
            <span className="w-1.5 h-1.5 rounded-full bg-amber-800" />
            <span>NON-VEG</span>
          </span>
        );
      default:
        return null;
    }
  };

  const filteredCategories =
    selectedCategory === 'all'
      ? categories
      : categories.filter((c) => c.category_id === selectedCategory);

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-6 space-y-6 font-sans">
      {/* Back button */}
      <button
        onClick={() => navigate('/food')}
        className="inline-flex items-center space-x-2 text-xs font-semibold text-slate-600 hover:text-slate-900 transition"
      >
        <ArrowLeft className="w-4 h-4" />
        <span>Back to Campus Dining</span>
      </button>

      {/* Floating Action Error alert */}
      {actionError && (
        <div className="bg-rose-50 border border-rose-300 text-rose-800 p-4 rounded-xl text-sm flex items-start space-x-3 shadow-md animate-bounce">
          <AlertCircle className="w-5 h-5 flex-shrink-0 text-rose-600 mt-0.5" />
          <div>
            <div className="font-bold">Notice</div>
            <div className="text-xs">{actionError}</div>
          </div>
        </div>
      )}

      {/* 1. Header Banner Card */}
      <div className="bg-white rounded-3xl border border-slate-200 overflow-hidden shadow-sm">
        <div className="relative h-56 sm:h-64 w-full bg-slate-900">
          <img
            src={restaurant.banner_url || 'https://images.unsplash.com/photo-1555396273-367ea4eb4db5?auto=format&fit=crop&w=1200&q=80'}
            alt={restaurant.name}
            className="w-full h-full object-cover opacity-60"
          />
          <div className="absolute inset-0 bg-gradient-to-t from-slate-950/90 via-slate-950/40 to-transparent" />
          
          {/* Header overlay content */}
          <div className="absolute bottom-6 left-6 right-6 text-white space-y-2">
            <div className="flex flex-wrap items-center gap-2">
              <span className={`px-2.5 py-0.5 rounded-full text-xs font-black uppercase tracking-wide ${
                restaurant.category === 'INSIDE_CAMPUS' ? 'bg-emerald-500 text-white' : 'bg-orange-500 text-white'
              }`}>
                {restaurant.category === 'INSIDE_CAMPUS' ? '🏫 Inside Campus' : `📍 ${restaurant.distance_km} km away`}
              </span>
              <span className="bg-amber-500 text-slate-950 px-2.5 py-0.5 rounded-full text-xs font-extrabold uppercase tracking-wide">
                {restaurant.cuisine_type}
              </span>
              <div className="flex items-center space-x-1 bg-black/40 backdrop-blur-md px-2.5 py-0.5 rounded-full text-xs font-bold text-amber-300">
                <Star className="w-3.5 h-3.5 fill-amber-300" />
                <span>{Number(restaurant.rating).toFixed(2)}</span>
                <span className="text-slate-300">({restaurant.review_count} reviews)</span>
              </div>
              <div className="flex items-center space-x-1 bg-black/40 backdrop-blur-md px-2.5 py-0.5 rounded-full text-xs font-medium text-slate-200">
                <Clock className="w-3.5 h-3.5 text-amber-400" />
                <span>~{restaurant.estimated_prep_time_minutes} mins prep</span>
              </div>
              <div className="flex items-center space-x-1 bg-black/40 backdrop-blur-md px-2.5 py-0.5 rounded-full text-xs font-medium text-slate-200">
                <Calendar className="w-3.5 h-3.5 text-amber-300" />
                <span>
                  {restaurant.operating_hours && restaurant.operating_hours.length > 0
                    ? `7:30 AM - 10:00 PM`
                    : '7:30 AM - 9:30 PM'}
                </span>
              </div>
            </div>

            <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight">
              {restaurant.name}
            </h1>
            <p className="text-xs sm:text-sm text-slate-200 max-w-2xl">
              {restaurant.description}
            </p>
          </div>
        </div>

        {/* Info & Transit Connection Bar */}
        <div className="p-4 sm:p-5 bg-slate-50 border-t border-slate-100 flex flex-col md:flex-row md:items-center justify-between gap-4 text-xs">
          <div className="flex flex-wrap items-center gap-4 text-slate-600">
            <div className="flex items-center space-x-1.5">
              <MapPin className="w-4 h-4 text-amber-600" />
              <span className="font-semibold">{restaurant.location}</span>
            </div>
            {restaurant.contact_phone && (
              <span className="text-slate-400">• Call: {restaurant.contact_phone}</span>
            )}
            {restaurant.stop_associations && restaurant.stop_associations.length > 0 && (
              <div className="inline-flex items-center space-x-1.5 bg-emerald-50 border border-emerald-200 text-emerald-800 px-3 py-1 rounded-full font-bold">
                <Bus className="w-3.5 h-3.5 text-emerald-600" />
                <span>Near {restaurant.stop_associations[0].stop_name} (~{restaurant.stop_associations[0].walking_time_minutes} min walk)</span>
              </div>
            )}
          </div>

          <Link
            to="/food/cart"
            className="inline-flex items-center justify-center space-x-2 bg-amber-600 hover:bg-amber-700 text-white px-5 py-2 rounded-xl font-bold shadow-sm transition whitespace-nowrap shrink-0"
          >
            <ShoppingBag className="w-4 h-4" />
            <span>View Cart ({cartCount} items)</span>
          </Link>
        </div>
      </div>

      {/* 2. Navigation Tabs */}
      <div className="flex items-center space-x-2 border-b border-slate-200">
        <button
          onClick={() => setActiveTab('menu')}
          className={`py-3 px-4 text-sm font-bold border-b-2 transition ${
            activeTab === 'menu'
              ? 'border-amber-600 text-amber-700'
              : 'border-transparent text-slate-500 hover:text-slate-900'
          }`}
        >
          Menu & Items
        </button>
        <button
          onClick={() => setActiveTab('reviews')}
          className={`py-3 px-4 text-sm font-bold border-b-2 transition ${
            activeTab === 'reviews'
              ? 'border-amber-600 text-amber-700'
              : 'border-transparent text-slate-500 hover:text-slate-900'
          }`}
        >
          Reviews ({reviews.length})
        </button>
      </div>

      {/* 3. Menu Tab Content */}
      {activeTab === 'menu' && (
        <div className="space-y-6">
          {/* Category Filter Pills */}
          {categories.length > 1 && (
            <div className="flex items-center space-x-2 overflow-x-auto pb-2 scrollbar-none">
              <button
                onClick={() => setSelectedCategory('all')}
                className={`px-3 py-1.5 rounded-xl text-xs font-bold transition whitespace-nowrap ${
                  selectedCategory === 'all'
                    ? 'bg-slate-900 text-white'
                    : 'bg-white border border-slate-200 text-slate-600 hover:bg-slate-50'
                }`}
              >
                All Categories
              </button>
              {categories.map((cat) => (
                <button
                  key={cat.category_id}
                  onClick={() => setSelectedCategory(cat.category_id)}
                  className={`px-3 py-1.5 rounded-xl text-xs font-bold transition whitespace-nowrap ${
                    selectedCategory === cat.category_id
                      ? 'bg-amber-600 text-white'
                      : 'bg-white border border-slate-200 text-slate-600 hover:bg-slate-50'
                  }`}
                >
                  {cat.name} ({cat.items.length})
                </button>
              ))}
            </div>
          )}

          {/* Categorized Menu Items */}
          {filteredCategories.length === 0 ? (
            <div className="bg-white rounded-2xl border border-slate-200 p-12 text-center text-slate-500 text-sm">
              No menu items currently available for this section.
            </div>
          ) : (
            filteredCategories.map((category) => (
              <div key={category.category_id} className="space-y-3">
                <div className="border-b border-slate-100 pb-1">
                  <h2 className="text-lg font-extrabold text-slate-900">{category.name}</h2>
                  {category.description && (
                    <p className="text-xs text-slate-500">{category.description}</p>
                  )}
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {category.items.map((item) => {
                    const itemQty = quantities[item.item_id] || 1;
                    const isSuccess = addedItemSuccess === item.item_id;

                    return (
                      <div
                        key={item.item_id}
                        className={`bg-white rounded-2xl border p-4 flex flex-col justify-between transition-all duration-150 ${
                          item.is_available
                            ? 'border-slate-200 hover:border-amber-300 shadow-sm'
                            : 'border-slate-200 opacity-60 bg-slate-50'
                        }`}
                      >
                        <div className="space-y-2">
                          <div className="flex items-start justify-between gap-3">
                            <div>
                              <div className="flex items-center space-x-2">
                                {renderDietaryBadge(item.dietary_type)}
                                <h3 className="font-bold text-sm text-slate-900">{item.name}</h3>
                              </div>
                              <p className="text-xs text-slate-500 mt-1 line-clamp-2">
                                {item.description}
                              </p>
                            </div>
                            <div className="text-right flex-shrink-0">
                              <span className="font-extrabold text-base text-slate-900">
                                ₹{Number(item.price).toFixed(2)}
                              </span>
                            </div>
                          </div>

                          <div className="flex items-center space-x-3 text-[11px] text-slate-400">
                            {item.calories && <span>{item.calories} kcal</span>}
                            <span>• Prep: ~{item.preparation_time_minutes}m</span>
                            {item.inventory_count !== null && item.inventory_count !== undefined && (
                              <span className="text-amber-700 font-semibold">• {item.inventory_count} left in stock</span>
                            )}
                          </div>
                        </div>

                        {/* Order controls */}
                        <div className="flex items-center justify-between pt-3 mt-3 border-t border-slate-100">
                          {item.is_available ? (
                            <>
                              {/* Quantity controls */}
                              <div className="flex items-center space-x-2 bg-slate-100 rounded-lg p-1">
                                <button
                                  type="button"
                                  onClick={() => handleQuantityChange(item.item_id, -1)}
                                  aria-label="Decrease quantity"
                                  className="w-6 h-6 rounded bg-white text-slate-700 flex items-center justify-center hover:bg-slate-200 transition shadow-xs"
                                >
                                  <Minus className="w-3 h-3" />
                                </button>
                                <span className="w-6 text-center text-xs font-bold text-slate-800">
                                  {itemQty}
                                </span>
                                <button
                                  type="button"
                                  onClick={() => handleQuantityChange(item.item_id, 1)}
                                  aria-label="Increase quantity"
                                  className="w-6 h-6 rounded bg-white text-slate-700 flex items-center justify-center hover:bg-slate-200 transition shadow-xs"
                                >
                                  <Plus className="w-3 h-3" />
                                </button>
                              </div>

                              {/* Add to Cart button */}
                              <button
                                type="button"
                                onClick={() => handleAddToCart(item)}
                                className={`px-4 py-1.5 rounded-xl text-xs font-bold transition flex items-center space-x-1.5 shadow-sm ${
                                  isSuccess
                                    ? 'bg-emerald-600 text-white'
                                    : 'bg-amber-600 hover:bg-amber-700 text-white'
                                }`}
                              >
                                {isSuccess ? (
                                  <>
                                    <Check className="w-3.5 h-3.5" />
                                    <span>Added to Cart</span>
                                  </>
                                ) : (
                                  <>
                                    <Plus className="w-3.5 h-3.5" />
                                    <span>Add to Cart</span>
                                  </>
                                )}
                              </button>
                            </>
                          ) : (
                            <span className="text-xs font-semibold text-rose-500">Currently Sold Out</span>
                          )}
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            ))
          )}
        </div>
      )}

      {/* 4. Reviews Tab Content */}
      {activeTab === 'reviews' && (
        <div className="space-y-4">
          <div className="bg-white rounded-2xl border border-slate-200 p-6 space-y-4">
            <h3 className="font-bold text-base text-slate-900">Verified Student Reviews</h3>
            <p className="text-xs text-slate-500">
              Only students who have picked up and completed real campus orders can submit authenticated ratings.
            </p>

            {reviews.length === 0 ? (
              <div className="py-8 text-center text-slate-400 text-sm">
                No reviews submitted yet for this kitchen. Complete an order to leave the first review!
              </div>
            ) : (
              <div className="divide-y divide-slate-100">
                {reviews.map((rev) => (
                  <div key={rev.review_id} className="py-4 space-y-1.5">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center space-x-1">
                        {[1, 2, 3, 4, 5].map((star) => (
                          <Star
                            key={star}
                            className={`w-3.5 h-3.5 ${
                              star <= rev.rating
                                ? 'fill-amber-400 text-amber-400'
                                : 'text-slate-200'
                            }`}
                          />
                        ))}
                        <span className="text-xs font-bold text-slate-800 ml-1.5">{rev.rating}/5</span>
                      </div>
                      <span className="text-[10px] text-slate-400">
                        {new Date(rev.created_at).toLocaleDateString()}
                      </span>
                    </div>
                    {rev.comment && (
                      <p className="text-xs text-slate-700 leading-relaxed italic">
                        "{rev.comment}"
                      </p>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}

      {/* Single-Restaurant Cart Conflict Dialog */}
      {conflictModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-sm animate-fadeIn">
          <div className="bg-white rounded-3xl p-6 max-w-md w-full shadow-2xl border border-amber-200 space-y-4">
            <div className="w-12 h-12 rounded-2xl bg-amber-100 text-amber-700 flex items-center justify-center mx-auto">
              <ShoppingBag className="w-6 h-6" />
            </div>
            <div className="text-center space-y-1">
              <h3 className="text-base font-extrabold text-slate-900">Replace items in cart?</h3>
              <p className="text-xs text-slate-500">
                Your cart currently contains dishes from another campus kitchen. You can order from one restaurant at a time for counter pickup. Would you like to clear your existing cart and add this dish?
              </p>
            </div>
            <div className="flex items-center space-x-3 pt-2">
              <button
                onClick={() => { setConflictModalOpen(false); setPendingItem(null); }}
                className="flex-1 py-2.5 rounded-xl border border-slate-200 text-xs font-bold text-slate-700 hover:bg-slate-50 transition"
              >
                Keep Current Cart
              </button>
              <button
                onClick={handleConfirmReplaceCart}
                className="flex-1 py-2.5 rounded-xl bg-amber-600 hover:bg-amber-700 text-white text-xs font-bold transition shadow-sm"
              >
                Clear & Add Dish
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
