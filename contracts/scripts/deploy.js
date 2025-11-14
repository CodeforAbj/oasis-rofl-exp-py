import hre from "hardhat";

async function main() {
  console.log("Deploying SubmissionEvaluator to Sapphire Testnet...");

  const SubmissionEvaluator = await hre.ethers.getContractFactory("SubmissionEvaluator");
  const contract = await SubmissionEvaluator.deploy();

  await contract.waitForDeployment();

  const contractAddress = await contract.getAddress();

  console.log("✅ SubmissionEvaluator deployed to:", contractAddress);
  console.log("\n📝 Save this address to your .env.contract file:");
  console.log(`CONTRACT_ADDRESS=${contractAddress}`);
  console.log("\n🔍 View on explorer:");
  console.log(`https://testnet.explorer.sapphire.oasis.io/address/${contractAddress}`);
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });
