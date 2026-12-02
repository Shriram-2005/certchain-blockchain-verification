const path = require("path");
process.chdir(path.resolve(__dirname, ".."));

// Prevent Windows permission hiccups in restricted environments
if (!process.env.LOCALAPPDATA || process.env.LOCALAPPDATA.includes(" ")) {
  const localCache = path.resolve(__dirname, "../.cache");
  process.env.LOCALAPPDATA = localCache;
  process.env.APPDATA = localCache;
}

const hre = require("hardhat");

async function main() {
  const networkName = hre.network.name;
  console.log("==================================================================");
  console.log(`  CertChain Gas & Latency Benchmark Runner [Network: ${networkName}]`);
  console.log("==================================================================\n");

  const [deployer, issuer] = await hre.ethers.getSigners();
  const activeIssuer = issuer || deployer;

  console.log(`Active Account   : ${deployer.address}`);
  if (issuer) console.log(`Issuer Account   : ${issuer.address}`);
  console.log("");

  // Inspect the transaction from your screenshot if on Sepolia or connected to provider
  const screenshotTxHash = "0xe726feb7f51df5722e0c4efb9d9ac0954a6661e69d50cf45faebe243d654ac35";
  try {
    const shotReceipt = await hre.ethers.provider.getTransactionReceipt(screenshotTxHash);
    if (shotReceipt) {
      console.log("------------------------------------------------------------------");
      console.log("  VERIFICATION OF SCREENSHOT TRANSACTION (from live network):");
      console.log(`  Tx Hash        : ${shotReceipt.hash}`);
      console.log(`  Block          : ${shotReceipt.blockNumber}`);
      console.log(`  From           : ${shotReceipt.from}`);
      console.log(`  To (Target)    : ${shotReceipt.to}`);
      console.log(`  Gas Used       : ${shotReceipt.gasUsed.toString()} units`);
      const price = shotReceipt.gasPrice || shotReceipt.effectiveGasPrice;
      if (price) console.log(`  Gas Price      : ${price.toString()} wei`);
      console.log("------------------------------------------------------------------\n");
    }
  } catch (e) {
    // Expected on local hardhat network where testnet txs are not in local block history
  }

  const results = [];

  async function trackTx(name, txPromise, typeDesc) {
    const start = Date.now();
    process.stdout.write(`Executing ${name}... `);
    const tx = await txPromise;
    const receipt = await tx.wait();
    const duration = ((Date.now() - start) / 1000).toFixed(2);
    const gasUsed = receipt.gasUsed;

    console.log(`DONE in ${duration}s | Gas Used: ${gasUsed.toString()}`);
    results.push({
      Function: name,
      GasUsed: gasUsed.toString(),
      LatencySec: `${duration} s`,
      TxHash: receipt.hash || tx.hash,
      Type: typeDesc,
    });
    return receipt;
  }

  // 1. Contract Deployment
  let registry;
  {
    const start = Date.now();
    process.stdout.write("Deploying CertificateRegistry... ");
    const RegistryFactory = await hre.ethers.getContractFactory("CertificateRegistry");
    registry = await RegistryFactory.deploy();
    const receipt = await registry.deploymentTransaction().wait();
    const duration = ((Date.now() - start) / 1000).toFixed(2);
    const contractAddress = await registry.getAddress();
    console.log(`DONE in ${duration}s | Contract at: ${contractAddress}`);
    console.log(`  -> Deployment Gas Used: ${receipt.gasUsed.toString()}`);
    results.push({
      Function: "Contract Deployment",
      GasUsed: receipt.gasUsed.toString(),
      LatencySec: `${duration} s`,
      TxHash: receipt.hash,
      Type: "Contract Creation",
    });
  }

  // 2. addIssuer
  const dummyIssuer = "0x70997970C51812dc3A010C7d01b50e0d17dc79C8";
  await trackTx(
    "addIssuer",
    registry.addIssuer(dummyIssuer),
    "Access Control"
  );

  // 3. issueCertificate
  const certId = `CERT-BENCH-${Date.now().toString().slice(-6)}`;
  const certHash = hre.ethers.keccak256(hre.ethers.toUtf8Bytes("BENCHMARK_SAMPLE_CREDENTIAL_DATA"));
  await trackTx(
    "issueCertificate",
    registry.connect(deployer).issueCertificate(
      certId,
      "Alex Mercer",
      "B.Tech Computer Science and Engineering",
      certHash,
      "QmXoypizjW3WknFiJnKLwHCnL72vedxjQkDDP1mXWo6uco",
      0
    ),
    "State Mutation (Issuance)"
  );

  // 4. suspendCertificate
  await trackTx(
    "suspendCertificate",
    registry.connect(deployer).suspendCertificate(certId, "Administrative review"),
    "State Mutation (Suspension)"
  );

  // 5. revokeCertificate
  const certId2 = `CERT-REVOKE-${Date.now().toString().slice(-6)}`;
  await (await registry.connect(deployer).issueCertificate(
    certId2,
    "Test Student",
    "B.Tech",
    certHash,
    "QmTestCID",
    0
  )).wait();

  await trackTx(
    "revokeCertificate",
    registry.connect(deployer).revokeCertificate(certId2, "Academic integrity violation"),
    "State Mutation (Revocation)"
  );

  // 6. getCertificate (View call)
  {
    const start = Date.now();
    process.stdout.write("Calling getCertificate (view call)... ");
    const cert = await registry.getCertificate(certId);
    const duration = ((Date.now() - start) / 1000).toFixed(2);
    console.log(`DONE in ${duration}s | Status: ${cert.status.toString()} | Gas Used: 0 (View / eth_call)`);
    results.push({
      Function: "getCertificate",
      GasUsed: "0",
      LatencySec: `${duration} s`,
      TxHash: "None (Off-chain read)",
      Type: "View (eth_call)",
    });
  }

  // Print Summary Table
  console.log("\n==================================================================");
  console.log("                   BENCHMARK SUMMARY RESULTS                     ");
  console.log("==================================================================");
  console.table(results.map(r => ({
    Function: r.Function,
    "Gas Used": Number(r.GasUsed).toLocaleString(),
    "Latency (s)": r.LatencySec,
    Type: r.Type,
    "Tx Hash": r.TxHash ? (r.TxHash.slice(0, 14) + "...") : "N/A"
  })));

  console.log("\nLaTeX Table III Snippet:\n");
  console.log("\\begin{tabular}{@{}lrrl@{}}");
  console.log("\\toprule");
  console.log("\\textbf{Function} & \\textbf{Gas Used} & \\textbf{Latency (s)} & \\textbf{Type} \\\\");
  console.log("\\midrule");
  for (const r of results) {
    const formattedGas = Number(r.GasUsed).toLocaleString();
    console.log(`${r.Function.padEnd(25)} & ${formattedGas.padStart(10)} & ${r.LatencySec.replace(" s", "").padStart(5)} & ${r.Type} \\\\`);
  }
  console.log("\\bottomrule");
  console.log("\\end{tabular}\n");
}

main().catch((err) => {
  console.error("Benchmark Error:", err);
  process.exit(1);
});
