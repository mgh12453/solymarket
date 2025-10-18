const { ethers } = require("hardhat");

async function main() {
  console.log("Deploying Solymarket contracts to Sonic testnet...");
  
  // Get the contract factories
  const SolymarketCore = await ethers.getContractFactory("SolymarketCore");
  const MarketFactory = await ethers.getContractFactory("MarketFactory");
  const LiquidityPool = await ethers.getContractFactory("LiquidityPool");
  
  // USDC address on Sonic testnet (you'll need to update this with actual testnet USDC address)
  const USDC_ADDRESS = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"; // Testnet USDC address
  
  console.log("Deploying SolymarketCore...");
  const core = await SolymarketCore.deploy(USDC_ADDRESS);
  await core.deployed();
  console.log("SolymarketCore deployed to:", core.address);
  
  console.log("Deploying MarketFactory...");
  const factory = await MarketFactory.deploy(core.address);
  await factory.deployed();
  console.log("MarketFactory deployed to:", factory.address);
  
  console.log("Deploying LiquidityPool...");
  const pool = await LiquidityPool.deploy(USDC_ADDRESS, core.address);
  await pool.deployed();
  console.log("LiquidityPool deployed to:", pool.address);
  
  // Create some default market templates
  console.log("Creating default market templates...");
  await factory.createTemplate(
    "Sports",
    "Sports betting markets",
    200, // 2% fee
    1 hours, // 1 hour minimum
    30 days // 30 days maximum
  );
  
  await factory.createTemplate(
    "Politics",
    "Political prediction markets",
    300, // 3% fee
    1 days, // 1 day minimum
    365 days // 1 year maximum
  );
  
  await factory.createTemplate(
    "Crypto",
    "Cryptocurrency prediction markets",
    250, // 2.5% fee
    1 hours, // 1 hour minimum
    90 days // 90 days maximum
  );
  
  console.log("Deployment completed successfully on Sonic testnet!");
  console.log("\nContract addresses:");
  console.log("SolymarketCore:", core.address);
  console.log("MarketFactory:", factory.address);
  console.log("LiquidityPool:", pool.address);
  console.log("USDC Token:", USDC_ADDRESS);
  console.log("Network: Sonic Testnet (Chain ID: 64165)");
  
  // Save addresses for frontend/backend integration
  const addresses = {
    core: core.address,
    factory: factory.address,
    pool: pool.address,
    usdc: USDC_ADDRESS,
    network: "sonic-testnet",
    chainId: 64165,
    rpcUrl: "https://rpc-testnet.soniclabs.com"
  };
  
  const fs = require('fs');
  fs.writeFileSync('deployed_addresses.json', JSON.stringify(addresses, null, 2));
  console.log("\nAddresses saved to deployed_addresses.json");
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });
