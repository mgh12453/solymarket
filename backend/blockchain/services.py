import os
import json
from web3 import Web3
from django.conf import settings
from decimal import Decimal
import logging

logger = logging.getLogger('solymarket')


class BlockchainService:
    def __init__(self):
        # Use testnet RPC by default
        rpc_url = settings.SONIC_TESTNET_RPC_URL if settings.NETWORK == 'testnet' else settings.SONIC_RPC_URL
        self.w3 = Web3(Web3.HTTPProvider(rpc_url))
        self.private_key = settings.PRIVATE_KEY
        self.account = self.w3.eth.account.from_key(self.private_key)
        self.network = settings.NETWORK
        
        # Load contract ABIs
        self.core_abi = self._load_abi('SolymarketCore')
        self.factory_abi = self._load_abi('MarketFactory')
        self.pool_abi = self._load_abi('LiquidityPool')
        
        # Initialize contracts
        self.core_contract = self.w3.eth.contract(
            address=settings.CORE_CONTRACT_ADDRESS,
            abi=self.core_abi
        )
        self.factory_contract = self.w3.eth.contract(
            address=settings.FACTORY_CONTRACT_ADDRESS,
            abi=self.factory_abi
        )
        self.pool_contract = self.w3.eth.contract(
            address=settings.POOL_CONTRACT_ADDRESS,
            abi=self.pool_abi
        )
    
    def _load_abi(self, contract_name):
        """Load ABI from compiled contract"""
        try:
            with open(f'contracts/artifacts/{contract_name}.sol/{contract_name}.json', 'r') as f:
                artifact = json.load(f)
                return artifact['abi']
        except FileNotFoundError:
            logger.error(f"ABI file not found for {contract_name}")
            return []
    
    def _get_nonce(self):
        """Get current nonce for the account"""
        return self.w3.eth.get_transaction_count(self.account.address)
    
    def _build_transaction(self, contract_function, *args, value=0):
        """Build and sign a transaction"""
        nonce = self._get_nonce()
        
        transaction = contract_function(*args).build_transaction({
            'from': self.account.address,
            'gas': 500000,
            'gasPrice': self.w3.eth.gas_price,
            'nonce': nonce,
            'value': value
        })
        
        signed_txn = self.w3.eth.account.sign_transaction(transaction, self.private_key)
        return signed_txn
    
    def _send_transaction(self, signed_txn):
        """Send a signed transaction and return the transaction hash"""
        tx_hash = self.w3.eth.send_raw_transaction(signed_txn.rawTransaction)
        return tx_hash.hex()
    
    def create_market(self, question, end_time, resolution_time, fee):
        """Create a new market on the blockchain"""
        try:
            signed_txn = self._build_transaction(
                self.core_contract.functions.createMarket,
                question,
                end_time,
                resolution_time,
                fee
            )
            
            tx_hash = self._send_transaction(signed_txn)
            logger.info(f"Market creation transaction sent: {tx_hash}")
            
            # Wait for transaction receipt
            receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
            
            if receipt.status == 1:
                # Extract market ID from event logs
                market_created_event = self.core_contract.events.MarketCreated()
                events = market_created_event.process_receipt(receipt)
                
                if events:
                    market_id = events[0]['args']['marketId']
                    logger.info(f"Market created successfully with ID: {market_id}")
                    return market_id
            
            raise Exception("Market creation failed")
            
        except Exception as e:
            logger.error(f"Error creating market: {str(e)}")
            raise
    
    def place_bet(self, market_id, outcome, amount, min_odds=0):
        """Place a bet on a market"""
        try:
            # Convert amount to wei (assuming USDC has 6 decimals)
            amount_wei = int(amount * 10**6)
            
            signed_txn = self._build_transaction(
                self.core_contract.functions.placeBet,
                market_id,
                outcome,
                amount_wei,
                min_odds
            )
            
            tx_hash = self._send_transaction(signed_txn)
            logger.info(f"Bet placement transaction sent: {tx_hash}")
            
            # Wait for transaction receipt
            receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
            
            if receipt.status == 1:
                # Extract bet ID from event logs
                bet_placed_event = self.core_contract.events.BetPlaced()
                events = bet_placed_event.process_receipt(receipt)
                
                if events:
                    bet_id = events[0]['args']['betId']
                    logger.info(f"Bet placed successfully with ID: {bet_id}")
                    return bet_id
            
            raise Exception("Bet placement failed")
            
        except Exception as e:
            logger.error(f"Error placing bet: {str(e)}")
            raise
    
    def add_liquidity(self, market_id, amount):
        """Add liquidity to a market"""
        try:
            amount_wei = int(amount * 10**6)
            
            signed_txn = self._build_transaction(
                self.core_contract.functions.addLiquidity,
                market_id,
                amount_wei
            )
            
            tx_hash = self._send_transaction(signed_txn)
            logger.info(f"Liquidity addition transaction sent: {tx_hash}")
            
            # Wait for transaction receipt
            receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
            
            if receipt.status == 1:
                logger.info(f"Liquidity added successfully to market {market_id}")
                return True
            
            raise Exception("Liquidity addition failed")
            
        except Exception as e:
            logger.error(f"Error adding liquidity: {str(e)}")
            raise
    
    def resolve_market(self, market_id, winning_outcome):
        """Resolve a market"""
        try:
            signed_txn = self._build_transaction(
                self.core_contract.functions.resolveMarket,
                market_id,
                winning_outcome
            )
            
            tx_hash = self._send_transaction(signed_txn)
            logger.info(f"Market resolution transaction sent: {tx_hash}")
            
            # Wait for transaction receipt
            receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
            
            if receipt.status == 1:
                logger.info(f"Market {market_id} resolved successfully")
                return True
            
            raise Exception("Market resolution failed")
            
        except Exception as e:
            logger.error(f"Error resolving market: {str(e)}")
            raise
    
    def claim_winnings(self, bet_id):
        """Claim winnings for a bet"""
        try:
            signed_txn = self._build_transaction(
                self.core_contract.functions.claimWinnings,
                bet_id
            )
            
            tx_hash = self._send_transaction(signed_txn)
            logger.info(f"Winnings claim transaction sent: {tx_hash}")
            
            # Wait for transaction receipt
            receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
            
            if receipt.status == 1:
                logger.info(f"Winnings claimed successfully for bet {bet_id}")
                return True
            
            raise Exception("Winnings claim failed")
            
        except Exception as e:
            logger.error(f"Error claiming winnings: {str(e)}")
            raise
    
    def get_market_data(self, market_id):
        """Get market data from blockchain"""
        try:
            market_data = self.core_contract.functions.getMarket(market_id).call()
            odds = self.core_contract.functions.getMarketOdds(market_id).call()
            
            return {
                'id': market_data[0],
                'creator': market_data[1],
                'question': market_data[2],
                'end_time': market_data[3],
                'resolution_time': market_data[4],
                'fee': market_data[5],
                'resolved': market_data[6],
                'winning_outcome': market_data[7],
                'total_liquidity': market_data[8],
                'odds_0': odds[0],
                'odds_1': odds[1]
            }
        except Exception as e:
            logger.error(f"Error getting market data: {str(e)}")
            return None
    
    def get_bet_data(self, bet_id):
        """Get bet data from blockchain"""
        try:
            bet_data = self.core_contract.functions.getBet(bet_id).call()
            
            return {
                'id': bet_data[0],
                'bettor': bet_data[1],
                'market_id': bet_data[2],
                'outcome': bet_data[3],
                'amount': bet_data[4],
                'odds': bet_data[5],
                'matched': bet_data[6],
                'matched_amount': bet_data[7],
                'matched_with': bet_data[8],
                'timestamp': bet_data[9]
            }
        except Exception as e:
            logger.error(f"Error getting bet data: {str(e)}")
            return None
    
    def sync_market_data(self, market_id):
        """Sync market data from blockchain to database""" 
        from markets.models import Market
        
        blockchain_data = self.get_market_data(market_id)
        if not blockchain_data:
            return False
        
        try:
            market = Market.objects.get(blockchain_id=market_id)
            
            # Update market data
            market.total_liquidity = Decimal(blockchain_data['total_liquidity']) / Decimal(10**6)
            market.outcome_0_odds = blockchain_data['odds_0']
            market.outcome_1_odds = blockchain_data['odds_1']
            market.resolved = blockchain_data['resolved']
            market.winning_outcome = blockchain_data['winning_outcome']
            
            if blockchain_data['resolved']:
                market.status = 'resolved'
            
            market.save()
            return True
            
        except Market.DoesNotExist:
            logger.error(f"Market with blockchain ID {market_id} not found in database")
            return False
        except Exception as e:
            logger.error(f"Error syncing market data: {str(e)}")
            return False
