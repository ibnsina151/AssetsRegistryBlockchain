// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import "./AssetRegistry.sol";

contract EscrowManager {
    enum EscrowStatus { Pending, Funded, Completed, Disputed }

    struct Escrow {
        uint256 assetId;
        address buyer;
        address seller;
        uint256 amount;
        EscrowStatus status;
        uint256 createdAt;
    }

    AssetRegistry public assetRegistry;
    mapping(uint256 => Escrow) public escrows;
    uint256 public escrowCount;

    address public admin;

    event EscrowCreated(uint256 indexed escrowId, uint256 indexed assetId, address buyer, address seller, uint256 amount);
    event EscrowFunded(uint256 indexed escrowId);
    event EscrowCompleted(uint256 indexed escrowId);
    event EscrowDisputed(uint256 indexed escrowId);

    modifier onlyAdmin() {
        require(msg.sender == admin, "Only admin can perform this action");
        _;
    }

    modifier onlyBuyer(uint256 escrowId) {
        require(escrows[escrowId].buyer == msg.sender, "Not the buyer");
        _;
    }

    modifier onlySeller(uint256 escrowId) {
        require(escrows[escrowId].seller == msg.sender, "Not the seller");
        _;
    }

    modifier escrowExists(uint256 escrowId) {
        require(escrows[escrowId].assetId != 0, "Escrow does not exist");
        _;
    }

    constructor(address _assetRegistry) {
        assetRegistry = AssetRegistry(_assetRegistry);
        admin = msg.sender;
    }

    function createEscrow(uint256 assetId, address buyer, uint256 amount) external returns (uint256) {
        require(assetRegistry.getAsset(assetId).isRegistered, "Asset not registered");
        require(assetRegistry.getAsset(assetId).owner == msg.sender, "Not the asset owner");

        escrowCount++;
        escrows[escrowCount] = Escrow({
            assetId: assetId,
            buyer: buyer,
            seller: msg.sender,
            amount: amount,
            status: EscrowStatus.Pending,
            createdAt: block.timestamp
        });

        emit EscrowCreated(escrowCount, assetId, buyer, msg.sender, amount);
        return escrowCount;
    }

    function fundEscrow(uint256 escrowId) external payable escrowExists(escrowId) onlyBuyer(escrowId) {
        require(escrows[escrowId].status == EscrowStatus.Pending, "Escrow not pending");
        require(msg.value == escrows[escrowId].amount, "Incorrect amount");

        escrows[escrowId].status = EscrowStatus.Funded;
        emit EscrowFunded(escrowId);
    }

    function completeEscrow(uint256 escrowId, bytes32 txHash) external escrowExists(escrowId) onlySeller(escrowId) {
        require(escrows[escrowId].status == EscrowStatus.Funded, "Escrow not funded");

        escrows[escrowId].status = EscrowStatus.Completed;
        assetRegistry.transferAsset(escrows[escrowId].assetId, escrows[escrowId].buyer, txHash);

        // Transfer funds to seller
        payable(escrows[escrowId].seller).transfer(escrows[escrowId].amount);

        emit EscrowCompleted(escrowId);
    }

    function disputeEscrow(uint256 escrowId) external escrowExists(escrowId) onlyAdmin {
        escrows[escrowId].status = EscrowStatus.Disputed;
        // Refund buyer
        payable(escrows[escrowId].buyer).transfer(escrows[escrowId].amount);
        emit EscrowDisputed(escrowId);
    }

    function getEscrow(uint256 escrowId) external view returns (Escrow memory) {
        return escrows[escrowId];
    }
}