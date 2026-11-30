import {
  Restaurant,
  MenuCategory,
  MenuItem,
  Cart,
  FoodOrder,
  Review,
  RestaurantApplication,
  RecommendationResponse,
  TransitStopsResult,
  FoodSalesSummary,
  FoodPlatformOverview,
} from '../types/food';

const FOOD_API_BASE =
  import.meta.env.VITE_FOOD_API_BASE_URL || '/api/v1/food';

class FoodApiClient {
  private getToken(): string | null {
    return localStorage.getItem('food_auth_token') || localStorage.getItem('transit_auth_token');
  }

  private async request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
    const token = this.getToken();
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
      ...(options.headers as Record<string, string>),
    };

    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    const response = await fetch(`${FOOD_API_BASE}${endpoint}`, {
      ...options,
      headers,
    });

    if (!response.ok) {
      let errorMsg = `HTTP Error ${response.status}`;
      try {
        const errJson = await response.json();
        errorMsg = errJson.detail || errorMsg;
      } catch (_) {}
      throw new Error(errorMsg);
    }

    if (response.status === 204) {
      return null as unknown as T;
    }

    return response.json();
  }

  // --- Authentication ---
  async login(usernameOrEmail: string, password = 'password123'): Promise<any> {
    return this.request<any>('/auth/login', {
      method: 'POST',
      body: JSON.stringify({
        username_or_email: usernameOrEmail,
        password,
      }),
    });
  }

  async demoLogin(persona: string): Promise<any> {
    return this.request<any>('/auth/demo-login', {
      method: 'POST',
      body: JSON.stringify({ persona }),
    });
  }

  async getCurrentUser(): Promise<any> {
    return this.request<any>('/auth/me');
  }

  async listPersonas(): Promise<any[]> {
    return this.request<any[]>('/auth/personas');
  }

  // --- Restaurants & Menus ---
  async listRestaurants(params?: {
    search?: string;
    cuisine?: string;
    dietary?: string;
    category?: string;
    max_prep_time?: number;
    stop_id?: string;
    sort_by?: string;
  }): Promise<Restaurant[]> {
    const query = new URLSearchParams();
    if (params?.search) query.append('search', params.search);
    if (params?.cuisine) query.append('cuisine', params.cuisine);
    if (params?.dietary) query.append('dietary', params.dietary);
    if (params?.category) query.append('category', params.category);
    if (params?.max_prep_time) query.append('max_prep_time', String(params.max_prep_time));
    if (params?.stop_id) query.append('stop_id', params.stop_id);
    if (params?.sort_by) query.append('sort_by', params.sort_by);
    const qs = query.toString() ? `?${query.toString()}` : '';
    return this.request<Restaurant[]>(`/restaurants/${qs}`);
  }

  async getRestaurant(restaurantId: string): Promise<Restaurant> {
    return this.request<Restaurant>(`/restaurants/${restaurantId}`);
  }

  async getRestaurantBySlug(slug: string): Promise<Restaurant> {
    return this.request<Restaurant>(`/restaurants/slug/${slug}`);
  }

  async getRestaurantMenu(restaurantId: string): Promise<MenuCategory[]> {
    return this.request<MenuCategory[]>(`/restaurants/${restaurantId}/menu`);
  }

  async getRestaurantReviews(restaurantId: string): Promise<Review[]> {
    return this.request<Review[]>(`/restaurants/${restaurantId}/reviews`);
  }

  // --- Cart ---
  async getCart(): Promise<Cart> {
    if (!this.getToken()) {
      return {
        cart_id: '',
        user_id: '',
        restaurant_id: null,
        restaurant_name: null,
        items: [],
        total_items_count: 0,
        subtotal_amount: 0,
        tax_amount: 0,
        fee_amount: 0,
        total_amount: 0,
        updated_at: new Date().toISOString(),
      };
    }
    return this.request<Cart>('/cart/');
  }

  async addToCart(itemId: string, quantity: number = 1, specialInstructions?: string): Promise<Cart> {
    return this.request<Cart>('/cart/items', {
      method: 'POST',
      body: JSON.stringify({
        item_id: itemId,
        quantity,
        special_instructions: specialInstructions,
      }),
    });
  }

  async updateCartItem(cartItemId: string, quantity: number, specialInstructions?: string): Promise<Cart> {
    return this.request<Cart>(`/cart/items/${cartItemId}`, {
      method: 'PUT',
      body: JSON.stringify({
        quantity,
        special_instructions: specialInstructions,
      }),
    });
  }

  async removeCartItem(cartItemId: string): Promise<Cart> {
    return this.request<Cart>(`/cart/items/${cartItemId}`, {
      method: 'DELETE',
    });
  }

  async clearCart(): Promise<Cart> {
    return this.request<Cart>('/cart/', {
      method: 'DELETE',
    });
  }

  // --- Orders & Checkout ---
  async checkout(params: {
    special_instructions?: string;
    idempotency_key?: string;
    payment_method?: string;
  }): Promise<FoodOrder> {
    return this.request<FoodOrder>('/orders/checkout', {
      method: 'POST',
      body: JSON.stringify({
        special_instructions: params.special_instructions,
        idempotency_key: params.idempotency_key || `idemp-${Date.now()}-${Math.random().toString(36).substring(2, 9)}`,
        payment_method: params.payment_method || 'PAY_ON_PICKUP',
      }),
    });
  }

  async listMyOrders(): Promise<FoodOrder[]> {
    return this.request<FoodOrder[]>('/orders/');
  }

  async getOrderDetail(orderId: string): Promise<FoodOrder> {
    return this.request<FoodOrder>(`/orders/${orderId}`);
  }

  async cancelOrder(orderId: string): Promise<FoodOrder> {
    return this.request<FoodOrder>(`/orders/${orderId}/cancel`, {
      method: 'POST',
    });
  }

  async updateOrderStatus(orderId: string, targetStatus: string, note?: string): Promise<FoodOrder> {
    return this.request<FoodOrder>(`/orders/${orderId}/status`, {
      method: 'POST',
      body: JSON.stringify({ status: targetStatus, note }),
    });
  }

  async verifyPickup(orderId: string, pickupCode: string): Promise<{ success: boolean; message: string; status: string }> {
    return this.request(`/orders/${orderId}/verify-pickup`, {
      method: 'POST',
      body: JSON.stringify({ pickup_code: pickupCode }),
    });
  }

  async submitReview(orderId: string, rating: number, comment?: string): Promise<Review> {
    return this.request<Review>(`/orders/${orderId}/reviews`, {
      method: 'POST',
      body: JSON.stringify({ rating, comment }),
    });
  }

  // --- Recommendations ---
  async getRecommendations(params?: {
    dietary?: string;
    cuisine?: string;
    max_budget?: number;
    max_prep_time?: number;
  }): Promise<RecommendationResponse> {
    const query = new URLSearchParams();
    if (params?.dietary) query.append('dietary', params.dietary);
    if (params?.cuisine) query.append('cuisine', params.cuisine);
    if (params?.max_budget) query.append('max_budget', String(params.max_budget));
    if (params?.max_prep_time) query.append('max_prep_time', String(params.max_prep_time));
    const qs = query.toString() ? `?${query.toString()}` : '';
    return this.request<RecommendationResponse>(`/recommendations/${qs}`);
  }

  // --- Transit Integration ---
  async getTransitStops(): Promise<TransitStopsResult> {
    return this.request<TransitStopsResult>('/integration/transit-stops');
  }

  async getRestaurantsNearStop(stopId: string): Promise<Restaurant[]> {
    return this.request<Restaurant[]>(`/integration/stops/${stopId}/restaurants`);
  }

  // --- Vendor Operations ---
  async applyForRestaurant(data: {
    restaurant_name: string;
    cuisine_type: string;
    description?: string;
    location: string;
    contact_phone: string;
  }): Promise<RestaurantApplication> {
    return this.request<RestaurantApplication>('/vendor/apply', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async getMyApplications(): Promise<RestaurantApplication[]> {
    return this.request<RestaurantApplication[]>('/vendor/applications');
  }

  async getMyRestaurants(): Promise<Restaurant[]> {
    return this.request<Restaurant[]>('/vendor/restaurants');
  }

  async updateRestaurantProfile(restaurantId: string, data: Partial<Restaurant>): Promise<Restaurant> {
    return this.request<Restaurant>(`/vendor/restaurants/${restaurantId}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  }

  async createCategory(restaurantId: string, data: { name: string; description?: string; display_order?: number }): Promise<MenuCategory> {
    return this.request<MenuCategory>(`/vendor/restaurants/${restaurantId}/categories`, {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async updateCategory(categoryId: string, data: { name?: string; description?: string; display_order?: number; is_active?: boolean }): Promise<MenuCategory> {
    return this.request<MenuCategory>(`/vendor/categories/${categoryId}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  }

  async deleteCategory(categoryId: string): Promise<void> {
    return this.request<void>(`/vendor/categories/${categoryId}`, {
      method: 'DELETE',
    });
  }

  async createMenuItem(restaurantId: string, data: {
    category_id: string;
    name: string;
    description?: string;
    price: number;
    dietary_type?: string;
    preparation_time_minutes?: number;
    inventory_count?: number | null;
    is_available?: boolean;
    image_url?: string;
    calories?: number | null;
    spice_level?: string;
  }): Promise<MenuItem> {
    return this.request<MenuItem>(`/vendor/restaurants/${restaurantId}/items`, {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async updateMenuItem(itemId: string, data: Partial<MenuItem>): Promise<MenuItem> {
    return this.request<MenuItem>(`/vendor/items/${itemId}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  }

  async deleteMenuItem(itemId: string): Promise<void> {
    return this.request<void>(`/vendor/items/${itemId}`, {
      method: 'DELETE',
    });
  }

  async getRestaurantOrders(restaurantId: string, status?: string): Promise<FoodOrder[]> {
    const qs = status ? `?status=${status}` : '';
    return this.request<FoodOrder[]>(`/vendor/restaurants/${restaurantId}/orders${qs}`);
  }

  async getSalesSummary(restaurantId: string): Promise<FoodSalesSummary> {
    return this.request<FoodSalesSummary>(`/vendor/restaurants/${restaurantId}/sales-summary`);
  }

  // --- Administration ---
  async getAdminApplications(status?: string): Promise<RestaurantApplication[]> {
    const qs = status ? `?status=${status}` : '';
    return this.request<RestaurantApplication[]>(`/admin/applications${qs}`);
  }

  async reviewApplication(applicationId: string, decision: 'APPROVED' | 'REJECTED', adminNotes?: string): Promise<RestaurantApplication> {
    return this.request<RestaurantApplication>(`/admin/applications/${applicationId}/review`, {
      method: 'POST',
      body: JSON.stringify({ decision, admin_notes: adminNotes }),
    });
  }

  async toggleRestaurantStatus(restaurantId: string, isActive: boolean): Promise<Restaurant> {
    return this.request<Restaurant>(`/admin/restaurants/${restaurantId}/status?is_active=${isActive}`, {
      method: 'PUT',
    });
  }

  async getFoodOverview(): Promise<FoodPlatformOverview> {
    return this.request<FoodPlatformOverview>('/admin/overview');
  }
}

export const foodApi = new FoodApiClient();
