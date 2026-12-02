const path = require("path");
process.chdir(path.resolve(__dirname, ".."));

if (!process.env.LOCALAPPDATA || process.env.LOCALAPPDATA.includes(" ")) {
  const localCache = path.resolve(__dirname, "../.cache");
  process.env.LOCALAPPDATA = localCache;
  process.env.APPDATA = localCache;
}

const hre = require("hardhat");

async function main() {
  console.log("==================================================================");
  console.log("   Measuring getCertificate() Verification Latency over 20 Calls  ");
  console.log("==================================================================\n");

  const [deployer] = await hre.ethers.getSigners();
  const Registry = await hre.ethers.getContractFactory("CertificateRegistry");
  const registry = await Registry.deploy();
  await registry.deploymentTransaction().wait();

  // Issue a sample certificate first
  const certId = "CERT-2026-D87BCC44";
  const certHash = hre.ethers.keccak256(hre.ethers.toUtf8Bytes("Alex Mercer"));
  await (await registry.issueCertificate(
    certId,
    "Alex Mercer",
    "B.Tech Computer Science and Engineering",
    certHash,
    "QmXoypizjW3WknFiJnKLwHCnL72vedxjQkDDP1mXWo6uco",
    0
  )).wait();

  // Benchmark getCertificate over 20 calls
  const latenciesMs = [];
  const N = 20;

  for (let i = 1; i <= N; i++) {
    const start = performance.now();
    const cert = await registry.getCertificate(certId);
    const duration = performance.now() - start;
    latenciesMs.push(duration);
    console.log(`Call ${String(i).padStart(2)}: ${duration.toFixed(3)} ms | Status: ${cert.status.toString()}`);
  }

  const sum = latenciesMs.reduce((a, b) => a + b, 0);
  const mean = sum / N;
  const variance = latenciesMs.reduce((a, b) => a + Math.pow(b - mean, 2), 0) / N;
  const std = Math.sqrt(variance);
  const min = Math.min(...latenciesMs);
  const max = Math.max(...latenciesMs);

  console.log("\n==================================================================");
  console.log("                      LATENCY BENCHMARK STATS                     ");
  console.log("==================================================================");
  console.log(`Iterations        : ${N}`);
  console.log(`Mean Latency      : ${mean.toFixed(3)} ms (${(mean / 1000).toFixed(4)} s)`);
  console.log(`Std Deviation     : ${std.toFixed(3)} ms`);
  console.log(`Min Latency       : ${min.toFixed(3)} ms`);
  console.log(`Max Latency       : ${max.toFixed(3)} ms`);
  console.log("Gas Consumed      : 0 gas (Pure read-only eth_call / view)");
  console.log("==================================================================\n");
}

main().catch(console.error);

