const { ethers } = require("hardhat");

async function main() {
  console.log("🚀 Deploying Solymarket contracts to Sonic Testnet...");
  console.log("Network: Sonic Testnet (Chain ID: 64165)");
  console.log("RPC URL: https://rpc-testnet.soniclabs.com");
  
  // Get the contract factories
  const SolymarketCore = await ethers.getContractFactory("SolymarketCore");
  const MarketFactory = await ethers.getContractFactory("MarketFactory");
  const LiquidityPool = await ethers.getContractFactory("LiquidityPool");
  
  // USDC address on Sonic testnet
  const USDC_ADDRESS = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913";
  
  console.log("\n📦 Deploying SolymarketCore...");
  const core = await SolymarketCore.deploy(USDC_ADDRESS);
  await core.deployed();
  console.log("✅ SolymarketCore deployed to:", core.address);
  
  console.log("\n📦 Deploying MarketFactory...");
  const factory = await MarketFactory.deploy(core.address);
  await factory.deployed();
  console.log("✅ MarketFactory deployed to:", factory.address);
  
  console.log("\n📦 Deploying LiquidityPool...");
  const pool = await LiquidityPool.deploy(USDC_ADDRESS, core.address);
  await pool.deployed();
  console.log("✅ LiquidityPool deployed to:", pool.address);
  
  // Create some default market templates
  console.log("\n🏗️  Creating default market templates...");
  await factory.createTemplate(
    "Sports",
    "Sports betting markets",
    200, // 2% fee
    1 * 60 * 60, // 1 hour minimum (in seconds)
    30 * 24 * 60 * 60 // 30 days maximum (in seconds)
  );
  console.log("✅ Sports template created");
  
  await factory.createTemplate(
    "Politics",
    "Political prediction markets",
    300, // 3% fee
    24 * 60 * 60, // 1 day minimum
    365 * 24 * 60 * 60 // 1 year maximum
  );
  console.log("✅ Politics template created");
  
  await factory.createTemplate(
    "Crypto",
    "Cryptocurrency prediction markets",
    250, // 2.5% fee
    1 * 60 * 60, // 1 hour minimum
    90 * 24 * 60 * 60 // 90 days maximum
  );
  console.log("✅ Crypto template created");
  
  console.log("\n🎉 Deployment completed successfully on Sonic Testnet!");
  console.log("\n📋 Contract Summary:");
  console.log("===================");
  console.log("SolymarketCore:", core.address);
  console.log("MarketFactory:", factory.address);
  console.log("LiquidityPool:", pool.address);
  console.log("USDC Token:", USDC_ADDRESS);
  console.log("Network: Sonic Testnet");
  console.log("Chain ID: 64165");
  console.log("RPC URL: https://rpc-testnet.soniclabs.com");
  
  // Save addresses for frontend/backend integration
  const addresses = {
    core: core.address,
    factory: factory.address,
    pool: pool.address,
    usdc: USDC_ADDRESS,
    network: "sonic-testnet",
    chainId: 64165,
    rpcUrl: "https://rpc-testnet.soniclabs.com",
    explorerUrl: "https://explorer-testnet.soniclabs.com"
  };
  
  const fs = require('fs');
  fs.writeFileSync('deployed_addresses.json', JSON.stringify(addresses, null, 2));
  console.log("\n💾 Addresses saved to deployed_addresses.json");
  
  console.log("\n🔗 Next Steps:");
  console.log("1. Update your .env file with the contract addresses above");
  console.log("2. Start the Django backend: cd backend && python manage.py runserver");
  console.log("3. Test the API endpoints");
  console.log("4. Deploy to mainnet when ready for production");
  
  console.log("\n🌐 Explorer Links:");
  console.log(`SolymarketCore: https://explorer-testnet.soniclabs.com/address/${core.address}`);
  console.log(`MarketFactory: https://explorer-testnet.soniclabs.com/address/${factory.address}`);
  console.log(`LiquidityPool: https://explorer-testnet.soniclabs.com/address/${pool.address}`);
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error("❌ Deployment failed:", error);
    process.exit(1);
  });
