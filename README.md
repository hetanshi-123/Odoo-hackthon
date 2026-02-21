# Fleet Management Frontend

A modern React dashboard for fleet and logistics operations.

## Tech Stack
- React.js (Vite)
- Tailwind CSS
- Axios
- Recharts
- Lucide React
- React Router

## Prerequisites
- Node.js (v18+)
- npm or yarn

## Getting Started

1. **Install Dependencies**:
   ```bash
   cd frontend
   npm install
   ```

2. **Run Development Server**:
   ```bash
   npm run dev
   ```

3. **Backend Integration**:
   - Ensure your FastAPI backend is running on `http://localhost:8000`.
   - The frontend uses Vite's proxy (configured in `vite.config.js`) to handle API requests.

## Features
- **Dashboard**: KPI cards, fuel cost charts, and fleet health overview.
- **Vehicles**: Register and manage fleet assets with status tracking.
- **Drivers**: Onboard drivers with license expiration monitoring.
- **Trips**: Dispatcher with automatic capacity and availability validation.
- **Maintenance**: Log services to keep the fleet in peak condition.
- **Fuel**: Track consumption and costs per vehicle.
