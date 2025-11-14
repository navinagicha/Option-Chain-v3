# Option Chain Trading System

A professional real-time option chain trading system with Greeks calculations and interpretation analysis, built with Python FastAPI backend and vanilla JavaScript frontend.

## Features

### Backend (Python FastAPI)
- **Real-time Data**: 1-second refresh rate with 5-second fallback on errors
- **Greeks Calculations**: Delta, Gamma, Theta, Vega, Rho, IV
- **Broker Integration**: Finvasia/Shoonya API integration
- **Professional Interpretation**: Long Buildup, Short Buildup, Long Liquidation, Short Covering
- **Market Hours**: Automatic market hours detection (9:15 AM - 3:30 PM)

### Frontend (Vanilla JavaScript)
- **Real-time Updates**: Auto-refresh with configurable intervals
- **Professional UI**: Color-coded Greeks, ATM highlighting
- **Interpretation Columns**: CE and PE interpretation with trend indicators
- **Responsive Design**: Works on desktop and mobile
- **Error Handling**: Graceful error handling and retry logic

## Project Structure

```
option-chain-system/
├── backend/
│   ├── src/
│   │   ├── services/
│   │   │   ├── option_chain_service.py
│   │   │   ├── greeks_calculator.py
│   │   │   └── __init__.py
│   │   ├── models/
│   │   │   └── __init__.py
│   │   ├── utils/
│   │   │   └── __init__.py
│   │   └── main.py
│   ├── requirements.txt
│   ├── .env.example
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   └── option-chain.js
│   │   ├── services/
│   │   │   └── api.js
│   │   ├── styles/
│   │   │   └── main.css
│   │   └── utils/
│   │       └── formatters.js
│   ├── public/
│   │   └── index.html
│   ├── package.json
│   └── Dockerfile
├── shared/
│   └── types.ts
├── docker-compose.yml
├── .gitignore
└── README.md
```

## Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- Docker (optional)

### Backend Setup
```bash
cd backend
pip install -r requirements.txt
python src/main.py
```

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### Docker Setup
```bash
docker-compose up
```

## Configuration

### Backend Configuration
Create `.env` file in backend directory:
```env
API_KEY=your_api_key
API_SECRET=your_api_secret
BROKER_URL=https://api.shoonya.com
```

### Frontend Configuration
Update API endpoint in `frontend/src/services/api.js`:
```javascript
const API_BASE_URL = 'http://localhost:8000/api';
```

## API Endpoints

- `GET /api/status` - Check connection status
- `POST /api/login` - Login to broker
- `GET /api/symbols?exchange=NFO` - Get available symbols
- `GET /api/expiries?exchange=NFO&symbol=NIFTY` - Get expiries
- `GET /api/option-chain?exchange=NFO&symbol=NIFTY&expiry=2024-01-25` - Get option chain data

## Integration Guide

See [INTEGRATION.md](INTEGRATION.md) for detailed integration steps with your existing project.

## License

MIT License