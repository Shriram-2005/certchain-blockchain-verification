const path = require("path");
process.chdir(path.resolve(__dirname, ".."));

if (!process.env.LOCALAPPDATA || process.env.LOCALAPPDATA.includes(" ")) {
  const localCache = path.resolve(__dirname, "../.cache");
  process.env.LOCALAPPDATA = localCache;
  process.env.APPDATA = localCache;
}

const hre = require("hardhat");

async function main() {
  const [deployer] = await hre.ethers.getSigners();
  const Registry = await hre.ethers.getContractFactory("CertificateRegistry");
  const registry = await Registry.deploy();
  await registry.deploymentTransaction().wait();

  const dummyHash = hre.ethers.keccak256(hre.ethers.toUtf8Bytes("test"));

  // 1. Short Inputs (identical to Next.js web-form)
  const txShort = await registry.issueCertificate(
    "CERT-2026-D87BCC44",
    "Alex Mercer",
    "B.Tech Computer Science and Engineering",
    dummyHash,
    "CERT-2026-D87BCC44", // web form passes certId as ipfsCID
    0
  );
  const receiptShort = await txShort.wait();

  // 2. Medium Inputs (with real 46-char IPFS CID)
  const txMedium = await registry.issueCertificate(
    "CERT-2026-D87BCC45",
    "Alex Mercer",
    "B.Tech Computer Science and Engineering",
    dummyHash,
    "QmXoypizjW3WknFiJnKLwHCnL72vedxjQkDDP1mXWo6uco",
    0
  );
  const receiptMedium = await txMedium.wait();

  // 3. Very Long Inputs (extended degrees, long names, long CIDs)
  const txLong = await registry.issueCertificate(
    "CERT-2026-D87BCC46-VERY-LONG-IDENTIFIER-EXTENDED-ACADEMIC-RECORD-2026",
    "Alexander Bartholomew Christopher Montgomery Mercer III",
    "Bachelor of Technology in Computer Science and Engineering with Specialization in Artificial Intelligence and Machine Learning",
    dummyHash,
    "bafybeic56t75w5q3b2uyd4z66p4b5s77p623i3i3kldnfx7jrqz7q3r7ry",
    0
  );
  const receiptLong = await txLong.wait();

  console.log("==================================================================");
  console.log("             GAS CONSUMPTION BY INPUT STRING LENGTH               ");
  console.log("==================================================================");
  console.log(`Short Inputs (Web Form)      : ${receiptShort.gasUsed.toString()} gas`);
  console.log(`Medium Inputs (Real CID)     : ${receiptMedium.gasUsed.toString()} gas`);
  console.log(`Long Inputs (Ext. Strings)   : ${receiptLong.gasUsed.toString()} gas`);
  console.log(`Difference (Long - Short)    : ${receiptLong.gasUsed - receiptShort.gasUsed} gas`);
  console.log("==================================================================");
}

main().catch(console.error);

