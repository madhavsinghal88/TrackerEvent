# EventHub - Full-Stack Event Aggregation Platform

A comprehensive event aggregation platform that scrapes SAP events, stores them in a database, and provides a modern frontend for discovering and managing events.

## 🚀 Features

- **Event Discovery**: Grid layout of event cards with images, titles, dates, cities, and descriptions
- **SAP Events Scraper**: Automated daily scraping of SAP events from sap.com/india/events/finder.html
- **Search & Filter**: Real-time search and filtering by date range and location
- **My Events**: Personal collection of events you plan to attend
- **Calendar View**: Monthly calendar visualization of events
- **Responsive Design**: Modern UI similar to Eventbrite
- **Auto Updates**: Daily automatic scraping with duplicate detection

## 🛠 Tech Stack

### Frontend
- **Next.js 14** with App Router
- **Tailwind CSS** for styling
- **TypeScript** for type safety
- **date-fns** for date formatting
- **Axios** for API requests

### Backend
- **Python FastAPI** for REST API
- **SQLAlchemy** for ORM
- **PostgreSQL** for database
- **BeautifulSoup4** for web scraping
- **APScheduler** for scheduled tasks

### Deployment
- **Frontend**: Vercel
- **Backend**: Render / Railway
- **Database**: Supabase (PostgreSQL)

## 📁 Project Structure

```
event-platform/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── models.py            # SQLAlchemy models
│   ├── database.py          # Database configuration
│   ├── scraper.py           # SAP events scraper
│   ├── scheduler.py         # Daily scheduler
│   ├── requirements.txt     # Python dependencies
│   ├── Procfile             # Railway deployment config
│   └── render.yaml          # Render configuration
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── layout.tsx   # Root layout
│   │   │   ├── page.tsx     # Main page
│   │   │   └── globals.css  # Global styles
│   │   ├── components/
│   │   │   ├── Header.tsx       # Navigation header
│   │   │   ├── EventCard.tsx    # Event card component
│   │   │   ├── SearchFilters.tsx # Search & filter UI
│   │   │   ├── CalendarView.tsx  # Calendar component
│   │   │   └── StatsCards.tsx    # Statistics display
│   │   └── lib/
│   │       ├── api.ts       # API client functions
│   │       └── types.ts     # TypeScript types
│   ├── package.json
│   ├── tailwind.config.js
│   ├── tsconfig.json
│   ├── next.config.js
│   └── vercel.json          # Vercel deployment config
└── README.md
```

## 🚀 Getting Started

### Prerequisites
- Node.js 18+
- Python 3.9+
- PostgreSQL database

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your database URL
```

5. Run the application:
```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Configure environment:
```bash
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local
```

4. Run development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## 📡 API Endpoints

### Events
- `GET /api/events` - List all events with filtering
- `GET /api/events/{id}` - Get single event
- `POST /api/events` - Create new event
- `GET /api/cities` - Get list of cities
- `GET /api/stats` - Get event statistics

### User Events
- `GET /api/user-events/{user_id}` - Get user's saved events
- `POST /api/user-events` - Add event to user's list
- `DELETE /api/user-events/{user_id}/{event_id}` - Remove event

### Calendar
- `GET /api/calendar/{user_id}` - Get calendar events for a month

### Admin
- `POST /api/admin/scrape` - Trigger manual scraping

## 🔧 Deployment

### Frontend (Vercel)

1. Push your code to GitHub
2. Connect your repository to Vercel
3. Add environment variable:
   - `NEXT_PUBLIC_API_URL`: Your backend URL
4. Deploy automatically on push

### Backend (Render)

1. Push your code to GitHub
2. Create a new Web Service on Render
3. Connect your repository
4. Set environment variables:
   - `DATABASE_URL`: Supabase PostgreSQL connection string
5. Deploy

### Database (Supabase)

1. Create a new project on Supabase
2. Get the PostgreSQL connection string
3. Add it to your backend environment variables
4. Tables will be created automatically on startup

## 📊 Web Scraper

The scraper automatically:
- Extracts events from SAP events finder page
- Collects: title, date, location, description, registration URL
- Stores in PostgreSQL with duplicate detection
- Runs daily at 2 AM via APScheduler

### Manual Scraping

```bash
cd backend
python scraper.py
```

## 🎨 UI Components

### EventCard
Displays event information with:
- Event image
- Date and city badges
- Title and description
- Register button
- Add/remove from My Events

### CalendarView
Monthly calendar showing:
- Events on each day
- Event count per day
- Navigation between months
- Click to view event details

### SearchFilters
Real-time filtering by:
- Search text
- City dropdown
- Date range picker

## 🔐 Environment Variables

### Backend (.env)
```
DATABASE_URL=postgresql://user:password@host:5432/dbname
```

### Frontend (.env.local)
```
NEXT_PUBLIC_API_URL=http://your-backend-url.com
```

## 📝 License

MIT License - feel free to use this project for learning and development.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

## 📧 Support

For questions or issues, please open a GitHub issue.
