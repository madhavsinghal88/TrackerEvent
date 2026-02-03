'use client';

import { useState, useEffect, useCallback } from 'react';
import Header from '@/components/Header';
import EventCard from '@/components/EventCard';
import SearchFilters from '@/components/SearchFilters';
import CalendarView from '@/components/CalendarView';
import StatsCards from '@/components/StatsCards';
import { Event, EventStats, CalendarData } from '@/lib/types';
import { getEvents, getCities, getStats, getUserEvents, addUserEvent, removeUserEvent, getCalendarEvents } from '@/lib/api';

const USER_ID = 'demo-user';

export default function Home() {
  const [currentView, setCurrentView] = useState('events');
  const [events, setEvents] = useState<Event[]>([]);
  const [myEvents, setMyEvents] = useState<Event[]>([]);
  const [calendarData, setCalendarData] = useState<CalendarData>({});
  const [stats, setStats] = useState<EventStats | null>(null);
  const [cities, setCities] = useState<string[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [filters, setFilters] = useState({
    search: '',
    city: '',
    startDate: '',
    endDate: '',
  });

  const loadInitialData = useCallback(async () => {
    try {
      setLoading(true);
      const [citiesData, statsData] = await Promise.all([
        getCities(),
        getStats(),
      ]);
      setCities(citiesData);
      setStats(statsData);
    } catch (err) {
      setError('Failed to load initial data');
      console.error(err);
    } finally {
      setLoading(false);
    }
  }, []);

  const loadEvents = useCallback(async () => {
    try {
      const params: any = {};
      if (filters.search) params.search = filters.search;
      if (filters.city) params.city = filters.city;
      if (filters.startDate) params.start_date = filters.startDate;
      if (filters.endDate) params.end_date = filters.endDate;
      
      const eventsData = await getEvents(params);
      setEvents(eventsData);
    } catch (err) {
      console.error('Failed to load events:', err);
    }
  }, [filters]);

  const loadMyEvents = useCallback(async () => {
    try {
      const eventsData = await getUserEvents(USER_ID);
      setMyEvents(eventsData);
    } catch (err) {
      console.error('Failed to load my events:', err);
    }
  }, []);

  const loadCalendarData = useCallback(async () => {
    try {
      const now = new Date();
      const data = await getCalendarEvents(USER_ID, now.getMonth() + 1, now.getFullYear());
      setCalendarData(data);
    } catch (err) {
      console.error('Failed to load calendar data:', err);
    }
  }, []);

  useEffect(() => {
    loadInitialData();
  }, [loadInitialData]);

  useEffect(() => {
    if (currentView === 'events') {
      loadEvents();
    }
  }, [currentView, loadEvents]);

  useEffect(() => {
    if (currentView === 'my-events') {
      loadMyEvents();
    }
  }, [currentView, loadMyEvents]);

  useEffect(() => {
    if (currentView === 'calendar') {
      loadCalendarData();
    }
  }, [currentView, loadCalendarData]);

  const handleAddToMyEvents = async (eventId: number) => {
    try {
      await addUserEvent(USER_ID, eventId);
      // Refresh My Events list
      await loadMyEvents();
      // Refresh calendar if we're on calendar view
      if (currentView === 'calendar') {
        await loadCalendarData();
      }
    } catch (err) {
      console.error('Failed to add event:', err);
      throw err; // Re-throw so caller can handle
    }
  };

  const handleRemoveFromMyEvents = async (eventId: number) => {
    try {
      await removeUserEvent(USER_ID, eventId);
      await loadMyEvents();
    } catch (err) {
      console.error('Failed to remove event:', err);
    }
  };

  const handleEventClick = (event: Event) => {
    window.open(event.registration_url, '_blank');
  };

  const handleFilterChange = (newFilters: typeof filters) => {
    setFilters(newFilters);
  };

  const isEventInMyEvents = (eventId: number) => {
    return myEvents.some((e) => e.id === eventId);
  };

  if (error) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <div className="text-center">
          <p className="text-red-500 mb-4">{error}</p>
          <button onClick={() => window.location.reload()} className="btn-primary">
            Retry
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Header currentView={currentView} onViewChange={setCurrentView} />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {currentView === 'events' && (
          <>
            <StatsCards stats={stats} />
            
            <div className="flex items-center justify-between mb-6">
              <h1 className="text-2xl font-bold text-gray-900">Discover Events</h1>
              <p className="text-gray-500">
                {loading ? 'Loading...' : `${events.length} events found`}
              </p>
            </div>

            <SearchFilters
              onSearch={handleFilterChange}
              cities={cities}
              isLoading={loading}
            />

            {loading ? (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {[1, 2, 3, 4, 5, 6].map((i) => (
                  <div key={i} className="bg-white rounded-xl shadow-sm overflow-hidden animate-pulse">
                    <div className="h-48 bg-gray-200"></div>
                    <div className="p-5">
                      <div className="h-4 bg-gray-200 rounded w-1/3 mb-2"></div>
                      <div className="h-6 bg-gray-200 rounded w-3/4 mb-2"></div>
                      <div className="h-4 bg-gray-200 rounded w-1/2"></div>
                    </div>
                  </div>
                ))}
              </div>
            ) : events.length === 0 ? (
              <div className="text-center py-12">
                <svg className="w-16 h-16 text-gray-300 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
                </svg>
                <p className="text-gray-500">No events found matching your criteria</p>
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {events.map((event) => (
                  <EventCard
                    key={event.id}
                    event={event}
                    onAddToMyEvents={handleAddToMyEvents}
                    onRemoveFromMyEvents={handleRemoveFromMyEvents}
                    isInMyEvents={isEventInMyEvents(event.id)}
                  />
                ))}
              </div>
            )}
          </>
        )}

        {currentView === 'my-events' && (
          <>
            <div className="flex items-center justify-between mb-6">
              <h1 className="text-2xl font-bold text-gray-900">My Events</h1>
              <p className="text-gray-500">
                {loading ? 'Loading...' : `${myEvents.length} events saved`}
              </p>
            </div>

            {loading ? (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {[1, 2, 3].map((i) => (
                  <div key={i} className="bg-white rounded-xl shadow-sm overflow-hidden animate-pulse">
                    <div className="h-48 bg-gray-200"></div>
                    <div className="p-5">
                      <div className="h-4 bg-gray-200 rounded w-1/3 mb-2"></div>
                      <div className="h-6 bg-gray-200 rounded w-3/4 mb-2"></div>
                    </div>
                  </div>
                ))}
              </div>
            ) : myEvents.length === 0 ? (
              <div className="text-center py-12">
                <svg className="w-16 h-16 text-gray-300 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" />
                </svg>
                <p className="text-gray-500 mb-2">No events saved yet</p>
                <p className="text-sm text-gray-400">Browse events and save them to your list</p>
                <button
                  onClick={() => setCurrentView('events')}
                  className="btn-primary mt-4"
                >
                  Browse Events
                </button>
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {myEvents.map((event) => (
                  <EventCard
                    key={event.id}
                    event={event}
                    onRemoveFromMyEvents={handleRemoveFromMyEvents}
                    isInMyEvents={true}
                  />
                ))}
              </div>
            )}
          </>
        )}

        {currentView === 'calendar' && (
          <>
            <div className="flex items-center justify-between mb-6">
              <h1 className="text-2xl font-bold text-gray-900">Calendar</h1>
              <p className="text-gray-500">View your events on a calendar</p>
            </div>

            {loading ? (
              <div className="bg-white rounded-xl shadow-sm p-8 animate-pulse">
                <div className="h-8 bg-gray-200 rounded w-1/4 mb-8"></div>
                <div className="grid grid-cols-7 gap-1">
                  {[1, 2, 3, 4, 5, 6, 7].map((i) => (
                    <div key={i} className="h-10 bg-gray-200 rounded"></div>
                  ))}
                  {[...Array(35)].map((_, i) => (
                    <div key={i} className="h-32 bg-gray-100 rounded"></div>
                  ))}
                </div>
              </div>
            ) : (
              <CalendarView
                calendarData={calendarData}
                onEventClick={handleEventClick}
              />
            )}
          </>
        )}
      </main>

      <footer className="bg-white border-t border-gray-200 mt-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="flex items-center justify-between">
            <p className="text-gray-500 text-sm">
              © 2024 EventHub. All rights reserved.
            </p>
            <div className="flex items-center gap-4">
              <a href="#" className="text-gray-500 hover:text-gray-700 text-sm">Privacy</a>
              <a href="#" className="text-gray-500 hover:text-gray-700 text-sm">Terms</a>
              <a href="#" className="text-gray-500 hover:text-gray-700 text-sm">Contact</a>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
}