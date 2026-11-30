import React, { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { foodApi } from '../../api/foodClient';
import { FoodOrder } from '../../types/food';
import {
  ArrowLeft,
  KeyRound,
  CheckCircle2,
  Clock,
  AlertCircle,
  XCircle,
  Star,
  Receipt,
  Store,
  RotateCcw,
  ShieldCheck,
  Send,
  Sparkles,
} from 'lucide-react';

const STATUS_STEPS = ['PLACED', 'ACCEPTED', 'PREPARING', 'READY', 'COMPLETED'];

export const OrderDetailPage: React.FC = () => {
  const { orderId } = useParams<{ orderId: string }>();
  const navigate = useNavigate();

  const [order, setOrder] = useState<FoodOrder | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [cancelling, setCancelling] = useState<boolean>(false);

  // Review state
  const [showReviewForm, setShowReviewForm] = useState<boolean>(false);
  const [rating, setRating] = useState<number>(5);
  const [comment, setComment] = useState<string>('');
  const [reviewSubmitting, setReviewSubmitting] = useState<boolean>(false);
  const [reviewSuccess, setReviewSuccess] = useState<boolean>(false);

  const fetchOrderDetail = async () => {
    if (!orderId) return;
    try {
      setLoading(true);
      setError(null);
      const data = await foodApi.getOrderDetail(orderId);
      setOrder(data);
    } catch (err: any) {
      console.error('Failed to load order:', err);
      setError(err.message || 'Unable to retrieve order details');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchOrderDetail();
    // Auto-refresh order status every 8 seconds if active
    const interval = setInterval(() => {
      if (order && ['PLACED', 'ACCEPTED', 'PREPARING', 'READY'].includes(order.status)) {
        fetchOrderDetail();
      }
    }, 8000);
    return () => clearInterval(interval);
  }, [orderId]);

  const handleCancelOrder = async () => {
    if (!orderId) return;
    if (!window.confirm('Are you sure you want to cancel this order?')) return;

    try {
      setCancelling(true);
      const updated = await foodApi.cancelOrder(orderId);
      setOrder(updated);
    } catch (err: any) {
      alert(err.message || 'Failed to cancel order');
    } finally {
      setCancelling(false);
    }
  };

  const handleSubmitReview = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!orderId) return;

    try {
      setReviewSubmitting(true);
      await foodApi.submitReview(orderId, rating, comment.trim() || undefined);
      setReviewSuccess(true);
      setShowReviewForm(false);
      fetchOrderDetail();
    } catch (err: any) {
      alert(err.message || 'Failed to submit review');
    } finally {
      setReviewSubmitting(false);
    }
  };

  if (loading && !order) {
    return (
      <div className="max-w-3xl mx-auto px-4 py-16 text-center">
        <div className="inline-block animate-spin rounded-full h-8 w-8 border-4 border-amber-600 border-t-transparent" />
        <p className="mt-3 text-sm text-slate-500 font-medium">Loading order details...</p>
      </div>
    );
  }

  if (error || !order) {
    return (
      <div className="max-w-2xl mx-auto px-4 py-16 text-center space-y-4">
        <AlertCircle className="w-12 h-12 text-rose-500 mx-auto" />
        <h2 className="text-xl font-bold text-slate-800">Order Not Found</h2>
        <p className="text-xs text-slate-500">{error || 'Unable to find this food order.'}</p>
        <Link
          to="/food/orders"
          className="inline-flex items-center space-x-2 bg-slate-900 text-white px-5 py-2.5 rounded-xl text-xs font-semibold hover:bg-slate-800 transition"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to All Orders</span>
        </Link>
      </div>
    );
  }

  const currentStepIndex = STATUS_STEPS.indexOf(order.status);
  const isTerminal = ['COMPLETED', 'CANCELLED', 'REJECTED'].includes(order.status);

  return (
    <div className="max-w-3xl mx-auto px-4 sm:px-6 py-6 space-y-6 font-sans">
      <div className="flex items-center justify-between">
        <button
          onClick={() => navigate('/food/orders')}
          className="inline-flex items-center space-x-2 text-xs font-semibold text-slate-600 hover:text-slate-900 transition"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to My Orders</span>
        </button>

        <button
          onClick={fetchOrderDetail}
          className="p-1.5 rounded-lg border border-slate-200 text-slate-600 hover:bg-slate-50 transition"
          title="Refresh status"
        >
          <RotateCcw className="w-4 h-4" />
        </button>
      </div>

      {/* 1. Highlighted Pickup Code Pass Card */}
      <div className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-amber-600 via-orange-600 to-rose-600 text-white p-6 sm:p-8 shadow-xl">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-6 relative z-10">
          <div className="space-y-1">
            <span className="text-xs font-extrabold uppercase tracking-widest text-amber-200 block">
              Official Campus Pickup Pass
            </span>
            <h1 className="text-2xl sm:text-3xl font-black tracking-tight">{order.order_number}</h1>
            <p className="text-xs text-amber-100">
              Show this 6-digit verification code to the vendor at the counter to claim your food.
            </p>
          </div>

          <div className="bg-white/10 backdrop-blur-md border border-white/30 rounded-2xl p-4 text-center sm:min-w-[180px] shadow-lg">
            <div className="text-[10px] font-bold uppercase tracking-wider text-amber-200 mb-1 flex items-center justify-center space-x-1">
              <KeyRound className="w-3.5 h-3.5 text-amber-300" />
              <span>Counter Pickup Code</span>
            </div>
            <div className="text-3xl sm:text-4xl font-mono font-black tracking-widest text-white drop-shadow-sm select-all">
              {order.pickup_code}
            </div>
            <div className="text-[10px] text-amber-100 mt-1">
              Pay ₹{Number(order.total_amount).toFixed(2)} on collection
            </div>
          </div>
        </div>

        {/* Decorative circle */}
        <div className="absolute -left-12 -bottom-12 w-48 h-48 bg-white/10 rounded-full blur-xl pointer-events-none" />
      </div>

      {/* 2. Order Status Stepper */}
      <div className="bg-white rounded-2xl border border-slate-200 p-6 space-y-4 shadow-sm">
        <h3 className="font-bold text-sm text-slate-900">Live Preparation Lifecycle</h3>

        {order.status === 'CANCELLED' ? (
          <div className="bg-rose-50 border border-rose-200 rounded-xl p-4 text-rose-800 text-xs flex items-center space-x-2">
            <XCircle className="w-5 h-5 flex-shrink-0 text-rose-600" />
            <div>
              <span className="font-bold">Order Cancelled</span>
              <p className="text-[11px] text-rose-700">This order was cancelled prior to preparation.</p>
            </div>
          </div>
        ) : order.status === 'REJECTED' ? (
          <div className="bg-rose-50 border border-rose-200 rounded-xl p-4 text-rose-800 text-xs flex items-center space-x-2">
            <XCircle className="w-5 h-5 flex-shrink-0 text-rose-600" />
            <div>
              <span className="font-bold">Order Rejected</span>
              <p className="text-[11px] text-rose-700">The kitchen was unable to fulfill this order.</p>
            </div>
          </div>
        ) : (
          <div className="grid grid-cols-5 gap-2 text-center pt-2">
            {STATUS_STEPS.map((step, idx) => {
              const isPassed = currentStepIndex >= idx;
              const isCurrent = currentStepIndex === idx;

              return (
                <div key={step} className="space-y-2">
                  <div className="relative flex items-center justify-center">
                    <div
                      className={`w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold transition ${
                        isCurrent
                          ? 'bg-amber-600 text-white ring-4 ring-amber-100 shadow-md'
                          : isPassed
                          ? 'bg-emerald-600 text-white'
                          : 'bg-slate-100 text-slate-400'
                      }`}
                    >
                      {isPassed && !isCurrent ? (
                        <CheckCircle2 className="w-4 h-4" />
                      ) : (
                        <span>{idx + 1}</span>
                      )}
                    </div>
                  </div>
                  <div
                    className={`text-[10px] font-bold uppercase tracking-wider ${
                      isCurrent
                        ? 'text-amber-700'
                        : isPassed
                        ? 'text-slate-800'
                        : 'text-slate-400'
                    }`}
                  >
                    {step}
                  </div>
                </div>
              );
            })}
          </div>
        )}

        {/* Cancellation button if still in PLACED state */}
        {order.status === 'PLACED' && (
          <div className="pt-3 border-t border-slate-100 flex items-center justify-between text-xs">
            <span className="text-slate-500">Need to change your mind before the kitchen begins?</span>
            <button
              onClick={handleCancelOrder}
              disabled={cancelling}
              className="text-rose-600 hover:text-rose-700 font-bold border border-rose-200 hover:bg-rose-50 px-3 py-1.5 rounded-lg transition"
            >
              {cancelling ? 'Cancelling...' : 'Cancel Order'}
            </button>
          </div>
        )}
      </div>

      {/* 3. Items Snapshot & Price Breakdown */}
      <div className="bg-white rounded-2xl border border-slate-200 p-6 space-y-4 shadow-sm text-xs">
        <div className="flex items-center space-x-2 font-bold text-slate-900 text-sm">
          <Receipt className="w-4 h-4 text-amber-600" />
          <span>Items Ordered</span>
        </div>

        {order.special_instructions && (
          <div className="bg-amber-50/80 border border-amber-200 rounded-xl p-3 flex items-start space-x-2.5">
            <Sparkles className="w-4 h-4 text-amber-700 flex-shrink-0 mt-0.5" />
            <div>
              <span className="font-extrabold text-amber-950 block">Kitchen Preparation Notes:</span>
              <p className="text-amber-900 italic mt-0.5 font-medium">"{order.special_instructions}"</p>
            </div>
          </div>
        )}

        <div className="divide-y divide-slate-100">
          {(!order.items || order.items.length === 0) ? (
            <div className="py-2.5 text-slate-500 font-medium italic">
              1x Verified Campus Meal Package
            </div>
          ) : (
            order.items.map((oi) => (
              <div key={oi.order_item_id} className="py-2.5 flex items-center justify-between">
                <div>
                  <span className="font-bold text-slate-900">{oi.quantity}x</span>{' '}
                  <span className="text-slate-800 font-medium">{oi.item_name_snapshot}</span>
                  {oi.special_instructions && (
                    <div className="text-[11px] text-slate-400 italic">
                      Note: {oi.special_instructions}
                    </div>
                  )}
                </div>
                <span className="font-bold text-slate-900">
                  ₹{Number(oi.total_price_snapshot).toFixed(2)}
                </span>
              </div>
            ))
          )}
        </div>

        <div className="border-t border-slate-200 pt-3 space-y-1.5 text-slate-600">
          <div className="flex justify-between">
            <span>Subtotal</span>
            <span>₹{Number(order.subtotal_amount).toFixed(2)}</span>
          </div>
          <div className="flex justify-between">
            <span>Campus Tax (5%)</span>
            <span>₹{Number(order.tax_amount).toFixed(2)}</span>
          </div>
          <div className="flex justify-between">
            <span>Packaging Fee</span>
            <span>₹{Number(order.fee_amount).toFixed(2)}</span>
          </div>
          <div className="border-t border-slate-200 pt-2 flex justify-between text-base font-extrabold text-slate-900">
            <span>Total Payable on Pickup</span>
            <span className="text-amber-700">₹{Number(order.total_amount).toFixed(2)}</span>
          </div>
        </div>
      </div>

      {/* 4. Status Audit Timeline */}
      {order.status_history && order.status_history.length > 0 && (
        <div className="bg-white rounded-2xl border border-slate-200 p-6 space-y-3 shadow-sm text-xs">
          <h3 className="font-bold text-sm text-slate-900">Order Audit History</h3>
          <div className="space-y-3">
            {order.status_history.map((hist) => (
              <div key={hist.history_id} className="flex items-start space-x-3 text-slate-600">
                <Clock className="w-4 h-4 text-slate-400 flex-shrink-0 mt-0.5" />
                <div>
                  <div className="font-semibold text-slate-800">
                    Status changed to <span className="font-bold text-amber-700">{hist.to_status}</span>
                  </div>
                  {hist.note && <div className="text-slate-500 text-[11px]">{hist.note}</div>}
                  <div className="text-[10px] text-slate-400">
                    {new Date(hist.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' })}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* 5. Review Button / Form for COMPLETED orders */}
      {order.status === 'COMPLETED' && (
        <div className="bg-amber-50 border border-amber-200 rounded-2xl p-6 space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="font-bold text-sm text-amber-950">How Was Your Meal?</h3>
              <p className="text-xs text-amber-800">
                You've successfully collected this order. Share feedback to help your campus peers!
              </p>
            </div>
            {!showReviewForm && !reviewSuccess && (
              <button
                onClick={() => setShowReviewForm(true)}
                className="bg-amber-600 hover:bg-amber-700 text-white font-bold text-xs px-4 py-2 rounded-xl transition shadow-sm"
              >
                Leave Review
              </button>
            )}
          </div>

          {reviewSuccess && (
            <div className="bg-emerald-100 text-emerald-900 p-3 rounded-xl text-xs font-bold flex items-center space-x-2">
              <CheckCircle2 className="w-4 h-4 text-emerald-600" />
              <span>Thank you! Your verified student review was recorded.</span>
            </div>
          )}

          {showReviewForm && (
            <form onSubmit={handleSubmitReview} className="space-y-3 pt-2">
              <div>
                <label className="block text-xs font-bold text-amber-900 mb-1">Rating</label>
                <div className="flex items-center space-x-2">
                  {[1, 2, 3, 4, 5].map((star) => (
                    <button
                      key={star}
                      type="button"
                      onClick={() => setRating(star)}
                      className="p-1 hover:scale-110 transition"
                    >
                      <Star
                        className={`w-6 h-6 ${
                          star <= rating
                            ? 'fill-amber-500 text-amber-500'
                            : 'text-amber-200'
                        }`}
                      />
                    </button>
                  ))}
                  <span className="text-xs font-bold text-amber-900 ml-2">{rating} out of 5 stars</span>
                </div>
              </div>

              <div>
                <label className="block text-xs font-bold text-amber-900 mb-1">Comment (Optional)</label>
                <textarea
                  value={comment}
                  onChange={(e) => setComment(e.target.value)}
                  rows={2}
                  placeholder="Tell other students about the taste, temperature, and turnaround speed..."
                  className="w-full text-xs rounded-xl border border-amber-300 p-2.5 focus:outline-none focus:ring-2 focus:ring-amber-500"
                />
              </div>

              <div className="flex items-center space-x-2">
                <button
                  type="submit"
                  disabled={reviewSubmitting}
                  className="bg-amber-600 hover:bg-amber-700 text-white font-bold text-xs px-4 py-2 rounded-xl transition flex items-center space-x-1.5 shadow-sm"
                >
                  <Send className="w-3.5 h-3.5" />
                  <span>{reviewSubmitting ? 'Posting...' : 'Submit Verified Review'}</span>
                </button>
                <button
                  type="button"
                  onClick={() => setShowReviewForm(false)}
                  className="text-slate-600 text-xs hover:underline px-2 py-1"
                >
                  Cancel
                </button>
              </div>
            </form>
          )}
        </div>
      )}
    </div>
  );
};
