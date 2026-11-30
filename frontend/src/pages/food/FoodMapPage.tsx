import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { MapContainer, TileLayer, Marker, Popup, useMap } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import { foodApi } from '../../api/foodClient';
import { Restaurant } from '../../types/food';
import {
  MapPin,
  UtensilsCrossed,
  Star,
  Clock,
  Navigation,
  Sparkles,
  ArrowRight,
  Filter,
  CheckCircle2,
  Store,
} from 'lucide-react';

// Vidyashilp University Founding Campus
// #125, Bettenahalli, Kundana Hobli, Chapparkallu Road, Bengaluru, Karnataka – 562110
const VU_COORDINATES: [number, number] = [13.2064, 77.5855];

// Custom Leaflet DivIcons to prevent broken default image asset warnings
const createCampusIcon = () =>
  L.divIcon({
    className: 'custom-campus-pin',
    html: `
      <div style="background: linear-gradient(135deg, #d97706, #dc2626); color: white; border: 3px solid white; box-shadow: 0 4px 12px rgba(0,0,0,0.3); border-radius: 9999px; width: 38px; height: 38px; display: flex; align-items: center; justify-content: center; font-weight: 900; font-size: 16px;">
        🏛️
      </div>
    `,
    iconSize: [38, 38],
    iconAnchor: [19, 19],
  });

const createRestaurantIcon = (category: string) => {
  const isInside = category === 'INSIDE_CAMPUS';
  const bgColor = isInside ? '#059669' : '#ea580c';
  const emoji = isInside ? '🏫' : '🍽️';
  return L.divIcon({
    className: 'custom-restaurant-pin',
    html: `
      <div style="background: ${bgColor}; color: white; border: 2.5px solid white; box-shadow: 0 4px 10px rgba(0,0,0,0.25); border-radius: 9999px; width: 34px; height: 34px; display: flex; align-items: center; justify-content: center; font-size: 14px;">
        ${emoji}
      </div>
    `,
    iconSize: [34, 34],
    iconAnchor: [17, 17],
  });
};

const createBusIcon = () =>
  L.divIcon({
    className: 'custom-bus-pin',
    html: `
      <div style="background: #2563eb; color: white; border: 2.5px solid white; box-shadow: 0 4px 10px rgba(0,0,0,0.25); border-radius: 9999px; width: 32px; height: 32px; display: flex; align-items: center; justify-content: center; font-size: 13px;">
        🚌
      </div>
    `,
    iconSize: [32, 32],
    iconAnchor: [16, 16],
  });

const CAMPUS_TRANSIT_STOPS = [
  { id: '1', name: 'Main Gate Shuttle Terminal', coords: [13.2201, 77.5688] as [number, number] },
  { id: '2', name: 'North Academic Pavilion Bus Bay', coords: [13.2215, 77.5702] as [number, number] },
  { id: '3', name: 'Dining Commons Transit Hub', coords: [13.2198, 77.5714] as [number, number] },
];

// Helper component to smoothly pan map on restaurant selection
const MapPanController: React.FC<{ coords: [number, number] | null }> = ({ coords }) => {
  const map = useMap();
  useEffect(() => {
    if (coords) {
      map.flyTo(coords, 15, { duration: 1.2 });
    }
  }, [coords, map]);
  return null;
};

export const FoodMapPage: React.FC = () => {
  const navigate = useNavigate();
  const [restaurants, setRestaurants] = useState<Restaurant[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [categoryFilter, setCategoryFilter] = useState<'ALL' | 'INSIDE_CAMPUS' | 'OUTSIDE_CAMPUS'>('ALL');
  const [selectedCoords, setSelectedCoords] = useState<[number, number] | null>(null);
  const [activeRestaurantId, setActiveRestaurantId] = useState<string | null>(null);

  useEffect(() => {
    const fetchRestaurants = async () => {
      try {
        setLoading(true);
        setError(null);
        const data = await foodApi.listRestaurants({
          category: categoryFilter !== 'ALL' ? categoryFilter : undefined,
        });
        setRestaurants(data);
      } catch (err: any) {
        console.error('Failed to load map restaurants:', err);
        setError(err.message || 'Unable to load restaurant map data.');
      } finally {
        setLoading(false);
      }
    };
    fetchRestaurants();
  }, [categoryFilter]);

  const handleSelectRestaurant = (r: Restaurant) => {
    setActiveRestaurantId(r.restaurant_id);
    if (r.latitude && r.longitude) {
      setSelectedCoords([Number(r.latitude), Number(r.longitude)]);
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto font-sans">
      {/* Header Banner */}
      <div className="bg-white rounded-3xl border border-slate-200 p-6 sm:p-8 shadow-xs flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="inline-flex items-center space-x-2 bg-amber-50 text-amber-900 border border-amber-200/60 px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider mb-2">
            <Navigation className="w-3.5 h-3.5 text-amber-600" />
            <span>Geographic Campus Dining Map</span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-black text-slate-900 tracking-tight">
            Vidyashilp University Campus & Nearby Restaurants
          </h1>
          <p className="text-slate-500 text-xs sm:text-sm mt-1 max-w-2xl">
            Interactive OpenStreetMap centered at our Founding Campus in Bettenahalli. Explore verified inside-campus dining halls and surrounding local eateries in Rajanukunte and Chapparkallu.
          </p>
        </div>

        {/* Filter Pills */}
        <div className="flex items-center space-x-2 bg-slate-100 p-1.5 rounded-2xl self-start md:self-auto">
          <button
            onClick={() => setCategoryFilter('ALL')}
            className={`px-3 py-1.5 rounded-xl text-xs font-bold transition ${
              categoryFilter === 'ALL'
                ? 'bg-white text-slate-900 shadow-xs'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            All (12)
          </button>
          <button
            onClick={() => setCategoryFilter('INSIDE_CAMPUS')}
            className={`px-3 py-1.5 rounded-xl text-xs font-bold transition flex items-center space-x-1.5 ${
              categoryFilter === 'INSIDE_CAMPUS'
                ? 'bg-emerald-600 text-white shadow-xs'
                : 'text-slate-600 hover:text-emerald-700'
            }`}
          >
            <span className="w-2 h-2 rounded-full bg-emerald-300" />
            <span>Inside Campus</span>
          </button>
          <button
            onClick={() => setCategoryFilter('OUTSIDE_CAMPUS')}
            className={`px-3 py-1.5 rounded-xl text-xs font-bold transition flex items-center space-x-1.5 ${
              categoryFilter === 'OUTSIDE_CAMPUS'
                ? 'bg-orange-600 text-white shadow-xs'
                : 'text-slate-600 hover:text-orange-700'
            }`}
          >
            <span className="w-2 h-2 rounded-full bg-orange-300" />
            <span>Outside Nearby</span>
          </button>
        </div>
      </div>

      {/* Map & Directory Split View */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left 2 Cols: Leaflet OpenStreetMap */}
        <div className="lg:col-span-2 bg-white rounded-3xl border border-slate-200 overflow-hidden shadow-xs h-[520px] sm:h-[600px] relative">
          <MapContainer
            center={VU_COORDINATES}
            zoom={14}
            scrollWheelZoom={true}
            className="w-full h-full z-10"
          >
            <TileLayer
              attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            />

            {/* University Campus Marker */}
            <Marker position={VU_COORDINATES} icon={createCampusIcon()}>
              <Popup>
                <div className="p-1 text-slate-900 font-sans">
                  <div className="text-[10px] font-extrabold uppercase tracking-wider text-amber-700">
                    Founding Campus
                  </div>
                  <div className="font-black text-sm text-slate-900">Vidyashilp University</div>
                  <div className="text-[11px] text-slate-500 mt-0.5">
                    #125, Bettenahalli, Kundana Hobli, Chapparkallu Road, Bengaluru – 562110
                  </div>
                </div>
              </Popup>
            </Marker>

            {/* Restaurant Markers */}
            {restaurants.map((r) => {
              const lat = Number(r.latitude);
              const lng = Number(r.longitude);
              if (!lat || !lng) return null;

              return (
                <Marker
                  key={r.restaurant_id}
                  position={[lat, lng]}
                  icon={createRestaurantIcon(r.category)}
                  eventHandlers={{
                    click: () => handleSelectRestaurant(r),
                  }}
                >
                  <Popup>
                    <div className="p-1 max-w-[220px] font-sans">
                      <div className="flex items-center space-x-1.5 mb-1">
                        <span
                          className={`px-1.5 py-0.5 rounded-md text-[9px] font-extrabold uppercase ${
                            r.category === 'INSIDE_CAMPUS'
                              ? 'bg-emerald-100 text-emerald-800'
                              : 'bg-orange-100 text-orange-800'
                          }`}
                        >
                          {r.category === 'INSIDE_CAMPUS' ? 'Inside Campus' : `${r.distance_km} km away`}
                        </span>
                        <div className="flex items-center space-x-0.5 text-xs font-bold text-amber-600">
                          <Star className="w-3 h-3 fill-amber-400 text-amber-400" />
                          <span>{Number(r.rating).toFixed(1)}</span>
                        </div>
                      </div>
                      <h4 className="font-extrabold text-sm text-slate-900 leading-snug">{r.name}</h4>
                      <p className="text-[11px] text-slate-500 mt-0.5 line-clamp-2">{r.description}</p>
                      <div className="mt-2 pt-2 border-t border-slate-100 flex items-center justify-between">
                        <span className="text-[11px] font-bold text-slate-700">{r.price_range || '₹₹'}</span>
                        <Link
                          to={`/food/restaurants/${r.slug || r.restaurant_id}`}
                          className="px-3 py-1.5 rounded-lg bg-amber-600 !text-white text-[11px] font-extrabold hover:bg-amber-700 transition shadow-sm inline-block"
                        >
                          View Menu
                        </Link>
                      </div>
                    </div>
                  </Popup>
                </Marker>
              );
            })}

            {/* Campus Transit Bus Stop Markers */}
            {CAMPUS_TRANSIT_STOPS.map((st) => (
              <Marker key={st.id} position={st.coords} icon={createBusIcon()}>
                <Popup>
                  <div className="p-1 max-w-[200px] font-sans">
                    <span className="text-[10px] font-bold text-blue-700 bg-blue-50 px-1.5 py-0.5 rounded border border-blue-200 uppercase">
                      Campus Transit Stop
                    </span>
                    <h4 className="font-extrabold text-xs text-slate-900 mt-1">{st.name}</h4>
                    <p className="text-[10px] text-slate-500 mt-0.5">Order pickup available as you disembark</p>
                    <Link
                      to="/food/pickup"
                      className="mt-2 inline-block px-2.5 py-1 rounded bg-blue-600 !text-white text-[10px] font-bold hover:bg-blue-700 transition"
                    >
                      Plan Meal Pickup
                    </Link>
                  </div>
                </Popup>
              </Marker>
            ))}

            <MapPanController coords={selectedCoords} />
          </MapContainer>

          {/* Floating Legend (Moved to top-right to prevent marker occlusion) */}
          <div className="absolute top-4 right-4 z-20 bg-white/95 backdrop-blur-md px-3 py-2 rounded-2xl border border-slate-200 shadow-md flex items-center space-x-3 text-[11px] font-bold text-slate-700">
            <div className="flex items-center space-x-1.5">
              <span>🏛️</span>
              <span className="hidden sm:inline">Campus</span>
            </div>
            <div className="flex items-center space-x-1.5">
              <span className="w-2.5 h-2.5 rounded-full bg-emerald-600 inline-block" />
              <span>Inside</span>
            </div>
            <div className="flex items-center space-x-1.5">
              <span className="w-2.5 h-2.5 rounded-full bg-orange-600 inline-block" />
              <span>Outside</span>
            </div>
            <div className="flex items-center space-x-1.5">
              <span className="w-2.5 h-2.5 rounded-full bg-blue-600 inline-block" />
              <span>Bus Stop</span>
            </div>
          </div>
        </div>

        {/* Right 1 Col: Quick List View */}
        <div className="bg-white rounded-3xl border border-slate-200 p-4 sm:p-5 shadow-xs flex flex-col h-[520px] sm:h-[600px]">
          <div className="flex items-center justify-between pb-3 border-b border-slate-100 mb-3">
            <h3 className="text-sm font-extrabold text-slate-900">
              Select Restaurant ({restaurants.length})
            </h3>
            <button
              onClick={() => setSelectedCoords(VU_COORDINATES)}
              className="text-xs font-bold text-amber-700 hover:underline flex items-center space-x-1"
            >
              <span>Focus Campus</span>
            </button>
          </div>

          <div className="flex-1 overflow-y-auto space-y-2.5 pr-1">
            {loading ? (
              <div className="p-8 text-center text-xs text-slate-400 font-medium">
                Loading campus restaurant map pins...
              </div>
            ) : restaurants.map((r) => {
              const isSelected = activeRestaurantId === r.restaurant_id;
              return (
                <div
                  key={r.restaurant_id}
                  onClick={() => handleSelectRestaurant(r)}
                  className={`p-3 rounded-2xl border transition cursor-pointer ${
                    isSelected
                      ? 'border-amber-500 bg-amber-50/70 shadow-xs'
                      : 'border-slate-200 hover:border-slate-300 hover:bg-slate-50'
                  }`}
                >
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <span
                        className={`text-[9px] font-extrabold uppercase px-1.5 py-0.5 rounded-md ${
                          r.category === 'INSIDE_CAMPUS'
                            ? 'bg-emerald-100 text-emerald-800'
                            : 'bg-orange-100 text-orange-800'
                        }`}
                      >
                        {r.category === 'INSIDE_CAMPUS' ? 'Inside Campus' : `${r.distance_km} km`}
                      </span>
                      <h4 className="font-extrabold text-xs text-slate-900 mt-1">{r.name}</h4>
                      <p className="text-[11px] text-slate-500 line-clamp-1">{r.cuisine_type}</p>
                    </div>

                    <div className="text-right flex flex-col items-end">
                      <div className="flex items-center space-x-0.5 text-xs font-extrabold text-amber-700">
                        <Star className="w-3 h-3 fill-amber-400 text-amber-400" />
                        <span>{Number(r.rating).toFixed(1)}</span>
                      </div>
                      <span className="text-[10px] text-slate-400 mt-0.5">~{r.estimated_prep_time_minutes}m</span>
                    </div>
                  </div>

                  <div className="mt-2 pt-2 border-t border-slate-100/80 flex items-center justify-between">
                    <span className="text-[10px] text-slate-500 font-medium truncate max-w-[150px]">
                      {r.location}
                    </span>
                    <Link
                      to={`/food/restaurants/${r.slug || r.restaurant_id}`}
                      className="inline-flex items-center space-x-1 text-xs font-extrabold text-amber-700 hover:text-amber-800"
                    >
                      <span>Menu</span>
                      <ArrowRight className="w-3 h-3" />
                    </Link>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
};
