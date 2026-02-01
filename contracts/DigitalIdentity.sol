// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract DigitalIdentity {
    struct Identity {
        address user;
        string fullName;
        string email;
        string phone;
        uint256 dob; // Unix timestamp
        string nationality;
        bool isVerified;
        uint256 registeredAt;
        uint256 verifiedAt;
        address verifiedBy; // Validator who verified
    }

    mapping(address => Identity) public identities;
    mapping(address => bool) public authorizedVerifiers;
    address public admin;

    event IdentityRegistered(address indexed user, string fullName);
    event IdentityVerified(address indexed user, address indexed verifier);

    modifier onlyAdmin() {
        require(msg.sender == admin, "Only admin can perform this action");
        _;
    }

    modifier onlyAuthorizedVerifier() {
        require(authorizedVerifiers[msg.sender] || msg.sender == admin, "Not authorized to verify");
        _;
    }

    modifier identityExists(address user) {
        require(identities[user].user != address(0), "Identity not registered");
        _;
    }

    constructor() {
        admin = msg.sender;
    }

    function addAuthorizedVerifier(address verifier) external onlyAdmin {
        authorizedVerifiers[verifier] = true;
    }

    function removeAuthorizedVerifier(address verifier) external onlyAdmin {
        authorizedVerifiers[verifier] = false;
    }

    function registerIdentity(
        string memory fullName,
        string memory email,
        string memory phone,
        uint256 dob,
        string memory nationality
    ) external {
        require(identities[msg.sender].user == address(0), "Identity already registered");

        identities[msg.sender] = Identity({
            user: msg.sender,
            fullName: fullName,
            email: email,
            phone: phone,
            dob: dob,
            nationality: nationality,
            isVerified: false,
            registeredAt: block.timestamp,
            verifiedAt: 0,
            verifiedBy: address(0)
        });

        emit IdentityRegistered(msg.sender, fullName);
    }

    function verifyIdentity(address user) external onlyAuthorizedVerifier identityExists(user) {
        identities[user].isVerified = true;
        identities[user].verifiedAt = block.timestamp;
        identities[user].verifiedBy = msg.sender;

        emit IdentityVerified(user, msg.sender);
    }

    function updateIdentity(
        string memory fullName,
        string memory email,
        string memory phone,
        uint256 dob,
        string memory nationality
    ) external identityExists(msg.sender) {
        require(!identities[msg.sender].isVerified, "Cannot update verified identity");

        Identity storage id = identities[msg.sender];
        id.fullName = fullName;
        id.email = email;
        id.phone = phone;
        id.dob = dob;
        id.nationality = nationality;
    }

    function getIdentity(address user) external view returns (
        address userAddr,
        string memory fullName,
        string memory email,
        string memory phone,
        uint256 dob,
        string memory nationality,
        bool isVerified,
        uint256 registeredAt,
        uint256 verifiedAt,
        address verifiedBy
    ) {
        Identity memory id = identities[user];
        return (
            id.user,
            id.fullName,
            id.email,
            id.phone,
            id.dob,
            id.nationality,
            id.isVerified,
            id.registeredAt,
            id.verifiedAt,
            id.verifiedBy
        );
    }
}