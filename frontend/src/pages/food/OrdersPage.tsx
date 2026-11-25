import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { foodApi } from '../../api/foodClient';
import { useFoodAuth } from '../../context/FoodAuthContext';
import { FoodOrder } from '../../types/food';
import {
  ShoppingBag,
  Clock,
  CheckCircle2,
  AlertCircle,
  ChevronRight,
  Store,
  KeyRound,
  RotateCcw,
  Sparkles,
  LogIn,
} from 'lucide-react';

export const OrdersPage: React.FC = () => {
  const navigate = useNavigate();
  const { user, isAuthenticated, demoLogin, openAuthModal } = useFoodAuth();
  const [orders, setOrders] = useState<FoodOrder[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [filterTab, setFilterTab] = useState<'all' | 'active' | 'completed'>('all');

  const fetchOrders = async () => {
    if (!isAuthenticated) {
      setLoading(false);
      return;
    }
    try {
      setLoading(true);
      setError(null);
      const data = await foodApi.listMyOrders();
      setOrders(data);
    } catch (err: any) {
      console.error('Failed to load orders:', err);
      setError(err.message || 'Unable to retrieve your order history');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchOrders();
    if (!isAuthenticated) return;
    const interval = setInterval(fetchOrders, 10000);
    return () => clearInterval(interval);
  }, [isAuthenticated, user?.user_id]);

  const renderStatusBadge = (status: string) => {
    switch (status) {
      case 'PLACED':
        return (
          <span className="inline-flex items-center space-x-1.5 px-2.5 py-1 rounded-full text-xs font-bold bg-blue-50 text-blue-700 border border-blue-200">
            <span className="w-1.5 h-1.5 rounded-full bg-blue-600 animate-ping" />
            <span>Order Placed</span>
          </span>
        );
      case 'ACCEPTED':
        return (
          <span className="inline-flex items-center space-x-1.5 px-2.5 py-1 rounded-full text-xs font-bold bg-indigo-50 text-indigo-700 border border-indigo-200">
            <span className="w-1.5 h-1.5 rounded-full bg-indigo-600" />
            <span>Accepted by Kitchen</span>
          </span>
        );
      case 'PREPARING':
        return (
          <span className="inline-flex items-center space-x-1.5 px-2.5 py-1 rounded-full text-xs font-bold bg-amber-50 text-amber-700 border border-amber-200">
            <span className="w-1.5 h-1.5 rounded-full bg-amber-600 animate-pulse" />
            <span>Kitchen Preparing</span>
          </span>
        );
      case 'READY':
        return (
          <span className="inline-flex items-center space-x-1.5 px-2.5 py-1 rounded-full text-xs font-bold bg-emerald-50 text-emerald-800 border border-emerald-300 shadow-xs">
            <span className="w-2 h-2 rounded-full bg-emerald-600 animate-bounce" />
            <span>Ready for Pickup!</span>
          </span>
        );
      case 'COMPLETED':
        return (
          <span className="inline-flex items-center space-x-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-slate-100 text-slate-700">
            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
            <span>Picked Up</span>
          </span>
        );
      case 'CANCELLED':
        return (
          <span className="inline-flex items-center space-x-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-rose-50 text-rose-700">
            <span>Cancelled</span>
          </span>
        );
      case 'REJECTED':
        return (
          <span className="inline-flex items-center space-x-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-rose-50 text-rose-700">
            <span>Rejected</span>
          </span>
        );
      default:
        return <span className="text-xs text-slate-500">{status}</span>;
    }
  };

  const filteredOrders = orders.filter((o) => {
    if (filterTab === 'active') {
      return ['PLACED', 'ACCEPTED', 'PREPARING', 'READY'].includes(o.status);
    }
    if (filterTab === 'completed') {
      return ['COMPLETED', 'CANCELLED', 'REJECTED'].includes(o.status);
    }
    return true;
  });

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 py-6 space-y-6 font-sans">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold text-slate-900">Campus Food Orders</h1>
          <p className="text-xs text-slate-500">
            Track active meal preparations and view your university dining history.
          </p>
        </div>
        <div className="flex items-center space-x-2">
          <button
            onClick={fetchOrders}
            className="p-2 rounded-xl border border-slate-200 text-slate-600 hover:bg-slate-50 transition"
            title="Refresh Orders"
          >
            <RotateCcw className="w-4 h-4" />
          </button>
          <Link
            to="/food"
            className="inline-flex items-center space-x-1.5 bg-amber-600 hover:bg-amber-700 text-white font-bold text-xs px-4 py-2 rounded-xl transition shadow-sm"
          >
            <ShoppingBag className="w-4 h-4" />
            <span>Order Food</span>
          </Link>
        </div>
      </div>

      {/* Tabs */}
      <div className="flex items-center space-x-2 border-b border-slate-200 pb-1">
        <button
          onClick={() => setFilterTab('all')}
          className={`py-2 px-3 text-xs font-bold rounded-lg transition ${
            filterTab === 'all'
              ? 'bg-slate-900 text-white'
              : 'text-slate-600 hover:bg-slate-100'
          }`}
        >
          All Orders ({orders.length})
        </button>
        <button
          onClick={() => setFilterTab('active')}
          className={`py-2 px-3 text-xs font-bold rounded-lg transition ${
            filterTab === 'active'
              ? 'bg-amber-600 text-white'
              : 'text-slate-600 hover:bg-slate-100'
          }`}
        >
          Active Orders ({orders.filter((o) => ['PLACED', 'ACCEPTED', 'PREPARING', 'READY'].includes(o.status)).length})
        </button>
        <button
          onClick={() => setFilterTab('completed')}
          className={`py-2 px-3 text-xs font-bold rounded-lg transition ${
            filterTab === 'completed'
              ? 'bg-slate-900 text-white'
              : 'text-slate-600 hover:bg-slate-100'
          }`}
        >
          Completed & History
        </button>
      </div>

      {!isAuthenticated ? (
        <div className="bg-white rounded-2xl border border-amber-200/80 p-8 text-center space-y-4 shadow-sm">
          <div className="w-14 h-14 bg-amber-50 text-amber-600 rounded-2xl flex items-center justify-center mx-auto border border-amber-100">
            <LogIn className="w-7 h-7" />
          </div>
          <div>
            <h3 className="text-base font-bold text-slate-900">Sign In to View Orders</h3>
            <p className="text-xs text-slate-500 max-w-md mx-auto mt-1">
              Connect with your campus student identity to view live order tracking, 6-digit pickup verification codes, and meal history.
            </p>
          </div>
          <div className="flex flex-wrap items-center justify-center gap-3 pt-2">
            <button
              onClick={() => demoLogin('student_alex')}
              className="px-4 py-2 bg-amber-600 hover:bg-amber-700 text-white rounded-xl text-xs font-bold transition shadow-sm"
            >
              Sign In as Alex Chen (Student)
            </button>
            <button
              onClick={openAuthModal}
              className="px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-xl text-xs font-bold transition"
            >
              Choose Another Persona / Login
            </button>
          </div>
        </div>
      ) : loading && orders.length === 0 ? (
        <div className="py-16 text-center">
          <div className="inline-block animate-spin rounded-full h-8 w-8 border-4 border-amber-600 border-t-transparent" />
          <p className="mt-3 text-xs text-slate-500 font-medium">Fetching orders...</p>
        </div>
      ) : error ? (
        <div className="bg-rose-50 border border-rose-200 text-rose-800 p-6 rounded-2xl text-center space-y-2">
          <AlertCircle className="w-6 h-6 mx-auto text-rose-600" />
          <p className="text-xs font-semibold">{error}</p>
          <button
            onClick={fetchOrders}
            className="text-xs bg-rose-600 text-white px-3 py-1.5 rounded-lg font-bold"
          >
            Retry
          </button>
        </div>
      ) : filteredOrders.length === 0 ? (
        <div className="bg-white rounded-2xl border border-slate-200 p-12 text-center space-y-3">
          <ShoppingBag className="w-12 h-12 text-slate-300 mx-auto" />
          <h3 className="text-base font-bold text-slate-800">No Orders Found</h3>
          <p className="text-xs text-slate-500 max-w-sm mx-auto">
            You don't have any orders matching this category.
          </p>
          <Link
            to="/food"
            className="inline-flex items-center space-x-2 bg-amber-600 hover:bg-amber-700 text-white px-4 py-2 rounded-xl text-xs font-bold transition shadow-sm"
          >
            <span>Browse Restaurants</span>
            <ChevronRight className="w-4 h-4" />
          </Link>
        </div>
      ) : (
        <div className="space-y-4">
          {filteredOrders.map((order) => {
            const isActive = ['PLACED', 'ACCEPTED', 'PREPARING', 'READY'].includes(order.status);

            return (
              <div
                key={order.order_id}
                onClick={() => navigate(`/food/orders/${order.order_id}`)}
                className={`bg-white rounded-2xl border p-5 transition cursor-pointer hover:shadow-md ${
                  order.status === 'READY'
                    ? 'border-emerald-400 ring-2 ring-emerald-400/20'
                    : isActive
                    ? 'border-amber-300'
                    : 'border-slate-200'
                }`}
              >
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-100">
                  <div className="space-y-1">
                    <div className="flex items-center space-x-2">
                      <span className="font-extrabold text-sm text-slate-900">{order.order_number}</span>
                      {renderStatusBadge(order.status)}
                    </div>
                    <div className="text-xs text-slate-500">
                      Placed on {new Date(order.created_at).toLocaleString()}
                    </div>
                  </div>

                  <div className="flex items-center space-x-3">
                    {/* Pickup code badge */}
                    <div className="bg-amber-50 border border-amber-200 px-3 py-1.5 rounded-xl flex items-center space-x-1.5">
                      <KeyRound className="w-3.5 h-3.5 text-amber-700" />
                      <div className="text-left">
                        <span className="text-[9px] font-bold text-amber-700 uppercase tracking-wider block leading-none">
                          Pickup Code
                        </span>
                        <span className="text-sm font-extrabold text-slate-900 tracking-wider">
                          {order.pickup_code}
                        </span>
                      </div>
                    </div>

                    <div className="text-right">
                      <span className="text-xs text-slate-400 block">Total</span>
                      <span className="font-extrabold text-base text-slate-900">
                        ₹{Number(order.total_amount).toFixed(2)}
                      </span>
                    </div>
                  </div>
                </div>

                {/* Items preview */}
                <div className="pt-3 flex flex-col sm:flex-row sm:items-center justify-between gap-2 text-xs">
                  <div className="text-slate-600 truncate max-w-lg">
                    {order.items.map((it) => `${it.quantity}x ${it.item_name_snapshot}`).join(', ')}
                  </div>
                  <div className="text-amber-600 font-bold flex items-center space-x-1 flex-shrink-0">
                    <span>View Pickup Pass</span>
                    <ChevronRight className="w-4 h-4" />
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};
