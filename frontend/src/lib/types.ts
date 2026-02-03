export interface Event {
  id: number;
  title: string;
  date: string;
  city: string;
  location?: string;
  description?: string;
  image_url?: string;
  registration_url: string;
  source: string;
}

export interface EventStats {
  total_events: number;
  upcoming_events: number;
  cities_count: number;
}

export interface CalendarData {
  [date: string]: Event[];
}