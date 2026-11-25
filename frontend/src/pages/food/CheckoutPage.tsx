import React, { useState, useEffect } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { foodApi } from '../../api/foodClient';
import { Cart } from '../../types/food';
import {
  ArrowLeft,
  ShieldCheck,
  CheckCircle2,
  Clock,
  Store,
  AlertCircle,
  Receipt,
  CreditCard,
  Banknote,
  Utensils,
} from 'lucide-react';

export const CheckoutPage: React.FC = () => {
  const navigate = useNavigate();
  const [cart, setCart] = useState<Cart | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [submitting, setSubmitting] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [specialInstructions, setSpecialInstructions] = useState<string>('');
  const [idempotencyKey] = useState<string>(() => `idemp-${Date.now()}-${Math.random().toString(36).substring(2, 9)}`);

  useEffect(() => {
    const loadCart = async () => {
      try {
        setLoading(true);
        const data = await foodApi.getCart();
        if (!data || data.items.length === 0) {
          navigate('/food/cart');
          return;
        }
        setCart(data);
      } catch (err: any) {
        console.error('Failed to load cart for checkout:', err);
        setError(err.message || 'Cart could not be retrieved');
      } finally {
        setLoading(false);
      }
    };

    loadCart();
  }, [navigate]);

  const handlePlaceOrder = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!cart || cart.items.length === 0) return;

    try {
      setSubmitting(true);
      setError(null);
      const order = await foodApi.checkout({
        special_instructions: specialInstructions.trim() || undefined,
        idempotency_key: idempotencyKey,
        payment_method: 'PAY_ON_PICKUP',
      });
      // Redirect to confirmed order details
      navigate(`/food/orders/${order.order_id}`);
    } catch (err: any) {
      console.error('Checkout failed:', err);
      setError(err.message || 'Checkout failed. Please review your cart and retry.');
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <div className="max-w-3xl mx-auto px-4 py-16 text-center">
        <div className="inline-block animate-spin rounded-full h-8 w-8 border-4 border-amber-600 border-t-transparent" />
        <p className="mt-3 text-sm text-slate-500 font-medium">Validating items & calculating totals...</p>
      </div>
    );
  }

  if (!cart || cart.items.length === 0) {
    return null;
  }

  return (
    <div className="max-w-3xl mx-auto px-4 sm:px-6 py-6 space-y-6 font-sans">
      <button
        onClick={() => navigate('/food/cart')}
        className="inline-flex items-center space-x-2 text-xs font-semibold text-slate-600 hover:text-slate-900 transition"
      >
        <ArrowLeft className="w-4 h-4" />
        <span>Back to Cart</span>
      </button>

      <div>
        <h1 className="text-2xl font-extrabold text-slate-900">Confirm Campus Food Order</h1>
        <p className="text-xs text-slate-500">
          Review your dining pickup details and submit your order with pay on pickup.
        </p>
      </div>

      {error && (
        <div className="bg-rose-50 border border-rose-200 text-rose-800 p-4 rounded-xl text-xs flex items-start space-x-2">
          <AlertCircle className="w-4 h-4 flex-shrink-0 text-rose-600 mt-0.5" />
          <span>{error}</span>
        </div>
      )}

      <form onSubmit={handlePlaceOrder} className="space-y-6">
        {/* Restaurant summary */}
        <div className="bg-white rounded-2xl border border-slate-200 p-5 space-y-3 shadow-sm">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 rounded-xl bg-amber-100 text-amber-800 flex items-center justify-center font-bold">
                <Store className="w-5 h-5" />
              </div>
              <div>
                <span className="text-[10px] font-bold uppercase tracking-wider text-amber-700 block">
                  Pickup Kitchen
                </span>
                <span className="font-extrabold text-base text-slate-900">
                  {cart.restaurant_name}
                </span>
              </div>
            </div>
            <span className="text-xs bg-emerald-50 text-emerald-800 border border-emerald-200 font-bold px-3 py-1 rounded-full">
              Pay on Counter Pickup
            </span>
          </div>

          <div className="border-t border-slate-100 pt-3 divide-y divide-slate-100 text-xs">
            {cart.items.map((ci) => (
              <div key={ci.cart_item_id} className="py-2 flex items-center justify-between">
                <div>
                  <span className="font-bold text-slate-900">{ci.quantity}x</span>{' '}
                  <span className="text-slate-700">{ci.item?.name}</span>
                </div>
                <span className="font-semibold text-slate-900">₹{Number(ci.subtotal).toFixed(2)}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Special Instructions Input */}
        <div className="bg-white rounded-2xl border border-slate-200 p-5 space-y-3 shadow-sm">
          <label className="block text-xs font-bold text-slate-700 uppercase tracking-wider">
            Kitchen Preparation Notes (Optional)
          </label>
          <textarea
            value={specialInstructions}
            onChange={(e) => setSpecialInstructions(e.target.value)}
            rows={2}
            placeholder="E.g., extra spicy, no onions, keep sauce on the side..."
            className="w-full text-xs rounded-xl border border-slate-300 p-3 focus:outline-none focus:ring-2 focus:ring-amber-500 focus:border-transparent transition"
          />
        </div>

        {/* Payment Method Card */}
        <div className="bg-white rounded-2xl border border-slate-200 p-5 space-y-3 shadow-sm">
          <div className="flex items-center space-x-2 text-xs font-bold text-slate-900 uppercase tracking-wider">
            <Banknote className="w-4 h-4 text-emerald-600" />
            <span>Payment Method</span>
          </div>

          <div className="border-2 border-emerald-500 bg-emerald-50/50 rounded-xl p-3.5 flex items-start space-x-3">
            <CheckCircle2 className="w-5 h-5 text-emerald-600 flex-shrink-0 mt-0.5" />
            <div className="text-xs text-emerald-900 space-y-1">
              <div className="font-extrabold text-sm">Pay on Pickup (Verified Counter Baseline)</div>
              <p className="text-emerald-700 leading-relaxed">
                Pay in cash, UPI, or student campus card directly when collecting your meal at the counter. Your unique 6-digit pickup code will be generated immediately upon confirmation.
              </p>
            </div>
          </div>
        </div>

        {/* Price Breakdown */}
        <div className="bg-white rounded-2xl border border-slate-200 p-5 space-y-3 shadow-sm text-xs">
          <div className="flex items-center space-x-2 text-slate-900 font-bold">
            <Receipt className="w-4 h-4 text-amber-600" />
            <span>Order Total Breakdown</span>
          </div>

          <div className="space-y-1.5 text-slate-600 pt-2 border-t border-slate-100">
            <div className="flex justify-between">
              <span>Items Subtotal</span>
              <span className="font-semibold text-slate-900">₹{Number(cart.subtotal_amount).toFixed(2)}</span>
            </div>
            <div className="flex justify-between">
              <span>Campus Tax (5%)</span>
              <span className="font-semibold text-slate-900">₹{Number(cart.tax_amount).toFixed(2)}</span>
            </div>
            <div className="flex justify-between">
              <span>Packaging Fee</span>
              <span className="font-semibold text-slate-900">₹{Number(cart.fee_amount).toFixed(2)}</span>
            </div>
            <div className="border-t border-slate-200 pt-2 flex justify-between text-base font-extrabold text-slate-900">
              <span>Total Payable on Pickup</span>
              <span className="text-amber-700">₹{Number(cart.total_amount).toFixed(2)}</span>
            </div>
          </div>
        </div>

        {/* Action Button */}
        <button
          type="submit"
          disabled={submitting}
          className="w-full bg-amber-600 hover:bg-amber-700 disabled:opacity-50 text-white font-extrabold py-3.5 rounded-xl text-sm transition shadow-lg flex items-center justify-center space-x-2"
        >
          {submitting ? (
            <>
              <div className="animate-spin rounded-full h-4 w-4 border-2 border-white border-t-transparent" />
              <span>Submitting Order...</span>
            </>
          ) : (
            <>
              <CheckCircle2 className="w-4 h-4" />
              <span>Confirm & Place Order (₹{Number(cart.total_amount).toFixed(2)})</span>
            </>
          )}
        </button>
      </form>
    </div>
  );
};
