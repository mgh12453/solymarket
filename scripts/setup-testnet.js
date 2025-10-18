const { ethers } = require("hardhat");

async function main() {
  console.log("🔧 Setting up Solymarket on Sonic Testnet...");
  
  // Check if we have a private key
  if (!process.env.PRIVATE_KEY) {
    console.error("❌ Please set PRIVATE_KEY in your .env file");
    process.exit(1);
  }
  
  // Get the account
  const [deployer] = await ethers.getSigners();
  console.log("Deploying contracts with account:", deployer.address);
  
  // Check balance
  const balance = await deployer.getBalance();
  console.log("Account balance:", ethers.utils.formatEther(balance), "ETH");
  
  if (balance.lt(ethers.utils.parseEther("0.1"))) {
    console.warn("⚠️  Low balance! You may need testnet tokens.");
    console.log("Get testnet tokens from: https://faucet.soniclabs.com");
  }
  
  // Load deployed addresses
  const fs = require('fs');
  let addresses = {};
  
  try {
    const data = fs.readFileSync('deployed_addresses.json', 'utf8');
    addresses = JSON.parse(data);
    console.log("📋 Found existing deployment:", addresses.network);
  } catch (error) {
    console.log("📋 No existing deployment found, will deploy new contracts");
  }
  
  if (addresses.core) {
    console.log("\n🔍 Verifying existing contracts...");
    
    // Verify core contract
    const core = await ethers.getContractAt("SolymarketCore", addresses.core);
    try {
      const owner = await core.owner();
      console.log("✅ SolymarketCore verified, owner:", owner);
    } catch (error) {
      console.log("❌ SolymarketCore verification failed");
    }
    
    // Verify factory contract
    const factory = await ethers.getContractAt("MarketFactory", addresses.factory);
    try {
      const coreAddress = await factory.core();
      console.log("✅ MarketFactory verified, core:", coreAddress);
    } catch (error) {
      console.log("❌ MarketFactory verification failed");
    }
    
    // Verify pool contract
    const pool = await ethers.getContractAt("LiquidityPool", addresses.pool);
    try {
      const usdcAddress = await pool.USDC();
      console.log("✅ LiquidityPool verified, USDC:", usdcAddress);
    } catch (error) {
      console.log("❌ LiquidityPool verification failed");
    }
  }
  
  console.log("\n🎯 Testnet Setup Complete!");
  console.log("Ready to deploy and test Solymarket on Sonic Testnet");
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error("❌ Setup failed:", error);
    process.exit(1);
  });
