import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';

// Standalone Food Portal Layout & Pages
import { FoodLayout } from './components/food/FoodLayout';
import { FoodHomePage } from './pages/food/FoodHomePage';
import { RestaurantDetailPage } from './pages/food/RestaurantDetailPage';
import { CartPage } from './pages/food/CartPage';
import { CheckoutPage as FoodCheckoutPage } from './pages/food/CheckoutPage';
import { OrdersPage } from './pages/food/OrdersPage';
import { OrderDetailPage } from './pages/food/OrderDetailPage';
import { FoodPickupPlanningPage } from './pages/food/FoodPickupPlanningPage';
import { FoodRecommendationsPage } from './pages/food/FoodRecommendationsPage';
import { VendorPortalPage } from './pages/food/VendorPortalPage';
import { FoodAdminPage } from './pages/food/FoodAdminPage';
import { FoodMapPage } from './pages/food/FoodMapPage';
import { FoodReviewsPage } from './pages/food/FoodReviewsPage';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1,
    },
  },
});

const App: React.FC = () => {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          {/* Primary Root Routes */}
          <Route
            path="/"
            element={
              <FoodLayout>
                <FoodHomePage />
              </FoodLayout>
            }
          />
          <Route
            path="/restaurants"
            element={
              <FoodLayout>
                <FoodHomePage />
              </FoodLayout>
            }
          />
          <Route
            path="/restaurants/:restaurantId"
            element={
              <FoodLayout>
                <RestaurantDetailPage />
              </FoodLayout>
            }
          />
          <Route
            path="/map"
            element={
              <FoodLayout>
                <FoodMapPage />
              </FoodLayout>
            }
          />
          <Route
            path="/cart"
            element={
              <FoodLayout>
                <CartPage />
              </FoodLayout>
            }
          />
          <Route
            path="/checkout"
            element={
              <FoodLayout>
                <FoodCheckoutPage />
              </FoodLayout>
            }
          />
          <Route
            path="/orders"
            element={
              <FoodLayout>
                <OrdersPage />
              </FoodLayout>
            }
          />
          <Route
            path="/orders/:orderId"
            element={
              <FoodLayout>
                <OrderDetailPage />
              </FoodLayout>
            }
          />
          <Route
            path="/reviews"
            element={
              <FoodLayout>
                <FoodReviewsPage />
              </FoodLayout>
            }
          />
          <Route
            path="/pickup"
            element={
              <FoodLayout>
                <FoodPickupPlanningPage />
              </FoodLayout>
            }
          />
          <Route
            path="/recommendations"
            element={
              <FoodLayout>
                <FoodRecommendationsPage />
              </FoodLayout>
            }
          />
          <Route
            path="/vendor"
            element={
              <FoodLayout>
                <VendorPortalPage />
              </FoodLayout>
            }
          />
          <Route
            path="/admin"
            element={
              <FoodLayout>
                <FoodAdminPage />
              </FoodLayout>
            }
          />

          {/* Dual-path /food/* Aliases to Guarantee 100% Internal Link Compatibility */}
          <Route
            path="/food"
            element={
              <FoodLayout>
                <FoodHomePage />
              </FoodLayout>
            }
          />
          <Route
            path="/food/restaurants"
            element={
              <FoodLayout>
                <FoodHomePage />
              </FoodLayout>
            }
          />
          <Route
            path="/food/restaurants/:restaurantId"
            element={
              <FoodLayout>
                <RestaurantDetailPage />
              </FoodLayout>
            }
          />
          <Route
            path="/food/map"
            element={
              <FoodLayout>
                <FoodMapPage />
              </FoodLayout>
            }
          />
          <Route
            path="/food/cart"
            element={
              <FoodLayout>
                <CartPage />
              </FoodLayout>
            }
          />
          <Route
            path="/food/checkout"
            element={
              <FoodLayout>
                <FoodCheckoutPage />
              </FoodLayout>
            }
          />
          <Route
            path="/food/orders"
            element={
              <FoodLayout>
                <OrdersPage />
              </FoodLayout>
            }
          />
          <Route
            path="/food/orders/:orderId"
            element={
              <FoodLayout>
                <OrderDetailPage />
              </FoodLayout>
            }
          />
          <Route
            path="/food/reviews"
            element={
              <FoodLayout>
                <FoodReviewsPage />
              </FoodLayout>
            }
          />
          <Route
            path="/food/pickup"
            element={
              <FoodLayout>
                <FoodPickupPlanningPage />
              </FoodLayout>
            }
          />
          <Route
            path="/food/recommendations"
            element={
              <FoodLayout>
                <FoodRecommendationsPage />
              </FoodLayout>
            }
          />
          <Route
            path="/food/vendor"
            element={
              <FoodLayout>
                <VendorPortalPage />
              </FoodLayout>
            }
          />
          <Route
            path="/food/admin"
            element={
              <FoodLayout>
                <FoodAdminPage />
              </FoodLayout>
            }
          />

          {/* Fallback to Home */}
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  );
};

export default App;
