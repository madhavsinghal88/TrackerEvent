import axios from 'axios';
import { Event, EventStats, CalendarData } from './types';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_URL,
});

export const getEvents = async (params?: {
  search?: string;
  city?: string;
  start_date?: string;
  end_date?: string;
  skip?: number;
  limit?: number;
}): Promise<Event[]> => {
  const response = await api.get('/api/events', { params });
  return response.data;
};

export const getEvent = async (eventId: number): Promise<Event> => {
  const response = await api.get(`/api/events/${eventId}`);
  return response.data;
};

export const getCities = async (): Promise<string[]> => {
  const response = await api.get('/api/cities');
  return response.data;
};

export const getStats = async (): Promise<EventStats> => {
  const response = await api.get('/api/stats');
  return response.data;
};

export const getUserEvents = async (userId: string): Promise<Event[]> => {
  const response = await api.get(`/api/user-events/${userId}`);
  return response.data;
};

export const addUserEvent = async (userId: string, eventId: number): Promise<void> => {
  await api.post('/api/user-events', { user_id: userId, event_id: eventId });
};

export const removeUserEvent = async (userId: string, eventId: number): Promise<void> => {
  await api.delete(`/api/user-events/${userId}/${eventId}`);
};

export const getCalendarEvents = async (
  userId: string,
  month?: number,
  year?: number
): Promise<CalendarData> => {
  const response = await api.get(`/api/calendar/${userId}`, { params: { month, year } });
  return response.data;
};

export const triggerScrape = async (): Promise<void> => {
  await api.post('/api/admin/scrape');
};