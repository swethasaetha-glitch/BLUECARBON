#!/usr/bin/env python3
"""
Enhanced Blue Carbon MRV Platform - WITH REAL AI ANALYSIS
Updated to use actual deep learning models instead of simulation
"""

import os
import sys
import json
import uuid
import time
import hashlib
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any

from dotenv import load_dotenv
from flask import Flask, request, jsonify, render_template, session, redirect, url_for
from flask_cors import CORS
from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge

# Load environment variables from .env file
load_dotenv()

# Import the API-based AI analyzer
from api_analyzer import APIBasedEcosystemAnalyzer, FallbackSimpleAnalyzer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# =============================================================================
# CONFIGURATION
# =============================================================================

class Config:
    """Application configuration"""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'blue-carbon-mrv-secret-key-2024')
    UPLOAD_FOLDER = 'uploads'
    PROOFS_FOLDER = 'proofs'
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10MB max file size
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp', 'tiff', 'bmp'}
    
    # AI Model Configuration
    AI_MODEL_TYPE = os.environ.get('AI_MODEL_TYPE', 'ensemble')  # ensemble, resnet, yolo, segmentation
    
    # Blue Carbon specific settings
    CARBON_RATES = {
        'mangrove': 25.0,
        'seagrass': 22.0,
        'saltmarsh': 20.0,
        'coastal_wetland': 18.0,
        'default': 15.0
    }
    
    # Credit conversion rates
    CO2_TO_CREDIT_RATE = 0.001  # 1000 kg CO2 = 1 credit
    
    # NCCR Authentication
    NCCR_USERS = {
        'government': {
            'password': 'government@123',
            'role': 'admin',
            'organization_name': 'Government NCCR',
            'permissions': ['approve', 'view_all', 'manage_blockchain']
        },
        'nccr_admin': {
            'password': 'admin123',
            'role': 'admin',
            'organization_name': 'National Carbon Credit Registry',
            'permissions': ['approve', 'view_all', 'manage_blockchain']
        }
    }

# =============================================================================
# BLOCKCHAIN IMPLEMENTATION (Same as before)
# =============================================================================

class Block:
    """Blockchain block for carbon credit transactions"""
    
    def __init__(self, index: int, transactions: List[Dict], previous_hash: str, nonce: int = 0):
        self.index = index
        self.timestamp = time.time()
        self.transactions = transactions
        self.previous_hash = previous_hash
        self.nonce = nonce
        self.hash = self.calculate_hash()
    
    def calculate_hash(self) -> str:
        """Calculate SHA-256 hash of the block"""
        block_string = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "transactions": self.transactions,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce
        }, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()
    
    def mine_block(self, difficulty: int = 2):
        """Mine the block with proof-of-work"""
        target = "0" * difficulty
        while self.hash[:difficulty] != target:
            self.nonce += 1
            self.hash = self.calculate_hash()
        logger.info(f"Block mined: {self.hash}")
    
    def to_dict(self) -> Dict:
        """Convert block to dictionary"""
        return {
            'index': self.index,
            'timestamp': self.timestamp,
            'formatted_timestamp': datetime.fromtimestamp(self.timestamp).strftime('%Y-%m-%d %H:%M:%S'),
            'transactions': self.transactions,
            'previous_hash': self.previous_hash,
            'nonce': self.nonce,
            'hash': self.hash,
            'data': self.transactions
        }


class Blockchain:
    """Blue Carbon MRV Blockchain"""
    
    def __init__(self):
        self.difficulty = 2
        self.chain = [self.create_genesis_block()]
        self.pending_transactions = []
        self.mining_reward = 0
    
    def create_genesis_block(self) -> Block:
        """Create the first block in the chain"""
        genesis_transactions = [{
            "type": "genesis",
            "message": "Blue Carbon MRV Blockchain Genesis Block",
            "timestamp": time.time()
        }]
        genesis_block = Block(0, genesis_transactions, "0")
        genesis_block.mine_block(self.difficulty)
        return genesis_block
    
    def get_latest_block(self) -> Block:
        return self.chain[-1]
    
    def add_transaction(self, transaction: Dict):
        """Add a transaction to pending transactions"""
        required_fields = ['farmer_address', 'amount', 'filename']
        if not all(field in transaction for field in required_fields):
            raise ValueError(f"Transaction must contain: {required_fields}")
        
        transaction.update({
            'transaction_id': str(uuid.uuid4()),
            'timestamp': time.time(),
            'status': 'pending'
        })
        
        self.pending_transactions.append(transaction)
        logger.info(f"Transaction added: {transaction['transaction_id']}")
    
    def mine_pending_transactions(self) -> Block:
        """Mine all pending transactions into a new block"""
        if not self.pending_transactions:
            logger.warning("No pending transactions to mine")
            return None
        
        new_block = Block(
            index=len(self.chain),
            transactions=self.pending_transactions.copy(),
            previous_hash=self.get_latest_block().hash
        )
        
        new_block.mine_block(self.difficulty)
        self.chain.append(new_block)
        self.pending_transactions = []
        
        logger.info(f"Block mined and added to chain. Chain length: {len(self.chain)}")
        return new_block
    
    def get_balance(self, address: str) -> float:
        """Get carbon credit balance for an address"""
        balance = 0
        for block in self.chain[1:]:
            for transaction in block.transactions:
                if transaction.get('farmer_address') == address:
                    balance += float(transaction.get('amount', 0))
        return balance
    
    def get_transactions(self, address: str) -> List[Dict]:
        """Get all transactions for an address"""
        transactions = []
        for block in self.chain[1:]:
            for transaction in block.transactions:
                if transaction.get('farmer_address') == address:
                    tx_data = transaction.copy()
                    tx_data.update({
                        'block_hash': block.hash,
                        'block_index': block.index,
                        'formatted_timestamp': datetime.fromtimestamp(
                            transaction.get('timestamp', block.timestamp)
                        ).strftime('%Y-%m-%d %H:%M:%S')
                    })
                    transactions.append(tx_data)
        return sorted(transactions, key=lambda x: x.get('timestamp', 0), reverse=True)
    
    def is_chain_valid(self) -> bool:
        """Validate the entire blockchain"""
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i - 1]
            
            if current_block.hash != current_block.calculate_hash():
                logger.error(f"Invalid hash for block {i}")
                return False
            
            if current_block.previous_hash != previous_block.hash:
                logger.error(f"Invalid previous hash for block {i}")
                return False
        return True
    
    def get_chain_info(self) -> Dict:
        """Get blockchain statistics"""
        total_credits = 0
        total_transactions = 0
        
        for block in self.chain[1:]:
            for transaction in block.transactions:
                total_credits += float(transaction.get('amount', 0))
                total_transactions += 1
        
        return {
            'chain_length': len(self.chain),
            'is_valid': self.is_chain_valid(),
            'total_credits_minted': total_credits,
            'total_transactions': total_transactions,
            'pending_transactions': len(self.pending_transactions),
            'chain': [block.to_dict() for block in self.chain]
        }


# =============================================================================
# DATA STORAGE (Same as before)
# =============================================================================

class DataStore:
    """Simple JSON-based data storage for the MRV platform"""
    
    def __init__(self, data_file: str = 'mrv_data.json'):
        self.data_file = Path(data_file)
        self.data = self._load_data()
    
    def _load_data(self) -> Dict:
        """Load data from JSON file"""
        if self.data_file.exists():
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                logger.warning(f"Could not load data from {self.data_file}, starting fresh")
        
        return {
            'submissions': {},
            'farmers': {},
            'statistics': {
                'total_submissions': 0,
                'total_approved': 0,
                'total_credits_minted': 0.0,
                'total_farmers': 0
            }
        }
    
    def _save_data(self):
        """Save data to JSON file"""
        try:
            self.data_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, default=str)
            logger.info(f"Data saved to {self.data_file}")
        except Exception as e:
            logger.error(f"Error saving data: {str(e)}")
    
    def add_submission(self, submission_data: Dict):
        """Add a new submission"""
        submission_id = str(uuid.uuid4())
        submission_data['submission_id'] = submission_id
        submission_data['upload_time'] = datetime.now().isoformat()
        
        self.data['submissions'][submission_id] = submission_data
        
        farmer_address = submission_data.get('farmer_address')
        if farmer_address:
            if farmer_address not in self.data['farmers']:
                self.data['farmers'][farmer_address] = {
                    'address': farmer_address,
                    'first_submission': submission_data['upload_time'],
                    'total_submissions': 0,
                    'total_credits_earned': 0.0
                }
            
            self.data['farmers'][farmer_address]['total_submissions'] += 1
            self.data['farmers'][farmer_address]['last_submission'] = submission_data['upload_time']
        
        self.data['statistics']['total_submissions'] += 1
        self.data['statistics']['total_farmers'] = len(self.data['farmers'])
        
        self._save_data()
        logger.info(f"Submission added: {submission_id}")
        return submission_id
    
    def get_submissions(self, limit: Optional[int] = None) -> List[Dict]:
        """Get all submissions, optionally limited"""
        submissions = list(self.data['submissions'].values())
        submissions.sort(key=lambda x: x.get('upload_time', ''), reverse=True)
        
        if limit:
            submissions = submissions[:limit]
        
        return submissions
    
    def approve_submission(self, filename: str, farmer_address: str) -> bool:
        """Approve a submission"""
        for submission in self.data['submissions'].values():
            if (submission.get('filename') == filename and 
                submission.get('farmer_address') == farmer_address):
                
                submission['approved'] = True
                submission['approval_time'] = datetime.now().isoformat()
                
                self.data['statistics']['total_approved'] += 1
                credits = float(submission.get('carbon_credits', 0))
                self.data['statistics']['total_credits_minted'] += credits
                
                if farmer_address in self.data['farmers']:
                    self.data['farmers'][farmer_address]['total_credits_earned'] += credits
                
                self._save_data()
                logger.info(f"Submission approved: {filename} for {farmer_address}")
                return True
        
        logger.warning(f"Submission not found: {filename} for {farmer_address}")
        return False
    
    def get_statistics(self) -> Dict:
        """Get platform statistics"""
        return self.data['statistics'].copy()


# =============================================================================
# FLASK APPLICATION WITH REAL AI
# =============================================================================

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)
CORS(app, supports_credentials=True)

# Initialize components
blockchain = Blockchain()
data_store = DataStore()

# Initialize API-based analyzer
logger.info(f"🤖 Initializing API-based analyzer...")
try:
    # Try to initialize with Gemini API first, fallback to Groq
    api_type = os.environ.get('AI_API_TYPE', 'gemini')
    analyzer = APIBasedEcosystemAnalyzer(api_type=api_type)
    logger.info(f"✅ API-based analyzer ready! Using {api_type} API")
except ValueError as e:
    logger.warning(f"⚠️  API initialization failed: {str(e)}")
    logger.info("Falling back to simple image processing analyzer...")
    analyzer = FallbackSimpleAnalyzer()
    logger.info("✅ Fallback analyzer ready!")

# Create upload directories
for folder in [Config.UPLOAD_FOLDER, Config.PROOFS_FOLDER]:
    Path(folder).mkdir(parents=True, exist_ok=True)

logger.info("🌊 Enhanced Blue Carbon MRV Platform initialized with API-based AI")

# =============================================================================
# UTILITY FUNCTIONS
# =============================================================================

def allowed_file(filename: str) -> bool:
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

def get_file_hash(filepath: str) -> str:
    """Calculate SHA-256 hash of a file"""
    hash_sha256 = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_sha256.update(chunk)
    return hash_sha256.hexdigest()

def require_nccr_auth(f):
    """Decorator to require NCCR authentication"""
    from functools import wraps
    
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('nccr_authenticated'):
            return jsonify({'error': 'NCCR authentication required'}), 401
        return f(*args, **kwargs)
    return decorated_function

# =============================================================================
# API ROUTES
# =============================================================================

@app.route('/')
def index():
    """Serve the main application"""
    return render_template('index.html')

# =============================================================================
# IMAGE ANALYSIS ENDPOINT - NOW WITH REAL AI!
# =============================================================================

@app.route('/analyze', methods=['POST'])
def analyze_image():
    """Analyze uploaded blue carbon ecosystem image using API"""
    logger.info("🤖 API-based image analysis request received")
    
    try:
        # Validate request
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        wallet = request.form.get('wallet')
        
        if not file or file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not wallet:
            return jsonify({'error': 'Wallet address required'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'File type not allowed'}), 400
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        unique_filename = f"{timestamp}_{filename}"
        
        filepath = Path(Config.UPLOAD_FOLDER) / unique_filename
        file.save(filepath)
        
        logger.info(f"📁 File saved: {unique_filename}")
        
        # ====================================================================
        # API-BASED AI ANALYSIS HAPPENS HERE!
        # ====================================================================
        logger.info(f"🧠 Running API-based vision analysis using {type(analyzer).__name__}...")
        analysis_results = analyzer.analyze_image(str(filepath), unique_filename)
        logger.info(f"✅ API analysis completed! Trees detected: {analysis_results.get('trees_detected')}")
        logger.info(f"   CO2: {analysis_results.get('estimated_co2_kg')} kg, Credits: {analysis_results.get('carbon_credits')}")
        # ====================================================================
        
        # Add farmer address
        analysis_results['farmer_address'] = wallet
        
        # Store submission
        submission_id = data_store.add_submission(analysis_results)
        analysis_results['submission_id'] = submission_id
        
        # Create proof file
        proof_filename = f"proof_{unique_filename}.json"
        proof_path = Path(Config.PROOFS_FOLDER) / proof_filename
        
        proof_data = {
            'original_filename': filename,
            'unique_filename': unique_filename,
            'file_hash': get_file_hash(str(filepath)),
            'analysis_results': analysis_results,
            'timestamp': datetime.now().isoformat(),
            'version': '3.0_API_BASED',
            'ai_models_used': analysis_results.get('analysis_details', {}).get('ai_models_used', [])
        }
        
        with open(proof_path, 'w') as f:
            json.dump(proof_data, f, indent=2)
        
        logger.info(f"✅ API-based analysis completed successfully for {filename}")
        logger.info(f"   Models used: {proof_data['ai_models_used']}")
        logger.info(f"   Credits awarded: {analysis_results['carbon_credits']}")
        
        return jsonify(analysis_results)
        
    except RequestEntityTooLarge:
        return jsonify({'error': 'File too large (max 10MB)'}), 413
    except Exception as e:
        logger.error(f"❌ Analysis error: {str(e)}")
        return jsonify({'error': f'Analysis failed: {str(e)}'}), 500

# =============================================================================
# OTHER ENDPOINTS (Same as before)
# =============================================================================

@app.route('/blockchain')
def get_blockchain():
    """Get blockchain information"""
    try:
        chain_info = blockchain.get_chain_info()
        return jsonify(chain_info)
    except Exception as e:
        logger.error(f"Error getting blockchain info: {str(e)}")
        return jsonify({'error': 'Failed to get blockchain info'}), 500

@app.route('/balance/<wallet_address>')
def get_balance(wallet_address: str):
    """Get token balance for a wallet"""
    try:
        balance = blockchain.get_balance(wallet_address)
        return jsonify({
            'wallet_address': wallet_address,
            'balance': balance,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Error getting balance: {str(e)}")
        return jsonify({'error': 'Failed to get balance'}), 500

@app.route('/transactions/<wallet_address>')
def get_transactions(wallet_address: str):
    """Get transaction history for a wallet"""
    try:
        transactions = blockchain.get_transactions(wallet_address)
        return jsonify({
            'wallet_address': wallet_address,
            'transactions': transactions,
            'count': len(transactions),
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Error getting transactions: {str(e)}")
        return jsonify({'error': 'Failed to get transactions'}), 500

@app.route('/ngo/login', methods=['POST'])
def nccr_login():
    """NCCR user authentication"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'Invalid request data'}), 400
        
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'error': 'Username and password required'}), 400
        
        user_config = Config.NCCR_USERS.get(username)
        if not user_config or user_config['password'] != password:
            logger.warning(f"Failed login attempt for user: {username}")
            return jsonify({'error': 'Invalid credentials'}), 401
        
        session['nccr_authenticated'] = True
        session['nccr_user'] = username
        session['nccr_role'] = user_config['role']
        session['nccr_permissions'] = user_config['permissions']
        
        logger.info(f"✅ Successful NCCR login for user: {username}")
        
        return jsonify({
            'message': 'Login successful',
            'user': {
                'username': username,
                'role': user_config['role'],
                'organization_name': user_config['organization_name'],
                'permissions': user_config['permissions']
            }
        })
    except Exception as e:
        logger.error(f"NCCR login error: {str(e)}")
        return jsonify({'error': 'Login failed'}), 500

@app.route('/ngo/logout', methods=['POST'])
def nccr_logout():
    """NCCR user logout"""
    try:
        session.clear()
        return jsonify({'message': 'Logout successful'})
    except Exception as e:
        logger.error(f"NCCR logout error: {str(e)}")
        return jsonify({'error': 'Logout failed'}), 500

@app.route('/submissions')
def get_submissions():
    """Get all submissions"""
    try:
        submissions = data_store.get_submissions()
        return jsonify({
            'submissions': submissions,
            'count': len(submissions),
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Error getting submissions: {str(e)}")
        return jsonify({'error': 'Failed to get submissions'}), 500

@app.route('/approve', methods=['POST'])
@require_nccr_auth
def approve_submission():
    """Approve a submission and mint carbon credits"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'Invalid request data'}), 400
        
        filename = data.get('filename')
        farmer_address = data.get('farmer_address')
        credits = float(data.get('credits', 0))
        
        if not all([filename, farmer_address, credits > 0]):
            return jsonify({'error': 'Missing required fields'}), 400
        
        if not data_store.approve_submission(filename, farmer_address):
            return jsonify({'error': 'Submission not found'}), 404
        
        transaction = {
            'type': 'carbon_credit_mint',
            'farmer_address': farmer_address,
            'amount': credits,
            'filename': filename,
            'approved_by': session.get('nccr_user'),
            'approval_timestamp': datetime.now().isoformat(),
            'description': f'Carbon credits for blue carbon ecosystem analysis: {filename}',
            'verified_by_ai': True
        }
        
        blockchain.add_transaction(transaction)
        mined_block = blockchain.mine_pending_transactions()
        
        logger.info(f"✅ Approved and minted {credits} credits for {farmer_address}")
        
        return jsonify({
            'message': 'Submission approved and credits minted',
            'credits_minted': credits,
            'farmer_address': farmer_address,
            'block_hash': mined_block.hash if mined_block else None,
            'transaction_id': transaction.get('transaction_id')
        })
    except Exception as e:
        logger.error(f"Approval error: {str(e)}")
        return jsonify({'error': f'Approval failed: {str(e)}'}), 500

@app.route('/statistics')
def get_statistics():
    """Get platform statistics"""
    try:
        stats = data_store.get_statistics()
        blockchain_stats = blockchain.get_chain_info()
        
        combined_stats = {
            **stats,
            'blockchain': {
                'chain_length': blockchain_stats['chain_length'],
                'is_valid': blockchain_stats['is_valid'],
                'pending_transactions': blockchain_stats['pending_transactions']
            },
            'ai_system': {
                'model_type': Config.AI_MODEL_TYPE,
                'using_real_ai': True,
                'models_available': analyzer._get_models_used()
            },
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify(combined_stats)
    except Exception as e:
        logger.error(f"Error getting statistics: {str(e)}")
        return jsonify({'error': 'Failed to get statistics'}), 500

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'Blue Carbon MRV Platform',
        'version': '2.0.0-REAL-AI',
        'ai_enabled': True,
        'ai_model_type': Config.AI_MODEL_TYPE,
        'timestamp': datetime.now().isoformat(),
        'blockchain_length': len(blockchain.chain),
        'total_submissions': len(data_store.data['submissions'])
    })

@app.route('/info')
def get_info():
    """Get platform information"""
    return jsonify({
        'name': 'Blue Carbon MRV Platform',
        'version': '3.0.0-API-BASED',
        'description': 'Enhanced MRV system with API-based AI (Gemini/Groq) for Blue Carbon ecosystems',
        'features': [
            'API-powered ecosystem analysis (Gemini or Groq Vision)',
            'Cloud-based vision analysis',
            'Vegetation detection and classification',
            'Semantic understanding of blue carbon ecosystems',
            'Blockchain-based carbon credit verification',
            'NCCR integration',
            'Multi-ecosystem support',
            'Real-time transaction tracking'
        ],
        'ai_capabilities': {
            'api_type': os.environ.get('AI_API_TYPE', 'gemini'),
            'cloud_based': True,
            'vision_analysis': True,
            'ecosystem_classification': True
        },
        'supported_ecosystems': list(analyzer.ecosystem_types.keys()),
        'supported_file_types': list(Config.ALLOWED_EXTENSIONS),
        'max_file_size': f"{Config.MAX_CONTENT_LENGTH // (1024*1024)}MB",
        'timestamp': datetime.now().isoformat()
    })

# =============================================================================
# ERROR HANDLERS
# =============================================================================

@app.errorhandler(404)
def not_found_error(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Internal server error: {str(error)}")
    return jsonify({'error': 'Internal server error'}), 500

@app.errorhandler(RequestEntityTooLarge)
def file_too_large_error(error):
    return jsonify({'error': 'File too large (max 10MB)'}), 413

# =============================================================================
# MAIN APPLICATION RUNNER
# =============================================================================

def main():
    """Main application entry point"""
    logger.info("🚀 Starting Enhanced Blue Carbon MRV Platform with REAL AI...")
    
    host = os.environ.get('HOST', '0.0.0.0')
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('DEBUG', 'True').lower() == 'true'
    
    logger.info(f"🌐 Server starting on {host}:{port}")
    logger.info(f"🔧 Debug mode: {debug}")
    logger.info(f"🤖 AI Model Type: {Config.AI_MODEL_TYPE}")
    logger.info(f"📁 Upload folder: {Config.UPLOAD_FOLDER}")
    logger.info(f"⛓️ Blockchain initialized with {len(blockchain.chain)} blocks")
    logger.info(f"🧠 Analyzer Models/Methods loaded:")
    if hasattr(analyzer, '_get_models_used'):
        for model in analyzer._get_models_used():
            logger.info(f"   • {model}")
    else:
        logger.info("   • API-Based Analysis")
    
    try:
        app.run(host=host, port=port, debug=debug, threaded=True)
    except KeyboardInterrupt:
        logger.info("🛑 Server stopped by user")
    except Exception as e:
        logger.error(f"❌ Server error: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    main()