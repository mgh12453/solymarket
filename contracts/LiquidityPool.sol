// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

import "@openzeppelin/contracts/security/ReentrancyGuard.sol";
import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";

contract LiquidityPool is ReentrancyGuard, Ownable {
    using SafeERC20 for IERC20;
    
    IERC20 public immutable USDC;
    SolymarketCore public immutable core;
    
    struct PoolPosition {
        uint256 amount;
        uint256 timestamp;
        bool active;
    }
    
    mapping(address => PoolPosition) public positions;
    mapping(address => uint256) public rewards;
    
    uint256 public totalLiquidity;
    uint256 public rewardRate = 1000; // 10% APY in basis points
    uint256 public lastUpdateTime;
    uint256 public constant REWARD_PERIOD = 365 days;
    
    event LiquidityAdded(address indexed provider, uint256 amount);
    event LiquidityRemoved(address indexed provider, uint256 amount);
    event RewardsClaimed(address indexed provider, uint256 amount);
    
    constructor(address _usdc, address _core) {
        USDC = IERC20(_usdc);
        core = SolymarketCore(_core);
        lastUpdateTime = block.timestamp;
    }
    
    function addLiquidity(uint256 _amount) external nonReentrant {
        require(_amount > 0, "Amount must be positive");
        
        USDC.safeTransferFrom(msg.sender, address(this), _amount);
        
        // Update existing position
        if (positions[msg.sender].active) {
            _updateRewards(msg.sender);
            positions[msg.sender].amount += _amount;
        } else {
            positions[msg.sender] = PoolPosition({
                amount: _amount,
                timestamp: block.timestamp,
                active: true
            });
        }
        
        totalLiquidity += _amount;
        emit LiquidityAdded(msg.sender, _amount);
    }
    
    function removeLiquidity(uint256 _amount) external nonReentrant {
        require(positions[msg.sender].active, "No position");
        require(_amount <= positions[msg.sender].amount, "Insufficient balance");
        
        _updateRewards(msg.sender);
        
        positions[msg.sender].amount -= _amount;
        totalLiquidity -= _amount;
        
        if (positions[msg.sender].amount == 0) {
            positions[msg.sender].active = false;
        }
        
        USDC.safeTransfer(msg.sender, _amount);
        emit LiquidityRemoved(msg.sender, _amount);
    }
    
    function claimRewards() external nonReentrant {
        require(positions[msg.sender].active, "No position");
        
        _updateRewards(msg.sender);
        
        uint256 rewardAmount = rewards[msg.sender];
        require(rewardAmount > 0, "No rewards");
        
        rewards[msg.sender] = 0;
        USDC.safeTransfer(msg.sender, rewardAmount);
        
        emit RewardsClaimed(msg.sender, rewardAmount);
    }
    
    function _updateRewards(address _provider) internal {
        if (!positions[_provider].active) return;
        
        uint256 timeElapsed = block.timestamp - lastUpdateTime;
        uint256 reward = (positions[_provider].amount * rewardRate * timeElapsed) / (10000 * REWARD_PERIOD);
        
        rewards[_provider] += reward;
        lastUpdateTime = block.timestamp;
    }
    
    function getRewards(address _provider) external view returns (uint256) {
        if (!positions[_provider].active) return rewards[_provider];
        
        uint256 timeElapsed = block.timestamp - lastUpdateTime;
        uint256 pendingReward = (positions[_provider].amount * rewardRate * timeElapsed) / (10000 * REWARD_PERIOD);
        
        return rewards[_provider] + pendingReward;
    }
    
    function setRewardRate(uint256 _newRate) external onlyOwner {
        require(_newRate <= 5000, "Rate too high"); // Max 50% APY
        rewardRate = _newRate;
    }
}
