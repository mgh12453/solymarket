// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

import "./SolymarketCore.sol";

contract MarketFactory is Ownable {
    SolymarketCore public immutable core;
    
    struct MarketTemplate {
        string name;
        string description;
        uint256 defaultFee;
        uint256 minDuration;
        uint256 maxDuration;
        bool active;
    }
    
    mapping(uint256 => MarketTemplate) public templates;
    uint256 public nextTemplateId = 1;
    
    event TemplateCreated(uint256 indexed templateId, string name);
    event TemplateUpdated(uint256 indexed templateId, bool active);
    event MarketCreatedFromTemplate(uint256 indexed marketId, uint256 indexed templateId, address creator);
    
    constructor(address _core) {
        core = SolymarketCore(_core);
    }
    
    function createTemplate(
        string memory _name,
        string memory _description,
        uint256 _defaultFee,
        uint256 _minDuration,
        uint256 _maxDuration
    ) external onlyOwner returns (uint256) {
        uint256 templateId = nextTemplateId++;
        
        templates[templateId] = MarketTemplate({
            name: _name,
            description: _description,
            defaultFee: _defaultFee,
            minDuration: _minDuration,
            maxDuration: _maxDuration,
            active: true
        });
        
        emit TemplateCreated(templateId, _name);
        return templateId;
    }
    
    function createMarketFromTemplate(
        uint256 _templateId,
        string memory _question,
        uint256 _endTime,
        uint256 _resolutionTime
    ) external returns (uint256) {
        MarketTemplate storage template = templates[_templateId];
        require(template.active, "Template not active");
        
        uint256 duration = _endTime - block.timestamp;
        require(duration >= template.minDuration, "Duration too short");
        require(duration <= template.maxDuration, "Duration too long");
        
        uint256 marketId = core.createMarket(
            _question,
            _endTime,
            _resolutionTime,
            template.defaultFee
        );
        
        emit MarketCreatedFromTemplate(marketId, _templateId, msg.sender);
        return marketId;
    }
    
    function updateTemplate(uint256 _templateId, bool _active) external onlyOwner {
        require(templates[_templateId].name.length > 0, "Template not found");
        templates[_templateId].active = _active;
        emit TemplateUpdated(_templateId, _active);
    }
    
    function getTemplate(uint256 _templateId) external view returns (
        string memory name,
        string memory description,
        uint256 defaultFee,
        uint256 minDuration,
        uint256 maxDuration,
        bool active
    ) {
        MarketTemplate storage template = templates[_templateId];
        return (
            template.name,
            template.description,
            template.defaultFee,
            template.minDuration,
            template.maxDuration,
            template.active
        );
    }
}
