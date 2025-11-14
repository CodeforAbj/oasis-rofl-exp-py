import hre from "hardhat";
import dotenv from "dotenv";

dotenv.config({ path: ".env.contract" });

async function main() {
  const contractAddress = process.env.CONTRACT_ADDRESS;

  if (!contractAddress) {
    console.error("❌ CONTRACT_ADDRESS not found in .env.contract");
    process.exit(1);
  }

  console.log("📋 Testing Type 3: Hello World");
  console.log("Contract Address:", contractAddress);

  const SubmissionEvaluator = await hre.ethers.getContractFactory("SubmissionEvaluator");
  const contract = SubmissionEvaluator.attach(contractAddress);

  const [signer] = await hre.ethers.getSigners();
  console.log("Requester Address:", signer.address);

  // Test data
  const message = "Hello ROFL! Please respond with your App ID";

  console.log("\n1️⃣  Sending hello request...");
  console.log(`   Message: "${message}"`);

  const requestTx = await contract.helloRequest(message);
  const requestReceipt = await requestTx.wait();

  // Find the HelloRequestReceived event
  const event = requestReceipt.logs.find(
    log => log.fragment && log.fragment.name === "HelloRequestReceived"
  );

  const requestId = event.args.id;
  console.log("✅ Hello request created with ID:", requestId.toString());
  console.log("📡 Event emitted: HelloRequestReceived");
  console.log("   - This event should be caught by the ROFL agent");
  console.log("   - The ROFL agent will:");
  console.log("     1. Detect the hello request");
  console.log("     2. Call helloResponse() with its ROFL App ID");

  // Verify the hello request
  console.log("\n2️⃣  Checking hello request status...");
  const helloReq = await contract.getHelloRequest(requestId);

  console.log("Hello Request Details:");
  console.log("  - Submitter:", helloReq.submitter);
  console.log("  - Message:", helloReq.message);
  console.log("  - Responded:", helloReq.responded, "(should be false until ROFL responds)");

  console.log("\n✅ Type 3 (Hello World) test completed!");
  console.log("\n⏳ Waiting for ROFL agent to respond...");
  console.log("   Monitor the contract events to see when the ROFL agent responds.");
  console.log("   Event to watch: HelloResponseReceived");
  console.log("   This event will contain the ROFL App ID!");
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });
