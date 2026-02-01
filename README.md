# Asset Blockchain System

This Django project implements a basic blockchain system for tracking ownership and transaction history of physical assets like Land, House, Vehicles (Cars, Trucks, Motorcycles), Boats, and Aircraft.

## Features

- **Core Blockchain**: Block structure with header (index, prev_hash, merkle_root, timestamp, nonce) and payload (transactions).
- **Hybrid Consensus (POA + Stake)**: Validators with types (Government, Licensed Professional, Community, Property Owner) and stake amounts. Blocks require minimum 3 signatures from at least 2 different validator types.
- **Encryption & Signing**: Transactions and blocks are signed using RSA keys.
- **P2P Network**: Simple socket-based peer-to-peer communication for broadcasting blocks and transactions.
- **Asset Management**: Government validators register initial assets; authorities transfer assets via signed transactions.

## Setup

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Run migrations:
   ```
   python manage.py migrate
   ```

3. Initialize blockchain:
   ```
   python manage.py init_blockchain
   ```

4. Create authorities:
   ```
   python manage.py create_authority admin government --stake 1000
   python manage.py create_authority alice licensed_professional --stake 500
   python manage.py create_authority bob community --stake 200
   ```

5. Load demo data (optional):
   ```
   python manage.py shell -c "
   from blockchain.models import Asset
   from django.contrib.auth.models import User

   # Create demo users
   jon, _ = User.objects.get_or_create(username='jon', defaults={'first_name': 'Jon', 'last_name': 'Doe'})
   sim, _ = User.objects.get_or_create(username='sim', defaults={'first_name': 'Sim', 'last_name': 'Smith'})
   jeff, _ = User.objects.get_or_create(username='jeff', defaults={'first_name': 'Jeff', 'last_name': 'Johnson'})
   anna, _ = User.objects.get_or_create(username='anna', defaults={'first_name': 'Anna', 'last_name': 'Williams'})

   # Create demo assets
   Asset.objects.get_or_create(identifier='VIN123456789', defaults={'asset_type': 'car', 'description': 'Red Toyota Camry 2020', 'current_owner': jon})
   Asset.objects.get_or_create(identifier='VIN987654321', defaults={'asset_type': 'car', 'description': 'Blue Honda Civic 2019', 'current_owner': sim})
   Asset.objects.get_or_create(identifier='ADDR123MAIN', defaults={'asset_type': 'house', 'description': '3BR House in Downtown', 'current_owner': jeff})
   Asset.objects.get_or_create(identifier='ADDR456OAK', defaults={'asset_type': 'house', 'description': '2BR Apartment on Oak Street', 'current_owner': anna})
   "
   ```
   - Demo users: jon, sim, jeff, anna (passwords not set; use admin interface to set if needed)

5. Run server:
   ```
   python manage.py runserver
   ```

6. Access at http://localhost:8000/
   - Dashboard: http://localhost:8000/ (main interface with system overview)
   - Web UI: http://localhost:8000/assets/
   - API Docs: http://localhost:8000/swagger/

## Testing

Run tests with coverage:
```
pytest --cov
```

This will execute unit tests for all APIs and generate coverage reports.

## Services Layer

The project is structured with a services layer for modularity:

- **Blockchain App**: Core blockchain logic, assets, transactions, blocks.
- **Validator Node**: Handles block validation and consensus checking.
- **Identity Server**: Manages user identity verification.
- **Document Service**: Stores document metadata (no actual files).
- **API Gateway**: Provides gateway status and routing.

## Smart Contracts

The project includes Solidity smart contracts for Ethereum integration with on-chain storage architecture:

- **AssetRegistry.sol**: Registers assets and stores ownership records, transaction hashes, asset identifiers, and validator signatures.
- **EscrowManager.sol**: Handles escrow for secure asset transactions.
- **TokenizationEngine.sol**: Tokenizes assets as ERC-721 NFTs.
- **DigitalIdentity.sol**: Manages user digital identities with basic information and verification.

### On-Chain Data Storage
- **Ownership Records**: Current owner, timestamp, transaction hash per asset.
- **Transaction Hashes**: Stored with from/to addresses, asset ID, timestamp, and validator signatures.
- **Asset Identifiers**: Unique identifiers for each asset.
- **Validator Signatures**: Cryptographic signatures for transactions.
- **Digital Identities**: User profiles with personal info, verification status by authorized verifiers.

### Digital Identity Structure
- **Basic Info**: Full name, email, phone, date of birth, nationality.
- **Verification**: Authorized verifiers can verify identities.
- **Mock Data**: Uses self-reported information; no biometrics or third-party dependencies.
- **Update**: Unverified identities can be updated.

To deploy, use tools like Hardhat or Truffle. Install OpenZeppelin contracts for TokenizationEngine.

### Deployment Order
1. Deploy AssetRegistry.
2. Deploy DigitalIdentity.
3. Deploy EscrowManager with AssetRegistry address.
4. Deploy TokenizationEngine with AssetRegistry address.

## Usage

- Login with created users (password: password)
- Create assets
- Transfer assets (only authorities can transfer)
- Authorities can create blocks to confirm transactions
- View blockchain blocks

## Block Structure

### Block Header
- `index`: Block number (int)
- `previous_hash`: Hash of previous block (64 char hex)
- `merkle_root`: Merkle root of transaction hashes (64 char hex)
- `timestamp`: Block creation time
- `nonce`: Nonce for PoA (default 0)

### Block Payload
- `transactions`: List of transaction objects

### Transaction Structure
- `asset_id`: ID of the asset being transferred
- `previous_owner_id`: ID of current owner
- `new_owner_id`: ID of new owner
- `timestamp`: Transaction time
- `signature`: Digital signature by previous owner
- `tx_hash`: Hash of transaction data (asset_id + owners + timestamp)

## Consensus Rules

- **Block Confirmation**: Requires at least 3 validator signatures from at least 2 different validator types.
- **Asset Registration**: Only Government validators can register initial assets.
- **Validator Types**: Government Entities, Licensed Professionals, Community Validators, Property Owners.
- **Hybrid POA + Stake**: Validators have stake amounts (for future weighting or selection).

## Models

- Asset: Represents physical assets
- Transaction: Ownership transfers with signing
- Block: Blockchain blocks with header, payload, and signatures
- Authority: Validators with type, stake, and RSA keys
- BlockSignature: Signatures on blocks by authorities

## Security Notes

- Private keys are stored in DB for demo; in production, use secure storage.
- P2P is basic; enhance for real network.