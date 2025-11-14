import hre from "hardhat";
import dotenv from "dotenv";

dotenv.config({ path: ".env.contract" });

async function main() {
  const contractAddress = process.env.CONTRACT_ADDRESS;

  if (!contractAddress) {
    console.error("❌ CONTRACT_ADDRESS not found in .env.contract");
    process.exit(1);
  }

  console.log("📋 Testing Type 2: ROFL Submission");
  console.log("Contract Address:", contractAddress);

  const SubmissionEvaluator = await hre.ethers.getContractFactory("SubmissionEvaluator");
  const contract = SubmissionEvaluator.attach(contractAddress);

  const [signer] = await hre.ethers.getSigners();
  console.log("Submitter Address:", signer.address);

  // Test data
  const city = "Tokyo";
  const a = 15;
  const b = 25;

  console.log("\n1️⃣  Submitting ROFL submission...");
  console.log(`   City: ${city}, a: ${a}, b: ${b}`);

  const submitTx = await contract.roflSubmission(city, a, b);
  const submitReceipt = await submitTx.wait();

  // Find the RoflSubmissionRequested event
  const event = submitReceipt.logs.find(
    log => log.fragment && log.fragment.name === "RoflSubmissionRequested"
  );

  const submissionId = event.args.id;
  console.log("✅ ROFL Submission created with ID:", submissionId.toString());
  console.log("📡 Event emitted: RoflSubmissionRequested");
  console.log("   - This event should be caught by the ROFL agent");
  console.log("   - The ROFL agent will:");
  console.log("     1. Fetch weather data for", city);
  console.log("     2. Calculate score = temperature + (a + b)");
  console.log("     3. Call recordRoflResult() with the score");

  // Verify the submission (should not be processed yet)
  console.log("\n2️⃣  Checking submission status...");
  const submission = await contract.getSubmission(submissionId);

  console.log("Submission Details:");
  console.log("  - Submitter:", submission.submitter);
  console.log("  - City:", submission.city);
  console.log("  - a:", submission.a.toString());
  console.log("  - b:", submission.b.toString());
  console.log("  - Type:", submission.trx_type, "(should be 2)");
  console.log("  - Processed:", submission.processed, "(should be false until ROFL processes it)");

  console.log("\n✅ Type 2 (ROFL Submission) test completed!");
  console.log("\n⏳ Waiting for ROFL agent to process this submission...");
  console.log("   Monitor the contract events to see when the ROFL agent responds.");
  console.log("   Event to watch: RoflEvaluationReceived");
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });
