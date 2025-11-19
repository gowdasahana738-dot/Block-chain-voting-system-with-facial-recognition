// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract VoteContract {
    struct Candidate {
        uint id;
        string name;
        uint voteCount;
    }

    mapping(uint => Candidate) public candidates;
    mapping(address => bool) public hasVoted;
    uint public candidatesCount;

    event VotedEvent(uint indexed candidateId);

    constructor() {
        // optionally add default candidates
    }

    function addCandidate(string memory _name) public {
        candidatesCount++;
        candidates[candidatesCount] = Candidate(candidatesCount, _name, 0);
    }

    function vote(uint _candidateId) public {
        require(!hasVoted[msg.sender], "Already voted");
        require(_candidateId > 0 && _candidateId <= candidatesCount, "Invalid candidate");

        candidates[_candidateId].voteCount++;
        hasVoted[msg.sender] = true;

        emit VotedEvent(_candidateId);
    }

    // ✅ New function to vote using candidate name + ETH
    function voteForCandidate(string memory _name) public payable {
        require(!hasVoted[msg.sender], "Already voted");
        require(msg.value == 1 ether, "You must send exactly 1 ETH to vote");

        uint candidateId = 0;
        for (uint i = 1; i <= candidatesCount; i++) {
            if (keccak256(abi.encodePacked(candidates[i].name)) == keccak256(abi.encodePacked(_name))) {
                candidateId = i;
                break;
            }
        }

        require(candidateId > 0, "Candidate not found");

        candidates[candidateId].voteCount++;
        hasVoted[msg.sender] = true;

        emit VotedEvent(candidateId);
    }

    function getVoteCount(uint _candidateId) public view returns (uint) {
        require(_candidateId > 0 && _candidateId <= candidatesCount, "Invalid candidate");
        return candidates[_candidateId].voteCount;
    }

    function getCandidate(uint _id) public view returns (uint, string memory, uint) {
        Candidate memory c = candidates[_id];
        return (c.id, c.name, c.voteCount);
    }

    function totalCandidates() public view returns (uint) {
        return candidatesCount;
    }
}
    