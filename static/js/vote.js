async function voteFor(candidateName) {
    if (typeof window.ethereum === 'undefined') {
        alert("🦊 MetaMask is not installed. Please install MetaMask to vote.");
        return;
    }

    try {
        // Connect to MetaMask
        const provider = new ethers.providers.Web3Provider(window.ethereum);
        await provider.send("eth_requestAccounts", []);
        const signer = provider.getSigner();

        // Connect to the Voting contract
        const contract = new ethers.Contract(contractAddress, contractABI, signer);

        // Call voteForCandidate with 1 ETH
        const tx = await contract.voteForCandidate(candidateName, {
            value: ethers.utils.parseEther("1.0")
        });

        // Wait for confirmation
        await tx.wait();
        alert("✅ Vote successful! 1 ETH sent to the contract.");
        window.location.reload();  // Or redirect if needed

    } catch (error) {
        console.error("❌ Transaction error:", error);
        alert("❌ Error: " + (error?.data?.message || error.message));
    }
}