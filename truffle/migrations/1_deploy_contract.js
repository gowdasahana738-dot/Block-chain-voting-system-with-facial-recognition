const VoteContract = artifacts.require("VoteContract");

module.exports = async function (deployer) {
  await deployer.deploy(VoteContract);
  const instance = await VoteContract.deployed();

  // ✅ Add initial candidates
  await instance.addCandidate("Ramdas");
  await instance.addCandidate("Ram");
  await instance.addCandidate("Raj");


  console.log("✅ Candidates added successfully.");
};
