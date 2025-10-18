// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

import "@openzeppelin/contracts/security/ReentrancyGuard.sol";
import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";

contract SolymarketCore is ReentrancyGuard, Ownable {
    using SafeERC20 for IERC20;

    // Events
    event MarketCreated(
        uint256 indexed marketId,
        address indexed creator,
        string question,
        uint256 endTime,
        uint256 resolutionTime,
        uint256 fee
    );
    
    event BetPlaced(
        uint256 indexed marketId,
        address indexed bettor,
        uint256 outcome,
        uint256 amount,
        uint256 odds
    );
    
    event BetMatched(
        uint256 indexed marketId,
        address indexed bettor1,
        address indexed bettor2,
        uint256 outcome1,
        uint256 outcome2,
        uint256 amount1,
        uint256 amount2
    );
    
    event MarketResolved(
        uint256 indexed marketId,
        uint256 winningOutcome,
        uint256 totalPayout
    );
    
    event LiquidityAdded(
        uint256 indexed marketId,
        address indexed provider,
        uint256 amount
    );

    // Structs
    struct Market {
        uint256 id;
        address creator;
        string question;
        uint256 endTime;
        uint256 resolutionTime;
        uint256 fee; // Fee in basis points (100 = 1%)
        bool resolved;
        uint256 winningOutcome;
        uint256 totalLiquidity;
        mapping(uint256 => uint256) outcomeLiquidity;
        mapping(uint256 => uint256) outcomeOdds;
    }

    struct Bet {
        uint256 id;
        address bettor;
        uint256 marketId;
        uint256 outcome;
        uint256 amount;
        uint256 odds;
        bool matched;
        uint256 matchedAmount;
        address matchedWith;
        uint256 timestamp;
    }

    struct OrderBook {
        mapping(uint256 => mapping(uint256 => uint256)) orders; // outcome => odds => amount
        mapping(uint256 => uint256[]) oddsList; // outcome => array of odds
    }

    // State variables
    mapping(uint256 => Market) public markets;
    mapping(uint256 => Bet) public bets;
    mapping(uint256 => OrderBook) public orderBooks;
    mapping(address => uint256[]) public userBets;
    mapping(address => uint256[]) public userMarkets;
    
    uint256 public nextMarketId = 1;
    uint256 public nextBetId = 1;
    uint256 public platformFee = 250; // 2.5% platform fee in basis points
    uint256 public constant MAX_FEE = 1000; // 10% max fee
    
    IERC20 public immutable USDC; // Native USDC on Sonic
    
    constructor(address _usdc) {
        USDC = IERC20(_usdc);
    }

    // Modifiers
    modifier marketExists(uint256 _marketId) {
        require(markets[_marketId].id != 0, "Market does not exist");
        _;
    }
    
    modifier marketNotResolved(uint256 _marketId) {
        require(!markets[_marketId].resolved, "Market already resolved");
        _;
    }
    
    modifier validOutcome(uint256 _marketId, uint256 _outcome) {
        require(_outcome >= 0 && _outcome <= 1, "Invalid outcome");
        _;
    }

    // Core functions
    function createMarket(
        string memory _question,
        uint256 _endTime,
        uint256 _resolutionTime,
        uint256 _fee
    ) external returns (uint256) {
        require(_endTime > block.timestamp, "End time must be in future");
        require(_resolutionTime > _endTime, "Resolution time must be after end time");
        require(_fee <= MAX_FEE, "Fee too high");
        
        uint256 marketId = nextMarketId++;
        Market storage market = markets[marketId];
        
        market.id = marketId;
        market.creator = msg.sender;
        market.question = _question;
        market.endTime = _endTime;
        market.resolutionTime = _resolutionTime;
        market.fee = _fee;
        market.resolved = false;
        market.totalLiquidity = 0;
        
        // Initialize odds for both outcomes
        market.outcomeOdds[0] = 10000; // 1:1 odds (10000 = 100%)
        market.outcomeOdds[1] = 10000; // 1:1 odds
        
        userMarkets[msg.sender].push(marketId);
        
        emit MarketCreated(marketId, msg.sender, _question, _endTime, _resolutionTime, _fee);
        
        return marketId;
    }

    function addLiquidity(uint256 _marketId, uint256 _amount) external marketExists(_marketId) marketNotResolved(_marketId) {
        require(_amount > 0, "Amount must be positive");
        require(block.timestamp < markets[_marketId].endTime, "Market ended");
        
        USDC.safeTransferFrom(msg.sender, address(this), _amount);
        
        markets[_marketId].totalLiquidity += _amount;
        
        // Distribute liquidity equally between outcomes
        markets[_marketId].outcomeLiquidity[0] += _amount / 2;
        markets[_marketId].outcomeLiquidity[1] += _amount / 2;
        
        // Update odds based on liquidity
        _updateOdds(_marketId);
        
        emit LiquidityAdded(_marketId, msg.sender, _amount);
    }

    function placeBet(
        uint256 _marketId,
        uint256 _outcome,
        uint256 _amount,
        uint256 _minOdds
    ) external marketExists(_marketId) marketNotResolved(_marketId) validOutcome(_marketId, _outcome) {
        require(_amount > 0, "Amount must be positive");
        require(block.timestamp < markets[_marketId].endTime, "Market ended");
        require(markets[_marketId].outcomeOdds[_outcome] >= _minOdds, "Odds too low");
        
        USDC.safeTransferFrom(msg.sender, address(this), _amount);
        
        uint256 betId = nextBetId++;
        Bet storage bet = bets[betId];
        
        bet.id = betId;
        bet.bettor = msg.sender;
        bet.marketId = _marketId;
        bet.outcome = _outcome;
        bet.amount = _amount;
        bet.odds = markets[_marketId].outcomeOdds[_outcome];
        bet.matched = false;
        bet.timestamp = block.timestamp;
        
        userBets[msg.sender].push(betId);
        
        // Try to match with existing orders
        _tryMatchBet(betId);
        
        emit BetPlaced(_marketId, msg.sender, _outcome, _amount, bet.odds);
    }

    function _tryMatchBet(uint256 _betId) internal {
        Bet storage bet = bets[_betId];
        uint256 marketId = bet.marketId;
        uint256 outcome = bet.outcome;
        uint256 oppositeOutcome = outcome == 0 ? 1 : 0;
        
        OrderBook storage orderBook = orderBooks[marketId];
        
        // Look for matching orders in opposite outcome
        uint256[] storage oddsList = orderBook.oddsList[oppositeOutcome];
        
        for (uint256 i = 0; i < oddsList.length; i++) {
            uint256 odds = oddsList[i];
            uint256 availableAmount = orderBook.orders[oppositeOutcome][odds];
            
            if (availableAmount > 0) {
                uint256 matchAmount = bet.amount < availableAmount ? bet.amount : availableAmount;
                
                // Create matched bet for opposite outcome
                uint256 matchedBetId = nextBetId++;
                Bet storage matchedBet = bets[matchedBetId];
                matchedBet.id = matchedBetId;
                matchedBet.bettor = address(this); // Placeholder for matched bet
                matchedBet.marketId = marketId;
                matchedBet.outcome = oppositeOutcome;
                matchedBet.amount = matchAmount;
                matchedBet.odds = odds;
                matchedBet.matched = true;
                matchedBet.matchedAmount = matchAmount;
                matchedBet.matchedWith = bet.bettor;
                matchedBet.timestamp = block.timestamp;
                
                // Update original bet
                bet.matched = true;
                bet.matchedAmount = matchAmount;
                bet.matchedWith = address(this); // Placeholder
                
                // Update order book
                orderBook.orders[oppositeOutcome][odds] -= matchAmount;
                if (orderBook.orders[oppositeOutcome][odds] == 0) {
                    // Remove odds from list if no more orders
                    orderBook.oddsList[oppositeOutcome][i] = orderBook.oddsList[oppositeOutcome][oddsList.length - 1];
                    orderBook.oddsList[oppositeOutcome].pop();
                }
                
                emit BetMatched(marketId, bet.bettor, address(this), outcome, oppositeOutcome, matchAmount, matchAmount);
                break;
            }
        }
        
        // If not fully matched, add to order book
        if (!bet.matched) {
            orderBook.orders[outcome][bet.odds] += bet.amount;
            if (orderBook.orders[outcome][bet.odds] == bet.amount) {
                orderBook.oddsList[outcome].push(bet.odds);
            }
        }
    }

    function _updateOdds(uint256 _marketId) internal {
        Market storage market = markets[_marketId];
        
        // Simple odds calculation based on liquidity
        if (market.outcomeLiquidity[0] > 0 && market.outcomeLiquidity[1] > 0) {
            market.outcomeOdds[0] = (market.outcomeLiquidity[1] * 10000) / market.outcomeLiquidity[0];
            market.outcomeOdds[1] = (market.outcomeLiquidity[0] * 10000) / market.outcomeLiquidity[1];
        }
    }

    function resolveMarket(uint256 _marketId, uint256 _winningOutcome) external marketExists(_marketId) onlyOwner {
        require(block.timestamp >= markets[_marketId].resolutionTime, "Resolution time not reached");
        require(!markets[_marketId].resolved, "Market already resolved");
        require(_winningOutcome == 0 || _winningOutcome == 1, "Invalid winning outcome");
        
        markets[_marketId].resolved = true;
        markets[_marketId].winningOutcome = _winningOutcome;
        
        // Calculate and distribute payouts
        _distributePayouts(_marketId, _winningOutcome);
        
        emit MarketResolved(_marketId, _winningOutcome, markets[_marketId].totalLiquidity);
    }

    function _distributePayouts(uint256 _marketId, uint256 _winningOutcome) internal {
        // This is a simplified payout distribution
        // In a real implementation, you'd need to track individual bet payouts
        Market storage market = markets[_marketId];
        
        // Calculate total payout for winning outcome
        uint256 totalPayout = market.outcomeLiquidity[_winningOutcome];
        
        // Platform fee
        uint256 platformFeeAmount = (totalPayout * platformFee) / 10000;
        uint256 creatorFeeAmount = (totalPayout * market.fee) / 10000;
        
        // Transfer fees
        if (platformFeeAmount > 0) {
            USDC.safeTransfer(owner(), platformFeeAmount);
        }
        
        if (creatorFeeAmount > 0) {
            USDC.safeTransfer(market.creator, creatorFeeAmount);
        }
    }

    function claimWinnings(uint256 _betId) external nonReentrant {
        Bet storage bet = bets[_betId];
        require(bet.bettor == msg.sender, "Not your bet");
        require(markets[bet.marketId].resolved, "Market not resolved");
        
        uint256 winningOutcome = markets[bet.marketId].winningOutcome;
        uint256 payout = 0;
        
        if (bet.outcome == winningOutcome) {
            // Calculate payout based on odds
            payout = (bet.amount * bet.odds) / 10000;
        } else {
            // Return original bet amount for losing bets
            payout = bet.amount;
        }
        
        require(payout > 0, "No payout available");
        
        // Mark bet as claimed (simplified - in real implementation, track claim status)
        bet.amount = 0;
        
        USDC.safeTransfer(msg.sender, payout);
    }

    // View functions
    function getMarket(uint256 _marketId) external view returns (
        uint256 id,
        address creator,
        string memory question,
        uint256 endTime,
        uint256 resolutionTime,
        uint256 fee,
        bool resolved,
        uint256 winningOutcome,
        uint256 totalLiquidity
    ) {
        Market storage market = markets[_marketId];
        return (
            market.id,
            market.creator,
            market.question,
            market.endTime,
            market.resolutionTime,
            market.fee,
            market.resolved,
            market.winningOutcome,
            market.totalLiquidity
        );
    }

    function getMarketOdds(uint256 _marketId) external view returns (uint256 odds0, uint256 odds1) {
        return (markets[_marketId].outcomeOdds[0], markets[_marketId].outcomeOdds[1]);
    }

    function getUserBets(address _user) external view returns (uint256[] memory) {
        return userBets[_user];
    }

    function getUserMarkets(address _user) external view returns (uint256[] memory) {
        return userMarkets[_user];
    }

    function getBet(uint256 _betId) external view returns (
        uint256 id,
        address bettor,
        uint256 marketId,
        uint256 outcome,
        uint256 amount,
        uint256 odds,
        bool matched,
        uint256 matchedAmount,
        address matchedWith,
        uint256 timestamp
    ) {
        Bet storage bet = bets[_betId];
        return (
            bet.id,
            bet.bettor,
            bet.marketId,
            bet.outcome,
            bet.amount,
            bet.odds,
            bet.matched,
            bet.matchedAmount,
            bet.matchedWith,
            bet.timestamp
        );
    }

    // Admin functions
    function setPlatformFee(uint256 _newFee) external onlyOwner {
        require(_newFee <= MAX_FEE, "Fee too high");
        platformFee = _newFee;
    }

    function emergencyWithdraw() external onlyOwner {
        uint256 balance = USDC.balanceOf(address(this));
        USDC.safeTransfer(owner(), balance);
    }
}
