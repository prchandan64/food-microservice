import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { foodApi } from '../../api/foodClient';
import { Cart } from '../../types/food';
import {
  ShoppingBag,
  Trash2,
  Plus,
  Minus,
  ArrowRight,
  ArrowLeft,
  Store,
  ShieldCheck,
  Receipt,
  AlertCircle,
} from 'lucide-react';

export const CartPage: React.FC = () => {
  const navigate = useNavigate();
  const [cart, setCart] = useState<Cart | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [updating, setUpdating] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  const fetchCart = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await foodApi.getCart();
      setCart(data);
    } catch (err: any) {
      console.error('Failed to load cart:', err);
      setError(err.message || 'Unable to retrieve cart');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchCart();
  }, []);

  const handleUpdateQuantity = async (cartItemId: string, newQty: number) => {
    try {
      setUpdating(true);
      const updated = await foodApi.updateCartItem(cartItemId, newQty);
      setCart(updated);
    } catch (err: any) {
      alert(err.message || 'Could not update item quantity');
    } finally {
      setUpdating(false);
    }
  };

  const handleRemoveItem = async (cartItemId: string) => {
    try {
      setUpdating(true);
      const updated = await foodApi.removeCartItem(cartItemId);
      setCart(updated);
    } catch (err: any) {
      alert(err.message || 'Could not remove item');
    } finally {
      setUpdating(false);
    }
  };

  const handleClearCart = async () => {
    if (!window.confirm('Are you sure you want to remove all items from your cart?')) return;
    try {
      setUpdating(true);
      const updated = await foodApi.clearCart();
      setCart(updated);
    } catch (err: any) {
      alert(err.message || 'Could not clear cart');
    } finally {
      setUpdating(false);
    }
  };

  if (loading) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-16 text-center">
        <div className="inline-block animate-spin rounded-full h-8 w-8 border-4 border-amber-600 border-t-transparent" />
        <p className="mt-3 text-sm text-slate-500 font-medium">Loading your dining cart...</p>
      </div>
    );
  }

  const isEmpty = !cart || cart.items.length === 0;

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 py-6 space-y-6 font-sans">
      {/* Breadcrumb / Back Navigation */}
      <div className="flex items-center justify-between">
        <button
          onClick={() => navigate('/food')}
          className="inline-flex items-center space-x-2 text-xs font-semibold text-slate-600 hover:text-slate-900 transition"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Continue Browsing Food</span>
        </button>

        {!isEmpty && (
          <button
            onClick={handleClearCart}
            disabled={updating}
            className="text-xs text-rose-600 hover:text-rose-700 font-semibold inline-flex items-center space-x-1"
          >
            <Trash2 className="w-3.5 h-3.5" />
            <span>Clear Cart</span>
          </button>
        )}
      </div>

      <div className="flex items-center space-x-3">
        <div className="w-10 h-10 rounded-xl bg-amber-500 text-white flex items-center justify-center shadow-md">
          <ShoppingBag className="w-5 h-5" />
        </div>
        <div>
          <h1 className="text-2xl font-extrabold text-slate-900 leading-tight">Your Food Order Cart</h1>
          <p className="text-xs text-slate-500">
            {isEmpty
              ? 'Your cart is currently empty'
              : `Review selected campus dining items from ${cart.restaurant_name || 'selected restaurant'}`}
          </p>
        </div>
      </div>

      {isEmpty ? (
        <div className="bg-white rounded-3xl border border-slate-200 p-12 text-center space-y-4 shadow-sm">
          <div className="w-16 h-16 rounded-full bg-amber-50 text-amber-600 flex items-center justify-center mx-auto">
            <ShoppingBag className="w-8 h-8" />
          </div>
          <div className="space-y-1">
            <h2 className="text-lg font-bold text-slate-800">No Meals In Your Cart Yet</h2>
            <p className="text-xs text-slate-500 max-w-sm mx-auto">
              Explore university eateries, artisan sandwiches, bowls, and campus thalis to place your order.
            </p>
          </div>
          <Link
            to="/food"
            className="inline-flex items-center space-x-2 bg-amber-600 hover:bg-amber-700 text-white px-6 py-2.5 rounded-xl text-xs font-bold shadow-md transition"
          >
            <span>Explore Restaurants</span>
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {/* Items List (2 cols) */}
          <div className="md:col-span-2 space-y-4">
            {/* Restaurant header badge */}
            <div className="bg-amber-50 border border-amber-200 rounded-2xl p-4 flex items-center justify-between">
              <div className="flex items-center space-x-2.5">
                <Store className="w-5 h-5 text-amber-700" />
                <div>
                  <span className="text-[10px] font-bold uppercase tracking-wider text-amber-700 block">
                    Ordering From
                  </span>
                  <span className="text-sm font-bold text-slate-900">
                    {cart.restaurant_name || 'Campus Dining Kitchen'}
                  </span>
                </div>
              </div>
              <span className="text-xs font-semibold text-amber-800 bg-white px-2.5 py-1 rounded-lg border border-amber-200 shadow-xs whitespace-nowrap shrink-0">
                Single-Restaurant Cart
              </span>
            </div>

            {/* Cart Items */}
            <div className="bg-white rounded-2xl border border-slate-200 divide-y divide-slate-100 shadow-sm overflow-hidden">
              {cart.items.map((ci) => (
                <div key={ci.cart_item_id} className="p-4 flex items-center justify-between gap-4">
                  <div className="space-y-1 min-w-0 flex-1">
                    <h3 className="font-bold text-sm text-slate-900 leading-snug">
                      {ci.item?.name || 'Menu Item'}
                    </h3>
                    <div className="text-xs text-slate-500">
                      ₹{Number(ci.item?.price || 0).toFixed(2)} each
                    </div>
                    {ci.special_instructions && (
                      <div className="text-[11px] text-slate-400 italic">
                        Note: {ci.special_instructions}
                      </div>
                    )}
                  </div>

                  <div className="flex items-center space-x-4 flex-shrink-0">
                    {/* Quantity Selector */}
                    <div className="flex items-center space-x-1.5 bg-slate-100 rounded-lg p-1">
                      <button
                        onClick={() => handleUpdateQuantity(ci.cart_item_id, ci.quantity - 1)}
                        disabled={updating}
                        aria-label="Decrease quantity"
                        className="w-6 h-6 rounded bg-white text-slate-700 flex items-center justify-center hover:bg-slate-200 transition shadow-xs"
                      >
                        <Minus className="w-3 h-3" />
                      </button>
                      <span className="w-6 text-center text-xs font-bold text-slate-800">
                        {ci.quantity}
                      </span>
                      <button
                        onClick={() => handleUpdateQuantity(ci.cart_item_id, ci.quantity + 1)}
                        disabled={updating}
                        aria-label="Increase quantity"
                        className="w-6 h-6 rounded bg-white text-slate-700 flex items-center justify-center hover:bg-slate-200 transition shadow-xs"
                      >
                        <Plus className="w-3 h-3" />
                      </button>
                    </div>

                    {/* Subtotal */}
                    <span className="font-extrabold text-sm text-slate-900 w-16 text-right">
                      ₹{Number(ci.subtotal).toFixed(2)}
                    </span>

                    {/* Remove button */}
                    <button
                      onClick={() => handleRemoveItem(ci.cart_item_id)}
                      disabled={updating}
                      className="text-slate-400 hover:text-rose-600 transition p-1"
                      title="Remove item"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Checkout & Total Summary (1 col) */}
          <div className="space-y-4">
            <div className="bg-white rounded-2xl border border-slate-200 p-5 space-y-4 shadow-sm">
              <div className="flex items-center space-x-2 pb-2 border-b border-slate-100 text-slate-900 font-bold text-sm">
                <Receipt className="w-4 h-4 text-amber-600" />
                <span>Price Breakdown</span>
              </div>

              <div className="space-y-2 text-xs text-slate-600">
                <div className="flex items-center justify-between">
                  <span>Items Subtotal ({cart.total_items_count} items)</span>
                  <span className="font-semibold text-slate-900">₹{Number(cart.subtotal_amount).toFixed(2)}</span>
                </div>
                <div className="flex items-center justify-between">
                  <span>Campus GST (5%)</span>
                  <span className="font-semibold text-slate-900">₹{Number(cart.tax_amount).toFixed(2)}</span>
                </div>
                <div className="flex items-center justify-between">
                  <span>Eco-Packaging Fee</span>
                  <span className="font-semibold text-slate-900">₹{Number(cart.fee_amount).toFixed(2)}</span>
                </div>
                <div className="border-t border-slate-200 pt-2 flex items-center justify-between text-sm font-extrabold text-slate-900">
                  <span>Total Amount</span>
                  <span className="text-base text-amber-700">₹{Number(cart.total_amount).toFixed(2)}</span>
                </div>
              </div>

              <div className="bg-emerald-50 border border-emerald-200 rounded-xl p-3 flex items-start space-x-2 text-[11px] text-emerald-800">
                <ShieldCheck className="w-4 h-4 text-emerald-600 flex-shrink-0 mt-0.5" />
                <span>
                  <strong>Pay on Pickup Baseline:</strong> No online card charge required. You will receive a secure 6-digit pickup verification code to present at the counter.
                </span>
              </div>

              <button
                onClick={() => navigate('/food/checkout')}
                className="w-full bg-amber-600 hover:bg-amber-700 text-white font-bold py-3 rounded-xl text-sm transition shadow-md flex items-center justify-center space-x-2"
              >
                <span>Proceed to Checkout</span>
                <ArrowRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
