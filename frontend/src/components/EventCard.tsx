'use client';

import { Event } from '@/lib/types';
import { format } from 'date-fns';

interface EventCardProps {
  event: Event;
  onAddToMyEvents?: (eventId: number) => void;
  onRemoveFromMyEvents?: (eventId: number) => void;
  isInMyEvents?: boolean;
}

export default function EventCard({ event, onAddToMyEvents, onRemoveFromMyEvents, isInMyEvents }: EventCardProps) {
  const defaultImage = 'https://images.unsplash.com/photo-1540575467063-178a50c2df87?w=500&h=300&fit=crop';

  return (
    <div className="event-card">
      <div className="relative h-48 overflow-hidden">
        <img
          src={event.image_url || defaultImage}
          alt={event.title}
          className="w-full h-full object-cover"
        />
        <div className="absolute top-3 right-3 bg-white/90 px-2 py-1 rounded-full text-xs font-medium text-gray-700">
          {event.source}
        </div>
      </div>
      
      <div className="p-5">
        <div className="flex items-center gap-2 text-sm text-gray-500 mb-2">
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
          </svg>
          <span>{format(new Date(event.date), 'MMM dd, yyyy')}</span>
          <span className="text-gray-300">|</span>
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
          </svg>
          <span>{event.city}</span>
        </div>
        
        <h3 className="font-semibold text-lg text-gray-900 mb-2 line-clamp-2">
          {event.title}
        </h3>
        
        <p className="text-gray-600 text-sm mb-4 line-clamp-2">
          {event.description || 'No description available'}
        </p>
        
        <div className="flex gap-2">
          <button
            onClick={async (e) => {
              e.preventDefault();
              // If not already in My Events, add it first
              if (!isInMyEvents && onAddToMyEvents) {
                try {
                  await onAddToMyEvents(event.id);
                } catch (err) {
                  console.error('Failed to add event to My Events:', err);
                }
              }
              // Then open registration page
              window.open(event.registration_url, '_blank', 'noopener,noreferrer');
            }}
            className="btn-primary flex-1 text-center"
          >
            {isInMyEvents ? 'Registered ✓' : 'Register'}
          </button>
          {onAddToMyEvents && !isInMyEvents && (
            <button
              onClick={() => onAddToMyEvents(event.id)}
              className="btn-secondary"
              title="Save for Later"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" />
              </svg>
            </button>
          )}
          {onRemoveFromMyEvents && isInMyEvents && (
            <button
              onClick={() => onRemoveFromMyEvents(event.id)}
              className="btn-secondary text-red-500 hover:text-red-700"
              title="Remove from My Events"
            >
              <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
                <path fillRule="evenodd" d="M3.172 5.172a4 4 0 015.656 0L10 6.343l1.172-1.171a4 4 0 115.656 5.656L10 17.657l-6.828-6.829a4 4 0 010-5.656z" clipRule="evenodd" />
              </svg>
            </button>
          )}
        </div>
      </div>
    </div>
  );
}