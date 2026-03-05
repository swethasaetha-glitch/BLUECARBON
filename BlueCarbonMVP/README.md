# Carbon Credit Platform 🌳

A blockchain-based platform for carbon credit verification and trading using AI-powered tree detection.

## Features

- 🌲 **AI Tree Detection**: Uses YOLOv8 for automated tree counting from uploaded images
- ⛓️ **Blockchain Integration**: Secure carbon credit minting and tracking
- 👨‍🌾 **Farmer Portal**: Easy image upload and wallet management
- 🏛️ **NGO Portal**: Review and approve submissions
- 💰 **Token System**: ERC-1155 compatible carbon credit tokens
- 📊 **Transaction History**: Complete audit trail of all transactions

## Quick Start

### Option 1: Auto Setup (Recommended)
```bash
python start_platform.py
```

### Option 2: Manual Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Run the platform
python app.py
```

## Usage

1. **Access the Platform**: Open http://localhost:5000 in your browser
2. **Farmer Portal**: 
   - Upload tree images
   - View wallet balance and transaction history
3. **NGO Portal**: 
   - Review submitted images
   - Approve and mint carbon credits
   - View blockchain status

## API Endpoints

- `POST /analyze` - Analyze uploaded tree images
- `GET /submissions` - Get all submissions for review
- `POST /approve` - Approve submission and mint credits
- `GET /balance/<address>` - Get wallet balance
- `GET /transactions/<address>` - Get transaction history
- `GET /blockchain` - View full blockchain
- `GET /blockchain/status` - Blockchain statistics

## File Structure

```
carbon-credit-platform/
├── app.py              # Main Flask application
├── blockchain.py       # Blockchain implementation
├── index.html          # Frontend HTML
├── style.css           # Frontend CSS
├── app.js              # Frontend JavaScript
├── start_platform.py   # Startup script
├── requirements.txt    # Python dependencies
├── uploads/            # Uploaded images
└── proofs/             # Verification proofs
```

## Technology Stack

- **Backend**: Python Flask, PyTorch, Ultralytics YOLO
- **Frontend**: Vanilla HTML/CSS/JavaScript
- **Blockchain**: Custom proof-of-work implementation
- **AI**: YOLOv8 for object detection

## Development

The platform runs in development mode by default with hot-reloading enabled. Check the console for detailed logs and blockchain status.

## Security Notes

- File uploads are validated for type and size
- Secure filename handling prevents directory traversal
- CORS is configured for local development
- Input validation on all API endpoints

## License

This project is for educational and demonstration purposes.
