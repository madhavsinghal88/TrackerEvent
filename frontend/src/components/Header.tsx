'use client';

import Link from 'next/link';

interface HeaderProps {
  currentView: string;
  onViewChange: (view: string) => void;
}

export default function Header({ currentView, onViewChange }: HeaderProps) {
  return (
    <header className="bg-white shadow-sm sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          <div className="flex items-center gap-8">
            <Link href="/" className="flex items-center gap-2">
              <div className="w-8 h-8 bg-primary-600 rounded-lg flex items-center justify-center">
                <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
                </svg>
              </div>
              <span className="font-bold text-xl text-gray-900">EventHub</span>
            </Link>
            
            <nav className="hidden md:flex items-center gap-1">
              <button
                onClick={() => onViewChange('events')}
                className={`px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                  currentView === 'events' 
                    ? 'bg-primary-50 text-primary-700' 
                    : 'text-gray-600 hover:bg-gray-100'
                }`}
              >
                Discover Events
              </button>
              <button
                onClick={() => onViewChange('my-events')}
                className={`px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                  currentView === 'my-events' 
                    ? 'bg-primary-50 text-primary-700' 
                    : 'text-gray-600 hover:bg-gray-100'
                }`}
              >
                My Events
              </button>
              <button
                onClick={() => onViewChange('calendar')}
                className={`px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                  currentView === 'calendar' 
                    ? 'bg-primary-50 text-primary-700' 
                    : 'text-gray-600 hover:bg-gray-100'
                }`}
              >
                Calendar
              </button>
            </nav>
          </div>
          
          <div className="flex items-center gap-4">
            <div className="hidden sm:flex items-center gap-2 text-sm text-gray-500">
              <span className="w-2 h-2 bg-green-500 rounded-full"></span>
              <span>Live Events</span>
            </div>
            <button className="p-2 text-gray-600 hover:bg-gray-100 rounded-lg">
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9" />
              </svg>
            </button>
            <div className="w-8 h-8 bg-gray-200 rounded-full flex items-center justify-center">
              <span className="text-sm font-medium text-gray-600">U</span>
            </div>
          </div>
        </div>
      </div>
      
      <div className="md:hidden border-t border-gray-100">
        <div className="flex justify-around py-2">
          <button
            onClick={() => onViewChange('events')}
            className={`px-3 py-1 rounded-lg text-xs font-medium ${
              currentView === 'events' ? 'text-primary-600' : 'text-gray-600'
            }`}
          >
            Discover
          </button>
          <button
            onClick={() => onViewChange('my-events')}
            className={`px-3 py-1 rounded-lg text-xs font-medium ${
              currentView === 'my-events' ? 'text-primary-600' : 'text-gray-600'
            }`}
          >
            My Events
          </button>
          <button
            onClick={() => onViewChange('calendar')}
            className={`px-3 py-1 rounded-lg text-xs font-medium ${
              currentView === 'calendar' ? 'text-primary-600' : 'text-gray-600'
            }`}
          >
            Calendar
          </button>
        </div>
      </div>
    </header>
  );
}