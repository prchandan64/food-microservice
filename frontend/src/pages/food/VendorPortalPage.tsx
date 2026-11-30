import React, { useState, useEffect } from 'react';
import { foodApi } from '../../api/foodClient';
import { useFoodAuth } from '../../context/FoodAuthContext';
import {
  Restaurant,
  FoodOrder,
  MenuCategory,
  MenuItem,
  RestaurantApplication,
  FoodSalesSummary,
} from '../../types/food';
import {
  Store,
  ChefHat,
  ShoppingBag,
  CheckCircle2,
  Clock,
  KeyRound,
  Plus,
  Edit2,
  Trash2,
  AlertCircle,
  TrendingUp,
  Receipt,
  RotateCcw,
  X,
  Send,
} from 'lucide-react';

export const VendorPortalPage: React.FC = () => {
  const { user, isAuthenticated, demoLogin, openAuthModal } = useFoodAuth();
  const [restaurants, setRestaurants] = useState<Restaurant[]>([]);
  const [selectedRestaurantId, setSelectedRestaurantId] = useState<string | null>(null);
  const [applications, setApplications] = useState<RestaurantApplication[]>([]);
  const [orders, setOrders] = useState<FoodOrder[]>([]);
  const [categories, setCategories] = useState<MenuCategory[]>([]);
  const [salesSummary, setSalesSummary] = useState<FoodSalesSummary | null>(null);

  const [loading, setLoading] = useState<boolean>(true);
  const [activeTab, setActiveTab] = useState<'orders' | 'menu' | 'analytics' | 'apply'>('orders');

  // Verify Pickup Modal State
  const [verifyingOrderId, setVerifyingOrderId] = useState<string | null>(null);
  const [pickupCodeInput, setPickupCodeInput] = useState<string>('');
  const [verificationError, setVerificationError] = useState<string | null>(null);
  const [verifying, setVerifying] = useState<boolean>(false);

  // New Menu Item Modal State
  const [showItemModal, setShowItemModal] = useState<boolean>(false);
  const [newItemName, setNewItemName] = useState<string>('');
  const [newItemDesc, setNewItemDesc] = useState<string>('');
  const [newItemPrice, setNewItemPrice] = useState<string>('99.00');
  const [newItemCategoryId, setNewItemCategoryId] = useState<string>('');
  const [newItemDietary, setNewItemDietary] = useState<string>('VEG');
  const [newItemPrepTime, setNewItemPrepTime] = useState<number>(10);
  const [newItemInventory, setNewItemInventory] = useState<string>('50');

  // New Application State
  const [appName, setAppName] = useState<string>('');
  const [appCuisine, setAppCuisine] = useState<string>('Indian');
  const [appDesc, setAppDesc] = useState<string>('');
  const [appLocation, setAppLocation] = useState<string>('Campus Food Court, Booth #3');
  const [appPhone, setAppPhone] = useState<string>('+91 80 2345 9999');
  const [appSubmitting, setAppSubmitting] = useState<boolean>(false);
  const [appSuccess, setAppSuccess] = useState<string | null>(null);

  const loadVendorData = async () => {
    try {
      setLoading(true);
      const [myRests, myApps] = await Promise.all([
        foodApi.getMyRestaurants(),
        foodApi.getMyApplications(),
      ]);
      setRestaurants(myRests);
      setApplications(myApps);

      if (myRests.length > 0 && !selectedRestaurantId) {
        setSelectedRestaurantId(myRests[0].restaurant_id);
      }
    } catch (err: any) {
      console.error('Failed to load vendor portal data:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (isAuthenticated && (user?.role === 'VENDOR' || user?.role === 'ADMIN')) {
      loadVendorData();
    } else {
      setLoading(false);
    }
  }, [isAuthenticated, user?.user_id, user?.role]);

  // When selected restaurant changes, load its orders, menu, and sales summary
  const loadRestaurantDetails = async () => {
    if (!selectedRestaurantId) return;
    try {
      const [ordersData, menuData, salesData] = await Promise.all([
        foodApi.getRestaurantOrders(selectedRestaurantId),
        foodApi.getRestaurantMenu(selectedRestaurantId),
        foodApi.getSalesSummary(selectedRestaurantId),
      ]);
      setOrders(ordersData);
      setCategories(menuData);
      setSalesSummary(salesData);
      if (menuData.length > 0 && !newItemCategoryId) {
        setNewItemCategoryId(menuData[0].category_id);
      }
    } catch (err: any) {
      console.error('Failed to load restaurant orders and menu:', err);
    }
  };

  useEffect(() => {
    if (selectedRestaurantId) {
      loadRestaurantDetails();
      const interval = setInterval(loadRestaurantDetails, 8000);
      return () => clearInterval(interval);
    }
  }, [selectedRestaurantId]);

  const handleStatusUpdate = async (orderId: string, status: string) => {
    try {
      await foodApi.updateOrderStatus(orderId, status);
      loadRestaurantDetails();
    } catch (err: any) {
      alert(err.message || 'Status transition failed');
    }
  };

  const handleVerifyPickupSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!verifyingOrderId || !pickupCodeInput) return;

    try {
      setVerifying(true);
      setVerificationError(null);
      await foodApi.verifyPickup(verifyingOrderId, pickupCodeInput.trim());
      setVerifyingOrderId(null);
      setPickupCodeInput('');
      loadRestaurantDetails();
    } catch (err: any) {
      setVerificationError(err.message || 'Invalid pickup code');
    } finally {
      setVerifying(false);
    }
  };

  const handleCreateMenuItem = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedRestaurantId || !newItemCategoryId) return;

    try {
      await foodApi.createMenuItem(selectedRestaurantId, {
        category_id: newItemCategoryId,
        name: newItemName.trim(),
        description: newItemDesc.trim() || undefined,
        price: parseFloat(newItemPrice),
        dietary_type: newItemDietary,
        preparation_time_minutes: newItemPrepTime,
        inventory_count: newItemInventory ? parseInt(newItemInventory) : null,
        is_available: true,
      });
      setShowItemModal(false);
      setNewItemName('');
      setNewItemDesc('');
      loadRestaurantDetails();
    } catch (err: any) {
      alert(err.message || 'Failed to create menu item');
    }
  };

  const handleToggleItemAvailability = async (item: MenuItem) => {
    try {
      await foodApi.updateMenuItem(item.item_id, {
        is_available: !item.is_available,
      });
      loadRestaurantDetails();
    } catch (err: any) {
      alert(err.message || 'Failed to update item availability');
    }
  };

  const handleApplicationSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      setAppSubmitting(true);
      setAppSuccess(null);
      const res = await foodApi.applyForRestaurant({
        restaurant_name: appName.trim(),
        cuisine_type: appCuisine,
        description: appDesc.trim() || undefined,
        location: appLocation.trim(),
        contact_phone: appPhone.trim(),
      });
      setAppSuccess(`Application submitted successfully! Application ID: ${res.application_id}`);
      setAppName('');
      setAppDesc('');
      loadVendorData();
    } catch (err: any) {
      alert(err.message || 'Application submission failed');
    } finally {
      setAppSubmitting(false);
    }
  };

  if (!isAuthenticated || (user?.role !== 'VENDOR' && user?.role !== 'ADMIN')) {
    return (
      <div className="max-w-3xl mx-auto px-4 py-12 font-sans space-y-6">
        <div className="bg-white rounded-3xl border border-slate-200 p-8 sm:p-10 text-center shadow-lg space-y-5">
          <div className="w-16 h-16 bg-indigo-50 border border-indigo-100 text-indigo-700 rounded-2xl flex items-center justify-center mx-auto shadow-xs">
            <ChefHat className="w-8 h-8" />
          </div>
          <div>
            <span className="text-[11px] font-black uppercase tracking-wider text-indigo-700 bg-indigo-50 px-3 py-1 rounded-full border border-indigo-200/60">
              Kitchen Vendor Portal
            </span>
            <h2 className="text-2xl font-extrabold text-slate-900 mt-3">
              Kitchen & Vendor Access Required
            </h2>
            <p className="text-xs sm:text-sm text-slate-600 max-w-lg mx-auto mt-2 leading-relaxed">
              Live order fulfillment, ticket management, and HMAC pickup code verification are restricted to registered culinary vendors and campus kitchen staff.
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
              onClick={() => demoLogin('vendor_chef')}
              className="w-full sm:w-auto px-6 py-3 bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs rounded-xl transition shadow-md flex items-center justify-center space-x-2"
            >
              <ChefHat className="w-4 h-4" />
              <span>Sign In as Chef Rajesh Sharma (Vendor)</span>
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
      <div className="rounded-3xl bg-gradient-to-r from-slate-900 via-indigo-950 to-slate-900 text-white p-8 shadow-xl space-y-3">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <div className="inline-flex items-center space-x-2 bg-indigo-500/20 border border-indigo-400/30 px-3 py-1 rounded-full text-xs font-semibold tracking-wide uppercase text-indigo-300">
              <ChefHat className="w-3.5 h-3.5 text-indigo-400" />
              <span>Campus Vendor Command Center</span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight mt-2">
              Kitchen Operations & Counter Pickup
            </h1>
            <p className="text-xs sm:text-sm text-slate-300 max-w-xl">
              Process incoming student orders in real time, confirm 6-digit counter pickup codes, and update live menu pricing and inventory.
            </p>
          </div>

          {restaurants.length > 0 && (
            <div className="bg-white/10 backdrop-blur-md border border-white/20 p-3 rounded-2xl">
              <label className="text-[10px] font-bold text-slate-300 uppercase block mb-1">
                Active Restaurant
              </label>
              <select
                value={selectedRestaurantId || ''}
                onChange={(e) => setSelectedRestaurantId(e.target.value)}
                className="bg-slate-900 text-white text-xs font-bold rounded-lg border border-slate-700 p-2 focus:ring-2 focus:ring-amber-500"
              >
                {restaurants.map((r) => (
                  <option key={r.restaurant_id} value={r.restaurant_id}>
                    {r.name}
                  </option>
                ))}
              </select>
            </div>
          )}
        </div>
      </div>

      {/* 2. Navigation Tabs */}
      <div className="flex items-center space-x-2 border-b border-slate-200">
        <button
          onClick={() => setActiveTab('orders')}
          className={`py-3 px-4 text-xs font-bold border-b-2 transition ${
            activeTab === 'orders'
              ? 'border-amber-600 text-amber-700'
              : 'border-transparent text-slate-500 hover:text-slate-900'
          }`}
        >
          Live Kitchen Queue ({orders.filter((o) => ['PLACED', 'ACCEPTED', 'PREPARING', 'READY'].includes(o.status)).length})
        </button>
        <button
          onClick={() => setActiveTab('menu')}
          className={`py-3 px-4 text-xs font-bold border-b-2 transition ${
            activeTab === 'menu'
              ? 'border-amber-600 text-amber-700'
              : 'border-transparent text-slate-500 hover:text-slate-900'
          }`}
        >
          Menu & Stock Management
        </button>
        <button
          onClick={() => setActiveTab('analytics')}
          className={`py-3 px-4 text-xs font-bold border-b-2 transition ${
            activeTab === 'analytics'
              ? 'border-amber-600 text-amber-700'
              : 'border-transparent text-slate-500 hover:text-slate-900'
          }`}
        >
          Sales & Analytics
        </button>
        <button
          onClick={() => setActiveTab('apply')}
          className={`py-3 px-4 text-xs font-bold border-b-2 transition ${
            activeTab === 'apply'
              ? 'border-amber-600 text-amber-700'
              : 'border-transparent text-slate-500 hover:text-slate-900'
          }`}
        >
          Stall Application ({applications.length})
        </button>
      </div>

      {/* 3. Orders Tab */}
      {activeTab === 'orders' && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-bold text-slate-900">Incoming Student Orders</h2>
            <button
              onClick={loadRestaurantDetails}
              className="text-xs text-slate-600 hover:text-slate-900 flex items-center space-x-1"
            >
              <RotateCcw className="w-3.5 h-3.5" />
              <span>Refresh Queue</span>
            </button>
          </div>

          {orders.length === 0 ? (
            <div className="bg-white rounded-2xl border border-slate-200 p-12 text-center text-xs text-slate-500">
              No orders received yet for this kitchen.
            </div>
          ) : (
            <div className="space-y-3">
              {orders.map((o) => (
                <div
                  key={o.order_id}
                  className={`bg-white rounded-2xl border p-5 shadow-sm space-y-4 transition ${
                    o.status === 'READY'
                      ? 'border-emerald-300 ring-2 ring-emerald-100'
                      : o.status === 'PLACED'
                      ? 'border-blue-300 bg-blue-50/20'
                      : 'border-slate-200'
                  }`}
                >
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-slate-100">
                    <div className="space-y-1">
                      <div className="flex items-center space-x-2">
                        <span className="font-extrabold text-sm text-slate-900">{o.order_number}</span>
                        <span
                          className={`text-xs font-bold px-2.5 py-0.5 rounded-full ${
                            o.status === 'READY'
                              ? 'bg-emerald-100 text-emerald-800'
                              : o.status === 'PREPARING'
                              ? 'bg-amber-100 text-amber-800'
                              : o.status === 'ACCEPTED'
                              ? 'bg-indigo-100 text-indigo-800'
                              : o.status === 'PLACED'
                              ? 'bg-blue-100 text-blue-800 animate-pulse'
                              : 'bg-slate-100 text-slate-700'
                          }`}
                        >
                          {o.status}
                        </span>
                      </div>
                      <div className="text-[11px] text-slate-400">
                        Placed: {new Date(o.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                      </div>
                    </div>

                    <div className="text-right">
                      <span className="text-xs text-slate-400 block">Total Due</span>
                      <span className="font-extrabold text-sm text-slate-900">
                        ₹{Number(o.total_amount).toFixed(2)}
                      </span>
                    </div>
                  </div>

                  {/* Customer Notes */}
                  {o.special_instructions && (
                    <div className="bg-amber-50 border border-amber-200 rounded-xl p-2.5 text-xs text-amber-950 font-medium">
                      <span className="font-extrabold text-amber-900 block">Customer Preparation Note:</span>
                      <p className="italic mt-0.5">"{o.special_instructions}"</p>
                    </div>
                  )}

                  {/* Items list */}
                  <div className="text-xs space-y-1">
                    {(!o.items || o.items.length === 0) ? (
                      <div className="flex justify-between text-slate-500 italic">
                        <span>1x Verified Campus Meal Package</span>
                        <span>₹{Number(o.total_amount).toFixed(2)}</span>
                      </div>
                    ) : (
                      o.items.map((it) => (
                        <div key={it.order_item_id} className="flex justify-between text-slate-700">
                          <span>
                            <strong>{it.quantity}x</strong> {it.item_name_snapshot}
                            {it.special_instructions && (
                              <span className="text-slate-400 italic ml-2">({it.special_instructions})</span>
                            )}
                          </span>
                          <span>₹{Number(it.total_price_snapshot).toFixed(2)}</span>
                        </div>
                      ))
                    )}
                  </div>

                  {/* Operational Action Controls */}
                  <div className="pt-3 border-t border-slate-100 flex flex-wrap items-center justify-between gap-2">
                    <div className="text-[11px] text-slate-500">
                      Payment:{' '}
                      <strong>
                        {o.payment_status === 'PAID_ON_PICKUP'
                          ? 'Paid on Pickup'
                          : o.payment_status === 'PENDING'
                          ? 'Pay on Pickup (Pending)'
                          : o.payment_status}
                      </strong>
                    </div>

                    <div className="flex items-center space-x-2">
                      {o.status === 'PLACED' && (
                        <>
                          <button
                            type="button"
                            onClick={() => handleStatusUpdate(o.order_id, 'ACCEPTED')}
                            className="bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs px-3.5 py-1.5 rounded-lg shadow-sm transition"
                          >
                            Accept Order
                          </button>
                          <button
                            type="button"
                            onClick={() => handleStatusUpdate(o.order_id, 'REJECTED')}
                            className="bg-rose-50 text-rose-700 border border-rose-200 font-semibold text-xs px-2.5 py-1.5 rounded-lg hover:bg-rose-100 transition"
                          >
                            Reject
                          </button>
                        </>
                      )}

                      {o.status === 'ACCEPTED' && (
                        <button
                          type="button"
                          onClick={() => handleStatusUpdate(o.order_id, 'PREPARING')}
                          className="bg-amber-600 hover:bg-amber-700 text-white font-bold text-xs px-3.5 py-1.5 rounded-lg shadow-sm transition"
                        >
                          Start Preparing
                        </button>
                      )}

                      {o.status === 'PREPARING' && (
                        <button
                          type="button"
                          onClick={() => handleStatusUpdate(o.order_id, 'READY')}
                          className="bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs px-3.5 py-1.5 rounded-lg shadow-sm transition"
                        >
                          Mark Ready for Pickup
                        </button>
                      )}

                      {o.status === 'READY' && (
                        <button
                          type="button"
                          onClick={() => {
                            setVerifyingOrderId(o.order_id);
                            setPickupCodeInput('');
                            setVerificationError(null);
                          }}
                          className="bg-emerald-700 hover:bg-emerald-800 text-white font-bold text-xs px-4 py-2 rounded-xl shadow-md transition flex items-center space-x-1.5"
                        >
                          <KeyRound className="w-3.5 h-3.5" />
                          <span>Verify Student Pickup Code</span>
                        </button>
                      )}

                      {o.status === 'COMPLETED' && (
                        <span className="text-xs text-emerald-700 font-bold flex items-center space-x-1">
                          <CheckCircle2 className="w-3.5 h-3.5" />
                          <span>Completed</span>
                        </span>
                      )}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* 4. Menu Management Tab */}
      {activeTab === 'menu' && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-bold text-slate-900">Manage Menu Items & Stock</h2>
            <button
              onClick={() => setShowItemModal(true)}
              className="bg-amber-600 hover:bg-amber-700 text-white font-bold text-xs px-3.5 py-2 rounded-xl transition shadow-sm flex items-center space-x-1"
            >
              <Plus className="w-3.5 h-3.5" />
              <span>Add Menu Item</span>
            </button>
          </div>

          {categories.map((cat) => (
            <div key={cat.category_id} className="bg-white rounded-2xl border border-slate-200 p-5 space-y-3">
              <h3 className="font-extrabold text-sm text-slate-900">{cat.name}</h3>
              <div className="divide-y divide-slate-100 text-xs">
                {cat.items.map((item) => (
                  <div key={item.item_id} className="py-2.5 flex items-center justify-between gap-4">
                    <div className="space-y-0.5">
                      <div className="flex items-center space-x-2">
                        <span className="font-bold text-slate-800">{item.name}</span>
                        <span className="text-[10px] bg-slate-100 text-slate-600 px-1.5 py-0.5 rounded font-mono">
                          {item.dietary_type}
                        </span>
                      </div>
                      <div className="text-slate-500">
                        ₹{Number(item.price).toFixed(2)} • Stock: {item.inventory_count ?? 'Unlimited'}
                      </div>
                    </div>

                    <div className="flex items-center space-x-3">
                      <button
                        type="button"
                        onClick={() => handleToggleItemAvailability(item)}
                        className={`text-xs font-bold px-3 py-1 rounded-lg transition ${
                          item.is_available
                            ? 'bg-emerald-50 text-emerald-700 border border-emerald-200 hover:bg-emerald-100'
                            : 'bg-rose-50 text-rose-700 border border-rose-200 hover:bg-rose-100'
                        }`}
                      >
                        {item.is_available ? 'In Stock' : 'Marked Sold Out'}
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}

      {/* 5. Sales & Analytics Tab */}
      {activeTab === 'analytics' && salesSummary && (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-1">
            <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Total Orders</span>
            <div className="text-2xl font-black text-slate-900">{salesSummary.total_orders}</div>
          </div>
          <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-1">
            <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Completed Pickups</span>
            <div className="text-2xl font-black text-emerald-700">{salesSummary.completed_orders}</div>
          </div>
          <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-1">
            <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Total Revenue</span>
            <div className="text-2xl font-black text-amber-700">₹{Number(salesSummary.total_revenue).toFixed(2)}</div>
          </div>
          <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-1">
            <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Average Order Value</span>
            <div className="text-2xl font-black text-indigo-700">₹{Number(salesSummary.average_order_value).toFixed(2)}</div>
          </div>
        </div>
      )}

      {/* 6. Application Tab */}
      {activeTab === 'apply' && (
        <div className="bg-white rounded-2xl border border-slate-200 p-6 space-y-6">
          <div>
            <h2 className="text-base font-bold text-slate-900">Apply to Open a Campus Dining Stall</h2>
            <p className="text-xs text-slate-500">
              Submit your restaurant details for university admin approval. Once approved, you gain full vendor rights.
            </p>
          </div>

          {appSuccess && (
            <div className="bg-emerald-50 border border-emerald-200 text-emerald-800 p-4 rounded-xl text-xs font-bold flex items-center space-x-2">
              <CheckCircle2 className="w-4 h-4 text-emerald-600 flex-shrink-0" />
              <span>{appSuccess}</span>
            </div>
          )}

          <form onSubmit={handleApplicationSubmit} className="space-y-4 text-xs">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="space-y-1">
                <label className="font-bold text-slate-700">Restaurant / Kitchen Name</label>
                <input
                  type="text"
                  required
                  value={appName}
                  onChange={(e) => setAppName(e.target.value)}
                  placeholder="e.g., Campus Falafel Corner"
                  className="w-full rounded-xl border border-slate-300 p-2.5"
                />
              </div>

              <div className="space-y-1">
                <label className="font-bold text-slate-700">Cuisine Type</label>
                <input
                  type="text"
                  required
                  value={appCuisine}
                  onChange={(e) => setAppCuisine(e.target.value)}
                  placeholder="e.g., Mediterranean, Mexican, South Indian"
                  className="w-full rounded-xl border border-slate-300 p-2.5"
                />
              </div>

              <div className="space-y-1">
                <label className="font-bold text-slate-700">Campus Location / Stall</label>
                <input
                  type="text"
                  required
                  value={appLocation}
                  onChange={(e) => setAppLocation(e.target.value)}
                  placeholder="e.g., Student Union Ground Floor, Stall #4"
                  className="w-full rounded-xl border border-slate-300 p-2.5"
                />
              </div>

              <div className="space-y-1">
                <label className="font-bold text-slate-700">Contact Phone</label>
                <input
                  type="text"
                  required
                  value={appPhone}
                  onChange={(e) => setAppPhone(e.target.value)}
                  placeholder="+91 80 1234 5678"
                  className="w-full rounded-xl border border-slate-300 p-2.5"
                />
              </div>
            </div>

            <div className="space-y-1">
              <label className="font-bold text-slate-700">Concept Description</label>
              <textarea
                value={appDesc}
                onChange={(e) => setAppDesc(e.target.value)}
                rows={3}
                placeholder="Describe your student menu offering, hygiene standards, and preparation speed..."
                className="w-full rounded-xl border border-slate-300 p-2.5"
              />
            </div>

            <button
              type="submit"
              disabled={appSubmitting}
              className="bg-amber-600 hover:bg-amber-700 text-white font-bold text-xs px-5 py-2.5 rounded-xl transition shadow-sm"
            >
              {appSubmitting ? 'Submitting Application...' : 'Submit Stall Application'}
            </button>
          </form>

          {/* Past Applications */}
          {applications.length > 0 && (
            <div className="pt-4 border-t border-slate-100 space-y-2">
              <h3 className="font-bold text-xs text-slate-700 uppercase tracking-wider">Your Submitted Applications</h3>
              <div className="space-y-2">
                {applications.map((app) => (
                  <div key={app.application_id} className="p-3 rounded-xl border border-slate-200 flex items-center justify-between text-xs">
                    <div>
                      <span className="font-bold text-slate-900">{app.restaurant_name}</span>
                      <span className="text-slate-500 ml-2">({app.cuisine_type})</span>
                    </div>
                    <span
                      className={`font-bold px-2.5 py-0.5 rounded-full ${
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
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* 7. Verify Pickup Modal */}
      {verifyingOrderId && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-xs flex items-center justify-center p-4 z-50 animate-fade-in">
          <div className="bg-white rounded-3xl border border-slate-200 max-w-md w-full p-6 space-y-4 shadow-2xl">
            <div className="flex items-center justify-between pb-2 border-b border-slate-100">
              <div className="flex items-center space-x-2 text-slate-900 font-bold text-sm">
                <KeyRound className="w-5 h-5 text-amber-600" />
                <span>Confirm Student Counter Pickup</span>
              </div>
              <button
                onClick={() => setVerifyingOrderId(null)}
                className="text-slate-400 hover:text-slate-600"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <p className="text-xs text-slate-600 leading-relaxed">
              Enter the 6-digit code presented by the student at the counter. The backend will verify it cryptographically with constant-time HMAC comparison before completing the order.
            </p>

            {verificationError && (
              <div className="bg-rose-50 border border-rose-200 text-rose-800 p-3 rounded-xl text-xs font-semibold">
                {verificationError}
              </div>
            )}

            <form onSubmit={handleVerifyPickupSubmit} className="space-y-4">
              <div>
                <label className="block text-xs font-bold text-slate-700 mb-1">
                  6-Digit Pickup Code
                </label>
                <input
                  type="text"
                  maxLength={10}
                  autoFocus
                  required
                  value={pickupCodeInput}
                  onChange={(e) => setPickupCodeInput(e.target.value)}
                  placeholder="e.g., 492817"
                  className="w-full text-center text-2xl font-mono font-black tracking-widest rounded-xl border border-slate-300 p-3 focus:outline-none focus:ring-2 focus:ring-amber-500"
                />
              </div>

              <div className="flex items-center space-x-2">
                <button
                  type="submit"
                  disabled={verifying}
                  className="w-full bg-emerald-700 hover:bg-emerald-800 text-white font-extrabold py-3 rounded-xl text-xs transition shadow-md flex items-center justify-center space-x-2"
                >
                  {verifying ? (
                    <span>Verifying...</span>
                  ) : (
                    <>
                      <CheckCircle2 className="w-4 h-4" />
                      <span>Verify & Complete Order</span>
                    </>
                  )}
                </button>
                <button
                  type="button"
                  onClick={() => setVerifyingOrderId(null)}
                  className="px-4 py-3 text-xs font-bold text-slate-600 hover:bg-slate-100 rounded-xl"
                >
                  Cancel
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* 8. Add Menu Item Modal */}
      {showItemModal && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-xs flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-3xl border border-slate-200 max-w-lg w-full p-6 space-y-4 shadow-2xl">
            <div className="flex items-center justify-between pb-2 border-b border-slate-100">
              <h3 className="font-bold text-sm text-slate-900">Add New Menu Item</h3>
              <button onClick={() => setShowItemModal(false)} className="text-slate-400 hover:text-slate-600">
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleCreateMenuItem} className="space-y-3 text-xs">
              <div>
                <label className="font-bold text-slate-700 block mb-1">Category</label>
                <select
                  value={newItemCategoryId}
                  onChange={(e) => setNewItemCategoryId(e.target.value)}
                  className="w-full rounded-xl border border-slate-300 p-2"
                >
                  {categories.map((c) => (
                    <option key={c.category_id} value={c.category_id}>
                      {c.name}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="font-bold text-slate-700 block mb-1">Item Name</label>
                <input
                  type="text"
                  required
                  value={newItemName}
                  onChange={(e) => setNewItemName(e.target.value)}
                  placeholder="e.g., Paneer Butter Masala Roll"
                  className="w-full rounded-xl border border-slate-300 p-2"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="font-bold text-slate-700 block mb-1">Price (₹)</label>
                  <input
                    type="number"
                    step="0.50"
                    required
                    value={newItemPrice}
                    onChange={(e) => setNewItemPrice(e.target.value)}
                    className="w-full rounded-xl border border-slate-300 p-2"
                  />
                </div>
                <div>
                  <label className="font-bold text-slate-700 block mb-1">Dietary Type</label>
                  <select
                    value={newItemDietary}
                    onChange={(e) => setNewItemDietary(e.target.value)}
                    className="w-full rounded-xl border border-slate-300 p-2"
                  >
                    <option value="VEG">Vegetarian</option>
                    <option value="NON_VEG">Non-Vegetarian</option>
                    <option value="VEGAN">Vegan</option>
                  </select>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="font-bold text-slate-700 block mb-1">Prep Time (mins)</label>
                  <input
                    type="number"
                    value={newItemPrepTime}
                    onChange={(e) => setNewItemPrepTime(parseInt(e.target.value))}
                    className="w-full rounded-xl border border-slate-300 p-2"
                  />
                </div>
                <div>
                  <label className="font-bold text-slate-700 block mb-1">Daily Stock</label>
                  <input
                    type="number"
                    value={newItemInventory}
                    onChange={(e) => setNewItemInventory(e.target.value)}
                    placeholder="Leave empty for unlimited"
                    className="w-full rounded-xl border border-slate-300 p-2"
                  />
                </div>
              </div>

              <div>
                <label className="font-bold text-slate-700 block mb-1">Description (Optional)</label>
                <textarea
                  value={newItemDesc}
                  onChange={(e) => setNewItemDesc(e.target.value)}
                  rows={2}
                  className="w-full rounded-xl border border-slate-300 p-2"
                />
              </div>

              <div className="flex justify-end space-x-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowItemModal(false)}
                  className="px-4 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-100 rounded-xl"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="bg-amber-600 hover:bg-amber-700 text-white font-bold px-4 py-2 rounded-xl text-xs shadow-sm"
                >
                  Save Item
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
