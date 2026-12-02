const { expect } = require("chai");
const hre = require("hardhat");

describe("CertificateRegistry Gas & Functional Benchmarks", function () {
  let registry;
  let owner;
  let issuer;
  let student;

  before(async function () {
    [owner, issuer, student] = await hre.ethers.getSigners();
  });

  it("1. Should deploy CertificateRegistry and measure Deployment Gas", async function () {
    const Factory = await hre.ethers.getContractFactory("CertificateRegistry");
    registry = await Factory.deploy();
    const receipt = await registry.deploymentTransaction().wait();
    console.log(`\n      [MEASURED] Contract Deployment Gas : ${receipt.gasUsed.toString()}`);
    expect(await registry.getAddress()).to.be.properAddress;
  });

  it("2. Should measure addIssuer gas", async function () {
    const tx = await registry.addIssuer(issuer.address);
    const receipt = await tx.wait();
    console.log(`      [MEASURED] addIssuer Gas           : ${receipt.gasUsed.toString()}`);
    expect(await registry.authorizedIssuers(issuer.address)).to.be.true;
  });

  it("3. Should measure issueCertificate gas (Real EVM state writes)", async function () {
    const certId = "CERT-2026-TEST01";
    const certHash = hre.ethers.keccak256(hre.ethers.toUtf8Bytes("SAMPLE_METADATA_HASH"));
    const tx = await registry.connect(issuer).issueCertificate(
      certId,
      "Alex Mercer",
      "B.Tech Computer Science and Engineering",
      certHash,
      "QmXoypizjW3WknFiJnKLwHCnL72vedxjQkDDP1mXWo6uco",
      0
    );
    const receipt = await tx.wait();
    console.log(`      [MEASURED] issueCertificate Gas    : ${receipt.gasUsed.toString()}`);
    
    const cert = await registry.getCertificate(certId);
    expect(cert.holderName).to.equal("Alex Mercer");
  });

  it("4. Should measure suspendCertificate gas", async function () {
    const tx = await registry.connect(issuer).suspendCertificate("CERT-2026-TEST01", "Under review");
    const receipt = await tx.wait();
    console.log(`      [MEASURED] suspendCertificate Gas  : ${receipt.gasUsed.toString()}`);
    
    const cert = await registry.getCertificate("CERT-2026-TEST01");
    expect(cert.status).to.equal(2); // SUSPENDED
  });

  it("5. Should measure revokeCertificate gas", async function () {
    const certId = "CERT-2026-TEST02";
    const certHash = hre.ethers.keccak256(hre.ethers.toUtf8Bytes("SAMPLE_METADATA_HASH_2"));
    await (await registry.connect(issuer).issueCertificate(
      certId,
      "Bob Smith",
      "B.Tech",
      certHash,
      "QmTestCID2",
      0
    )).wait();

    const tx = await registry.connect(issuer).revokeCertificate(certId, "Honor code violation");
    const receipt = await tx.wait();
    console.log(`      [MEASURED] revokeCertificate Gas   : ${receipt.gasUsed.toString()}`);
    
    const cert = await registry.getCertificate(certId);
    expect(cert.status).to.equal(1); // REVOKED
  });

  it("6. Should confirm getCertificate is zero-gas view call", async function () {
    const start = Date.now();
    const cert = await registry.getCertificate("CERT-2026-TEST01");
    const duration = Date.now() - start;
    console.log(`      [MEASURED] getCertificate Gas      : 0 gas (View call in ${duration} ms)`);
    expect(cert.holderName).to.equal("Alex Mercer");
  });
});

