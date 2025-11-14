import hre from "hardhat";
import dotenv from "dotenv";

dotenv.config({ path: ".env.contract" });

async function main() {
  const contractAddress = process.env.CONTRACT_ADDRESS;

  if (!contractAddress) {
    console.error("❌ CONTRACT_ADDRESS not found in .env.contract");
    process.exit(1);
  }

  console.log("📋 Testing Type 1: Open Submission");
  console.log("Contract Address:", contractAddress);

  const SubmissionEvaluator = await hre.ethers.getContractFactory("SubmissionEvaluator");
  const contract = SubmissionEvaluator.attach(contractAddress);

  const [signer] = await hre.ethers.getSigners();
  console.log("Submitter Address:", signer.address);

  // Test data
  const city = "London";
  const a = 10;
  const b = 20;

  console.log("\n1️⃣  Submitting open submission...");
  console.log(`   City: ${city}, a: ${a}, b: ${b}`);

  const submitTx = await contract.openSubmission(city, a, b);
  const submitReceipt = await submitTx.wait();

  // Find the OpenSubmissionReceived event
  const event = submitReceipt.logs.find(
    log => log.fragment && log.fragment.name === "OpenSubmissionReceived"
  );

  const submissionId = event.args.id;
  console.log("✅ Submission created with ID:", submissionId.toString());

  // Calculate score manually (simulating what would be done off-chain)
  // For demo: score = a + b (simple calculation)
  const score = a + b;

  console.log("\n2️⃣  Recording result manually...");
  console.log(`   Score: ${score}`);

  const recordTx = await contract.recordOpenResult(submissionId, score);
  await recordTx.wait();

  console.log("✅ Result recorded successfully");

  // Verify the submission
  console.log("\n3️⃣  Verifying submission...");
  const submission = await contract.getSubmission(submissionId);

  console.log("Submission Details:");
  console.log("  - Submitter:", submission.submitter);
  console.log("  - City:", submission.city);
  console.log("  - a:", submission.a.toString());
  console.log("  - b:", submission.b.toString());
  console.log("  - Type:", submission.trx_type);
  console.log("  - Processed:", submission.processed);
  console.log("  - Score:", submission.score.toString());

  console.log("\n✅ Type 1 (Open Submission) test completed successfully!");
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });
