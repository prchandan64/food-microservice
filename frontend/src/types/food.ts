export interface OperatingHour {
  day_of_week: number;
  open_time: string;
  close_time: string;
  is_closed: boolean;
}

export interface StopAssociation {
  id: string;
  stop_id: string;
  stop_name: string;
  stop_code: string;
  walking_time_minutes: number;
  distance_meters: number;
  is_primary: boolean;
}

export interface Restaurant {
  restaurant_id: string;
  name: string;
  slug: string;
  description?: string;
  cuisine_type: string;
  location: string;
  category: 'INSIDE_CAMPUS' | 'OUTSIDE_CAMPUS';
  address?: string;
  latitude?: number;
  longitude?: number;
  distance_km: number;
  price_range?: string;
  dietary_categories?: string;
  pickup_instructions?: string;
  contact_phone?: string;
  contact_email?: string;
  rating: number;
  review_count: number;
  is_active: boolean;
  is_approved: boolean;
  logo_url?: string;
  banner_url?: string;
  estimated_prep_time_minutes: number;
  created_at: string;
  updated_at: string;
  operating_hours?: OperatingHour[];
  stop_associations?: StopAssociation[];
}

export interface MenuItem {
  item_id: string;
  restaurant_id: string;
  category_id: string;
  name: string;
  description?: string;
  price: number;
  dietary_type: 'VEG' | 'NON_VEG' | 'VEGAN';
  is_available: boolean;
  inventory_count?: number | null;
  preparation_time_minutes: number;
  image_url?: string;
  calories?: number | null;
  spice_level: 'MILD' | 'MEDIUM' | 'SPICY';
  created_at: string;
  updated_at: string;
}

export interface MenuCategory {
  category_id: string;
  restaurant_id: string;
  name: string;
  description?: string;
  display_order: number;
  is_active: boolean;
  items: MenuItem[];
  created_at: string;
  updated_at: string;
}

export interface CartItem {
  cart_item_id: string;
  item_id: string;
  quantity: number;
  special_instructions?: string;
  item?: MenuItem;
  subtotal: number;
}

export interface Cart {
  cart_id: string;
  user_id: string;
  restaurant_id?: string | null;
  restaurant_name?: string | null;
  items: CartItem[];
  subtotal_amount: number;
  tax_amount: number;
  fee_amount: number;
  total_amount: number;
  total_items_count: number;
  updated_at: string;
}

export interface OrderItem {
  order_item_id: string;
  item_id?: string | null;
  item_name_snapshot: string;
  unit_price_snapshot: number;
  quantity: number;
  total_price_snapshot: number;
  special_instructions?: string | null;
}

export interface OrderStatusHistory {
  history_id: string;
  from_status: string;
  to_status: string;
  changed_by_user_id?: string | null;
  note?: string | null;
  created_at: string;
}

export interface FoodOrder {
  order_id: string;
  order_number: string;
  user_id: string;
  restaurant_id: string;
  restaurant_name?: string | null;
  status: 'PLACED' | 'ACCEPTED' | 'PREPARING' | 'READY' | 'COMPLETED' | 'CANCELLED' | 'REJECTED';
  subtotal_amount: number;
  tax_amount: number;
  fee_amount: number;
  total_amount: number;
  payment_method: string;
  payment_status: 'PENDING' | 'PAID_ON_PICKUP' | 'CANCELLED';
  pickup_code: string;
  special_instructions?: string | null;
  estimated_prep_minutes: number;
  estimated_pickup_time?: string | null;
  created_at: string;
  updated_at: string;
  items: OrderItem[];
  status_history?: OrderStatusHistory[];
}

export interface Review {
  review_id: string;
  restaurant_id: string;
  order_id: string;
  user_id: string;
  user_full_name?: string | null;
  restaurant_name?: string | null;
  rating: number;
  comment?: string | null;
  created_at: string;
  updated_at: string;
}

export interface RestaurantApplication {
  application_id: string;
  applicant_user_id: string;
  applicant_name: string;
  applicant_email: string;
  restaurant_name: string;
  cuisine_type: string;
  description?: string | null;
  location: string;
  contact_phone: string;
  status: 'PENDING' | 'APPROVED' | 'REJECTED';
  admin_notes?: string | null;
  reviewed_by?: string | null;
  reviewed_at?: string | null;
  created_restaurant_id?: string | null;
  created_at: string;
  updated_at: string;
}

export interface RestaurantRecommendation {
  restaurant: Restaurant;
  overall_score: number;
  reasons: string[];
  suggested_items: MenuItem[];
}

export interface RecommendationResponse {
  total_recommendations: number;
  algorithm: string;
  recommendations: RestaurantRecommendation[];
}

export interface TransitStopsResult {
  status: 'AVAILABLE' | 'UNAVAILABLE' | 'FALLBACK_STANDALONE' | string;
  source_url: string;
  stops: Array<{
    stop_id: string;
    name: string;
    code: string;
    latitude: number;
    longitude: number;
    description?: string;
  }>;
  count: number;
  error?: string | null;
}

export interface FoodSalesSummary {
  restaurant_id: string;
  total_orders: number;
  completed_orders: number;
  active_orders: number;
  total_revenue: number;
  average_order_value: number;
}

export interface FoodPlatformOverview {
  total_restaurants: number;
  active_restaurants: number;
  pending_applications: number;
  total_orders: number;
  completed_orders: number;
  total_revenue: number;
}
