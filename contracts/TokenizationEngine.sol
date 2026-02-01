// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import "@openzeppelin/contracts/token/ERC721/ERC721.sol";
import "@openzeppelin/contracts/access/Ownable.sol";
import "./AssetRegistry.sol";

contract TokenizationEngine is ERC721, Ownable {
    AssetRegistry public assetRegistry;
    mapping(uint256 => uint256) public tokenToAsset; // tokenId to assetId
    mapping(uint256 => uint256) public assetToToken; // assetId to tokenId

    uint256 public tokenCount;

    event AssetTokenized(uint256 indexed assetId, uint256 indexed tokenId);

    constructor(address _assetRegistry) ERC721("AssetToken", "ATK") {
        assetRegistry = AssetRegistry(_assetRegistry);
        _transferOwnership(msg.sender);
    }

    function tokenizeAsset(uint256 assetId) external onlyOwner {
        require(assetRegistry.getAsset(assetId).isRegistered, "Asset not registered");
        require(assetToToken[assetId] == 0, "Asset already tokenized");

        tokenCount++;
        _mint(assetRegistry.getAsset(assetId).owner, tokenCount);
        tokenToAsset[tokenCount] = assetId;
        assetToToken[assetId] = tokenCount;

        emit AssetTokenized(assetId, tokenCount);
    }

    function transferAsset(uint256 tokenId, address to, bytes32 txHash) external {
        require(ownerOf(tokenId) == msg.sender, "Not the owner");
        uint256 assetId = tokenToAsset[tokenId];
        assetRegistry.transferAsset(assetId, to, txHash);
        _transfer(msg.sender, to, tokenId);
    }

    function getAssetId(uint256 tokenId) external view returns (uint256) {
        return tokenToAsset[tokenId];
    }

    function getTokenId(uint256 assetId) external view returns (uint256) {
        return assetToToken[assetId];
    }
}