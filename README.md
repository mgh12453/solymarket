# Solymarket - Prediction Markets on Sonic Network

Solymarket is a decentralized prediction market platform built on the Sonic network, similar to Polymarket but optimized for Sonic's high-performance blockchain.

## Features

- **High-Performance Trading**: Built on Sonic network with 400,000 TPS and sub-second finality
- **EVM Compatibility**: Full Solidity support with existing developer tools
- **Automated Market Making**: Built-in liquidity pools and matching system
- **User-Friendly Interface**: Django REST API with comprehensive endpoints
- **Real-time Updates**: WebSocket support for live market data
- **Fee Monetization**: Built-in fee structure for market creators and platform

## Architecture

### Smart Contracts (Solidity)
- **SolymarketCore**: Main contract handling markets, bets, and payouts
- **MarketFactory**: Template-based market creation
- **LiquidityPool**: Automated liquidity provision with rewards

### Backend (Django)
- **Markets API**: Market creation, management, and resolution
- **Bets API**: Betting system with matching engine
- **Users API**: User profiles and statistics
- **Blockchain Integration**: Web3 service for contract interaction

## Quick Start

### Prerequisites
- Node.js 16+
- Python 3.11+
- PostgreSQL 15+
- Redis 7+

### 1. Smart Contract Deployment

```bash
# Install dependencies
npm install

# Configure environment
cp env.example .env
# Edit .env with your private key and Sonic testnet RPC URL

# Compile contracts
npm run compile

# Deploy to Sonic testnet (default)
npm run deploy

# Or explicitly deploy to testnet
npm run deploy:testnet

# Deploy to Sonic mainnet (production only)
npm run deploy:mainnet
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp ../env.example .env
# Edit .env with database and blockchain settings

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Start development server
python manage.py runserver
```

### 3. Using Docker

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## API Endpoints

### Markets
- `GET /api/v1/markets/` - List all markets
- `POST /api/v1/markets/` - Create new market
- `GET /api/v1/markets/{id}/` - Get market details
- `POST /api/v1/markets/{id}/resolve/` - Resolve market
- `POST /api/v1/markets/{id}/add-liquidity/` - Add liquidity

### Bets
- `GET /api/v1/bets/` - List user bets
- `POST /api/v1/bets/` - Place new bet
- `GET /api/v1/bets/{id}/` - Get bet details
- `POST /api/v1/bets/{id}/claim/` - Claim winnings
- `POST /api/v1/bets/{id}/cancel/` - Cancel bet

### Users
- `POST /api/v1/users/register/` - User registration
- `GET /api/v1/users/profile/` - User profile
- `GET /api/v1/users/stats/` - User statistics
- `GET /api/v1/users/leaderboard/` - Leaderboard

### Blockchain
- `POST /api/v1/blockchain/sync/market/{id}/` - Sync market data
- `GET /api/v1/blockchain/status/` - Blockchain status

## Smart Contract Functions

### SolymarketCore
```solidity
// Create a new market
function createMarket(string memory question, uint256 endTime, uint256 resolutionTime, uint256 fee)

// Place a bet
function placeBet(uint256 marketId, uint256 outcome, uint256 amount, uint256 minOdds)

// Add liquidity
function addLiquidity(uint256 marketId, uint256 amount)

// Resolve market
function resolveMarket(uint256 marketId, uint256 winningOutcome)

// Claim winnings
function claimWinnings(uint256 betId)
```

## Configuration

### Environment Variables

```bash
# Blockchain (Testnet by default)
PRIVATE_KEY=your_private_key
NETWORK=testnet
SONIC_TESTNET_RPC_URL=https://rpc-testnet.soniclabs.com
USDC_ADDRESS=0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913

# Contract Addresses (set after deployment)
CORE_CONTRACT_ADDRESS=0x...
FACTORY_CONTRACT_ADDRESS=0x...
POOL_CONTRACT_ADDRESS=0x...

# Database
DB_NAME=solymarket
DB_USER=postgres
DB_PASSWORD=password
DB_HOST=localhost
DB_PORT=5432

# Redis
REDIS_URL=redis://localhost:6379/0

# Django
SECRET_KEY=your_secret_key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

## Development

### Running Tests
```bash
# Smart contracts
npm test

# Backend
python manage.py test
```

### Code Quality
```bash
# Solidity linting
npx solhint contracts/*.sol

# Python linting
flake8 backend/
black backend/
```

## Deployment

### Production Checklist
- [ ] Update environment variables
- [ ] Set DEBUG=False
- [ ] Configure proper database
- [ ] Set up SSL certificates
- [ ] Configure load balancer
- [ ] Set up monitoring
- [ ] Deploy contracts to mainnet
- [ ] Verify contract addresses

### Sonic Network Deployment
1. Deploy contracts to Sonic testnet first for testing
2. Update contract addresses in Django settings
3. Test all functionality on testnet
4. Deploy to Sonic mainnet for production
5. Configure production database
6. Set up monitoring and logging
7. Deploy Django application

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

- Documentation: [Sonic Labs Docs](https://docs.soniclabs.com/sonic/build-on-sonic)
- Community: [Sonic Discord](https://discord.gg/sonic)
- Issues: GitHub Issues

## Roadmap

- [ ] Mobile app integration
- [ ] Advanced order types
- [ ] Cross-chain compatibility
- [ ] Governance token
- [ ] Advanced analytics
- [ ] API rate limiting
- [ ] WebSocket real-time updates
