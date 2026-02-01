// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract AssetRegistry {
    struct OwnershipRecord {
        address owner;
        uint256 timestamp;
        bytes32 transactionHash;
    }

    struct ValidatorSignature {
        address validator;
        bytes signature;
    }

    struct TransactionRecord {
        bytes32 transactionHash;
        address from;
        address to;
        uint256 assetId;
        uint256 timestamp;
        ValidatorSignature[] signatures;
    }

    struct Asset {
        uint256 id;
        address currentOwner;
        string assetType;
        string description;
        string identifier;
        bool isRegistered;
        OwnershipRecord[] ownershipHistory;
    }

    mapping(uint256 => Asset) public assets;
    mapping(bytes32 => TransactionRecord) public transactions;
    mapping(address => bool) public authorizedRegistrars;
    uint256 public assetCount;
    bytes32[] public transactionHashes;

    address public admin;

    event AssetRegistered(uint256 indexed assetId, address indexed owner, string identifier);
    event AssetTransferred(uint256 indexed assetId, address indexed from, address indexed to, bytes32 transactionHash);
    event TransactionRecorded(bytes32 indexed transactionHash);

    modifier onlyAdmin() {
        require(msg.sender == admin, "Only admin can perform this action");
        _;
    }

    modifier onlyAuthorized() {
        require(authorizedRegistrars[msg.sender] || msg.sender == admin, "Not authorized");
        _;
    }

    modifier onlyOwner(uint256 assetId) {
        require(assets[assetId].owner == msg.sender, "Not the owner");
        _;
    }

    constructor() {
        admin = msg.sender;
    }

    function addAuthorizedRegistrar(address registrar) external onlyAdmin {
        authorizedRegistrars[registrar] = true;
    }

    function removeAuthorizedRegistrar(address registrar) external onlyAdmin {
        authorizedRegistrars[registrar] = false;
    }

    function registerAsset(
        address owner,
        string memory assetType,
        string memory description,
        string memory identifier
    ) external onlyAuthorized returns (uint256) {
        assetCount++;
        Asset storage newAsset = assets[assetCount];
        newAsset.id = assetCount;
        newAsset.currentOwner = owner;
        newAsset.assetType = assetType;
        newAsset.description = description;
        newAsset.identifier = identifier;
        newAsset.isRegistered = true;

        // Record initial ownership
        newAsset.ownershipHistory.push(OwnershipRecord({
            owner: owner,
            timestamp: block.timestamp,
            transactionHash: keccak256(abi.encodePacked("registration", assetCount, owner, block.timestamp))
        }));

        emit AssetRegistered(assetCount, owner, identifier);
        return assetCount;
    }

    function recordTransaction(
        bytes32 txHash,
        uint256 assetId,
        address from,
        address to,
        address[] memory validators,
        bytes[] memory signatures
    ) external onlyAuthorized {
        require(transactions[txHash].transactionHash == 0, "Transaction already recorded");

        TransactionRecord storage txRecord = transactions[txHash];
        txRecord.transactionHash = txHash;
        txRecord.from = from;
        txRecord.to = to;
        txRecord.assetId = assetId;
        txRecord.timestamp = block.timestamp;

        for (uint i = 0; i < validators.length; i++) {
            txRecord.signatures.push(ValidatorSignature({
                validator: validators[i],
                signature: signatures[i]
            }));
        }

        transactionHashes.push(txHash);
        emit TransactionRecorded(txHash);
    }

    function transferAsset(uint256 assetId, address to, bytes32 txHash) external onlyOwner(assetId) {
        address from = assets[assetId].currentOwner;
        assets[assetId].currentOwner = to;

        // Record ownership change
        assets[assetId].ownershipHistory.push(OwnershipRecord({
            owner: to,
            timestamp: block.timestamp,
            transactionHash: txHash
        }));

        emit AssetTransferred(assetId, from, to, txHash);
    }

    function getAsset(uint256 assetId) external view returns (
        uint256 id,
        address currentOwner,
        string memory assetType,
        string memory description,
        string memory identifier,
        bool isRegistered,
        uint256 historyLength
    ) {
        Asset storage asset = assets[assetId];
        return (
            asset.id,
            asset.currentOwner,
            asset.assetType,
            asset.description,
            asset.identifier,
            asset.isRegistered,
            asset.ownershipHistory.length
        );
    }

    function getOwnershipHistory(uint256 assetId, uint256 index) external view returns (address owner, uint256 timestamp, bytes32 txHash) {
        OwnershipRecord memory record = assets[assetId].ownershipHistory[index];
        return (record.owner, record.timestamp, record.transactionHash);
    }

    function getTransaction(bytes32 txHash) external view returns (
        bytes32 hash,
        address from,
        address to,
        uint256 assetId,
        uint256 timestamp,
        uint256 signatureCount
    ) {
        TransactionRecord storage tx = transactions[txHash];
        return (
            tx.transactionHash,
            tx.from,
            tx.to,
            tx.assetId,
            tx.timestamp,
            tx.signatures.length
        );
    }

    function getTransactionSignature(bytes32 txHash, uint256 index) external view returns (address validator, bytes memory signature) {
        ValidatorSignature memory sig = transactions[txHash].signatures[index];
        return (sig.validator, sig.signature);
    }
}