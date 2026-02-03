'use client';

import { useState, useEffect } from 'react';

interface SearchFiltersProps {
  onSearch: (filters: {
    search: string;
    city: string;
    startDate: string;
    endDate: string;
  }) => void;
  cities: string[];
  isLoading?: boolean;
}

export default function SearchFilters({ onSearch, cities, isLoading }: SearchFiltersProps) {
  const [search, setSearch] = useState('');
  const [city, setCity] = useState('');
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');

  useEffect(() => {
    const timer = setTimeout(() => {
      onSearch({ search, city, startDate, endDate });
    }, 300);

    return () => clearTimeout(timer);
  }, [search, city, startDate, endDate, onSearch]);

  const handleReset = () => {
    setSearch('');
    setCity('');
    setStartDate('');
    setEndDate('');
    onSearch({ search: '', city: '', startDate: '', endDate: '' });
  };

  return (
    <div className="bg-white rounded-xl shadow-sm p-4 mb-6">
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="relative">
          <svg 
            className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400"
            fill="none" 
            stroke="currentColor" 
            viewBox="0 0 24 24"
          >
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
          </svg>
          <input
            type="text"
            placeholder="Search events..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="input-field pl-10"
          />
        </div>

        <div>
          <select
            value={city}
            onChange={(e) => setCity(e.target.value)}
            className="input-field"
          >
            <option value="">All Cities</option>
            {cities.map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
        </div>

        <div>
          <input
            type="date"
            value={startDate}
            onChange={(e) => setStartDate(e.target.value)}
            className="input-field"
            placeholder="Start Date"
          />
        </div>

        <div>
          <input
            type="date"
            value={endDate}
            onChange={(e) => setEndDate(e.target.value)}
            className="input-field"
            placeholder="End Date"
          />
        </div>
      </div>

      {(search || city || startDate || endDate) && (
        <div className="mt-4 pt-4 border-t border-gray-100">
          <button
            onClick={handleReset}
            className="text-sm text-primary-600 hover:text-primary-700 font-medium"
          >
            Clear all filters
          </button>
        </div>
      )}
    </div>
  );
}