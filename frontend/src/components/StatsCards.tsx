'use client';

import { EventStats } from '@/lib/types';

interface StatsCardsProps {
  stats: EventStats | null;
}

export default function StatsCards({ stats }: StatsCardsProps) {
  if (!stats) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
        {[1, 2, 3].map((i) => (
          <div key={i} className="bg-white rounded-xl shadow-sm p-6 animate-pulse">
            <div className="h-4 bg-gray-200 rounded w-1/2 mb-2"></div>
            <div className="h-8 bg-gray-200 rounded w-1/3"></div>
          </div>
        ))}
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
      <div className="bg-white rounded-xl shadow-sm p-6">
        <p className="text-sm text-gray-500 mb-1">Total Events</p>
        <p className="text-3xl font-bold text-gray-900">{stats.total_events}</p>
      </div>
      
      <div className="bg-white rounded-xl shadow-sm p-6">
        <p className="text-sm text-gray-500 mb-1">Upcoming Events</p>
        <p className="text-3xl font-bold text-primary-600">{stats.upcoming_events}</p>
      </div>
      
      <div className="bg-white rounded-xl shadow-sm p-6">
        <p className="text-sm text-gray-500 mb-1">Cities Covered</p>
        <p className="text-3xl font-bold text-green-600">{stats.cities_count}</p>
      </div>
    </div>
  );
}