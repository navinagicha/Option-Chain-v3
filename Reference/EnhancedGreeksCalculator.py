# -*- coding: utf-8 -*-
"""
Enhanced Greeks Calculator with proper LTP utilization and bid/ask mid-price fallbacks
Maintains compatibility with existing Finvasia tool framework
"""

import numpy as np
from scipy.stats import norm
from scipy.optimize import brentq
from datetime import datetime, timedelta
from typing import Dict, Optional, Union, Tuple
from dataclasses import dataclass

# Import existing enums and classes from GetIVGreeks
try:
    from GetIVGreeks import DayCountType, ExpType, TryMatchWith
except ImportError:
    # Fallback definitions if import fails
    from enum import Enum
    
    class DayCountType(Enum):
        CALENDARDAYS = "CALENDARDAYS"
        BUSINESSDAYS = "BUSINESSDAYS"
        TRADINGDAYS = "TRADINGDAYS"
    
    class ExpType(Enum):
        WEEKLY = "WEEKLY"
        MONTHLY = "MONTHLY"
    
    class TryMatchWith(Enum):
        NSE = "NSE"
        SENSIBULL = "SENSIBULL"
        CUSTOM = "CUSTOM"


@dataclass
class MarketData:
    """Market data structure with LTP and bid/ask information"""
    ltp: float
    bid: Optional[float] = None
    ask: Optional[float] = None
    
    def get_mid_price(self) -> float:
        """Calculate mid-price from bid/ask, fallback to LTP"""
        if self.bid is not None and self.ask is not None:
            if self.bid > 0 and self.ask > 0:
                return (self.bid + self.ask) / 2.0
        return self.ltp
    
    def get_validated_price(self) -> float:
        """Get validated price with bounds checking"""
        mid_price = self.get_mid_price()
        # Ensure price is positive and reasonable
        return max(mid_price, 0.01)


class EnhancedGreeksCalculator:
    """
    Enhanced Greeks calculator with proper LTP utilization and comprehensive validation
    """
    
    def __init__(self, 
                 spot_price: float,
                 future_price: float,
                 atm_strike: float,
                 atm_call_price: MarketData,
                 atm_put_price: MarketData,
                 expiry_datetime: datetime,
                 expiry_type: ExpType,
                 from_datetime: datetime,
                 try_match_with: TryMatchWith = TryMatchWith.NSE,
                 day_count_type: DayCountType = DayCountType.CALENDARDAYS,
                 risk_free_rate: Optional[float] = None):
        
        self.S = spot_price
        self.F = future_price
        self.K0 = atm_strike
        self.C_atm = atm_call_price
        self.P_atm = atm_put_price
        self.expiry = expiry_datetime
        self.from_dt = from_datetime
        self.expiry_type = expiry_type
        self.try_match_with = try_match_with
        self.day_count_type = day_count_type
        
        # Set risk-free rate based on source
        if risk_free_rate is None:
            self.r = self._get_risk_free_rate()
        else:
            self.r = risk_free_rate
            
        # Calculate time to expiry
        self.T = self._calculate_time_to_expiry()
        
        # Validation bounds
        self.IV_LOWER_BOUND = 1e-11
        self.IV_UPPER_BOUND = 10.0
        self.MAX_DELTA = 1.0
        self.MIN_DELTA = -1.0
        self.MAX_GAMMA = 1.0
        self.MAX_VEGA = 1000.0
        self.MAX_THETA = 1000.0
        
    def _get_risk_free_rate(self) -> float:
        """Get risk-free rate based on data source"""
        rates = {
            TryMatchWith.NSE: 0.10,      # 10% for NSE
            TryMatchWith.SENSIBULL: 0.0,  # 0% for Sensibull
            TryMatchWith.CUSTOM: 0.06     # 6% default
        }
        return rates.get(self.try_match_with, 0.06)
    
    def _calculate_time_to_expiry(self) -> float:
        """Calculate time to expiry in years"""
        if self.day_count_type == DayCountType.CALENDARDAYS:
            days = (self.expiry - self.from_dt).total_seconds() / (24 * 3600)
            return max(days / 365.0, 1e-11)  # Minimum 1e-11 to avoid division by zero
        elif self.day_count_type == DayCountType.BUSINESSDAYS:
            # Simplified business days calculation
            days = (self.expiry - self.from_dt).days
            business_days = max(days * 5 / 7, 1)
            return max(business_days / 252.0, 1e-11)
        else:  # TRADINGDAYS
            # Simplified trading days calculation
            days = (self.expiry - self.from_dt).days
            trading_days = max(days * 5 / 7, 1)
            return max(trading_days / 252.0, 1e-11)
    
    def _black_scholes_d1(self, strike: float, volatility: float) -> float:
        """Calculate Black-Scholes d1 parameter"""
        if volatility <= 0 or self.T <= 0:
            return 0.0
        try:
            return (np.log(self.F / strike) + (volatility ** 2 / 2) * self.T) / (volatility * np.sqrt(self.T))
        except:
            return 0.0
    
    def _black_scholes_d2(self, strike: float, volatility: float) -> float:
        """Calculate Black-Scholes d2 parameter"""
        return self._black_scholes_d1(strike, volatility) - volatility * np.sqrt(self.T)
    
    def _black_scholes_call(self, strike: float, volatility: float) -> float:
        """Calculate Black-Scholes call price"""
        if volatility <= 0 or self.T <= 0:
            return max(self.F - strike, 0.0)
        
        d1 = self._black_scholes_d1(strike, volatility)
        d2 = self._black_scholes_d2(strike, volatility)
        
        try:
            return self.F * norm.cdf(d1) - strike * np.exp(-self.r * self.T) * norm.cdf(d2)
        except:
            return max(self.F - strike, 0.0)
    
    def _black_scholes_put(self, strike: float, volatility: float) -> float:
        """Calculate Black-Scholes put price"""
        if volatility <= 0 or self.T <= 0:
            return max(strike - self.F, 0.0)
        
        d1 = self._black_scholes_d1(strike, volatility)
        d2 = self._black_scholes_d2(strike, volatility)
        
        try:
            return strike * np.exp(-self.r * self.T) * norm.cdf(-d2) - self.F * norm.cdf(-d1)
        except:
            return max(strike - self.F, 0.0)
    
    def _implied_volatility_brent(self, option_price: float, strike: float, option_type: str) -> float:
        """Calculate implied volatility using Brent's method"""
        if option_price <= 0 or strike <= 0:
            return self.IV_LOWER_BOUND
        
        def price_difference(volatility):
            if option_type.upper() == 'CALL':
                return self._black_scholes_call(strike, volatility) - option_price
            else:
                return self._black_scholes_put(strike, volatility) - option_price
        
        try:
            # Use Brent's method to find the root
            iv = brentq(price_difference, self.IV_LOWER_BOUND, self.IV_UPPER_BOUND)
            return max(iv, self.IV_LOWER_BOUND)
        except:
            # Fallback: return lower bound if calculation fails
            return self.IV_LOWER_BOUND
    
    def _calculate_delta(self, strike: float, volatility: float, option_type: str) -> float:
        """Calculate option delta"""
        if volatility <= 0 or self.T <= 0:
            return 0.5 if option_type.upper() == 'CALL' else -0.5
        
        try:
            d1 = self._black_scholes_d1(strike, volatility)
            if option_type.upper() == 'CALL':
                return norm.cdf(d1)
            else:
                return norm.cdf(d1) - 1
        except:
            return 0.5 if option_type.upper() == 'CALL' else -0.5
    
    def _calculate_gamma(self, strike: float, volatility: float) -> float:
        """Calculate option gamma"""
        if volatility <= 0 or self.T <= 0:
            return 0.0
        
        try:
            d1 = self._black_scholes_d1(strike, volatility)
            return norm.pdf(d1) / (self.F * volatility * np.sqrt(self.T))
        except:
            return 0.0
    
    def _calculate_theta(self, strike: float, volatility: float, option_type: str) -> float:
        """Calculate option theta (daily)"""
        if volatility <= 0 or self.T <= 0:
            return 0.0
        
        try:
            d1 = self._black_scholes_d1(strike, volatility)
            d2 = self._black_scholes_d2(strike, volatility)
            
            if option_type.upper() == 'CALL':
                theta = (-self.F * norm.pdf(d1) * volatility / (2 * np.sqrt(self.T)) - 
                        self.r * strike * np.exp(-self.r * self.T) * norm.cdf(d2))
            else:
                theta = (-self.F * norm.pdf(d1) * volatility / (2 * np.sqrt(self.T)) + 
                        self.r * strike * np.exp(-self.r * self.T) * norm.cdf(-d2))
            
            return theta / 365.0  # Convert to daily theta
        except:
            return 0.0
    
    def _calculate_vega(self, strike: float, volatility: float) -> float:
        """Calculate option vega"""
        if volatility <= 0 or self.T <= 0:
            return 0.0
        
        try:
            d1 = self._black_scholes_d1(strike, volatility)
            return norm.pdf(d1) * self.F * np.sqrt(self.T) / 100.0  # Divide by 100 for percentage
        except:
            return 0.0
    
    def _calculate_rho(self, strike: float, volatility: float, option_type: str) -> float:
        """Calculate option rho"""
        if volatility <= 0 or self.T <= 0:
            return 0.0
        
        try:
            d2 = self._black_scholes_d2(strike, volatility)
            
            if option_type.upper() == 'CALL':
                rho = strike * self.T * np.exp(-self.r * self.T) * norm.cdf(d2)
            else:
                rho = -strike * self.T * np.exp(-self.r * self.T) * norm.cdf(-d2)
            
            return rho / 1000.0  # Scale down for display
        except:
            return 0.0
    
    def validate_greeks(self, greeks: Dict) -> bool:
        """Validate calculated Greeks for reasonable ranges"""
        try:
            # Validate Delta
            if not (self.MIN_DELTA <= greeks.get('CallDelta', 0) <= self.MAX_DELTA):
                return False
            if not (self.MIN_DELTA <= greeks.get('PutDelta', 0) <= self.MAX_DELTA):
                return False
            
            # Validate Gamma (should be non-negative)
            if greeks.get('Gamma', 0) < 0:
                return False
            if greeks.get('Gamma', 0) > self.MAX_GAMMA:
                return False
            
            # Validate Vega
            if abs(greeks.get('Vega', 0)) > self.MAX_VEGA:
                return False
            
            # Validate Theta (can be positive or negative)
            if abs(greeks.get('Theta', 0)) > self.MAX_THETA:
                return False
            
            # Validate IV
            iv = greeks.get('ImplVol', 0)
            if not (0.1 <= iv <= 200):  # 0.1% to 200% IV range
                return False
            
            return True
        except:
            return False
    
    def calculate_option_metrics(self, 
                                strike: float,
                                call_price: MarketData,
                                put_price: MarketData) -> Dict:
        """
        Calculate comprehensive option metrics with proper price utilization
        
        Args:
            strike: Option strike price
            call_price: Market data for call option (LTP + bid/ask)
            put_price: Market data for put option (LTP + bid/ask)
        
        Returns:
            Dictionary containing all calculated Greeks and IV
        """
        # Get validated prices with mid-price fallbacks
        call_mid_price = call_price.get_validated_price()
        put_mid_price = put_price.get_validated_price()
        
        # Calculate implied volatilities
        call_iv = self._implied_volatility_brent(call_mid_price, strike, 'CALL')
        put_iv = self._implied_volatility_brent(put_mid_price, strike, 'PUT')
        
        # Use call IV for strikes >= forward price, put IV for strikes < forward price
        strike_iv = call_iv if strike >= self.F else put_iv
        
        # Calculate Greeks
        call_delta = self._calculate_delta(strike, strike_iv, 'CALL')
        put_delta = self._calculate_delta(strike, strike_iv, 'PUT')
        gamma = self._calculate_gamma(strike, strike_iv)
        theta = self._calculate_theta(strike, strike_iv, 'CALL')  # Use call theta for both
        vega = self._calculate_vega(strike, strike_iv)
        call_rho = self._calculate_rho(strike, strike_iv, 'CALL')
        put_rho = self._calculate_rho(strike, strike_iv, 'PUT')
        
        # Prepare results
        results = {
            'Strike': strike,
            'ImplVol': round(strike_iv * 100, 2),  # Convert to percentage
            'CallIV': round(call_iv * 100, 2),
            'PutIV': round(put_iv * 100, 2),
            'CallDelta': round(call_delta, 2),
            'PutDelta': round(put_delta, 2),
            'Gamma': round(gamma, 4),
            'Theta': round(theta, 2),
            'Vega': round(vega, 2),
            'RhoCall': round(call_rho, 4),
            'RhoPut': round(put_rho, 4),
            'CallPrice': round(call_mid_price, 2),
            'PutPrice': round(put_mid_price, 2),
            'TimeToExpiry': round(self.T, 4),
            'ForwardPrice': round(self.F, 2)
        }
        
        # Validate results
        if not self.validate_greeks(results):
            # If validation fails, return basic results with warnings
            results['ValidationWarning'] = 'Calculated values outside normal ranges'
        
        return results


def create_enhanced_calculator(spot_price: float,
                             future_price: float,
                             atm_strike: float,
                             atm_call_ltp: float,
                             atm_put_ltp: float,
                             atm_call_bid: Optional[float] = None,
                             atm_call_ask: Optional[float] = None,
                             atm_put_bid: Optional[float] = None,
                             atm_put_ask: Optional[float] = None,
                             expiry_datetime: datetime = None,
                             expiry_type: str = "MONTHLY",
                             from_datetime: datetime = None,
                             greek_match: str = "NSE") -> EnhancedGreeksCalculator:
    """
    Factory function to create enhanced Greeks calculator with proper data handling
    
    Args:
        spot_price: Current spot price
        future_price: Current future price
        atm_strike: ATM strike price
        atm_call_ltp: ATM call LTP
        atm_put_ltp: ATM put LTP
        atm_call_bid: ATM call bid price (optional)
        atm_call_ask: ATM call ask price (optional)
        atm_put_bid: ATM put bid price (optional)
        atm_put_ask: ATM put ask price (optional)
        expiry_datetime: Expiry datetime
        expiry_type: "WEEKLY" or "MONTHLY"
        from_datetime: Calculation start datetime
        greek_match: "NSE", "SENSIBULL", or "CUSTOM"
    
    Returns:
        EnhancedGreeksCalculator instance
    """
    
    # Create market data objects with bid/ask information
    atm_call_data = MarketData(
        ltp=atm_call_ltp,
        bid=atm_call_bid,
        ask=atm_call_ask
    )
    
    atm_put_data = MarketData(
        ltp=atm_put_ltp,
        bid=atm_put_bid,
        ask=atm_put_ask
    )
    
    # Set default datetime values
    if from_datetime is None:
        from_datetime = datetime.now()
    
    if expiry_datetime is None:
        # Default to next monthly expiry (simplified)
        today = datetime.now()
        if today.day <= 15:
            expiry_datetime = today.replace(day=25)
        else:
            next_month = today.month + 1 if today.month < 12 else 1
            next_year = today.year if today.month < 12 else today.year + 1
            expiry_datetime = today.replace(year=next_year, month=next_month, day=25)
    
    # Convert string enums
    expiry_enum = ExpType.MONTHLY if expiry_type.upper() == "MONTHLY" else ExpType.WEEKLY
    
    greek_match_enum = {
        "NSE": TryMatchWith.NSE,
        "SENSIBULL": TryMatchWith.SENSIBULL,
        "CUSTOM": TryMatchWith.CUSTOM
    }.get(greek_match.upper(), TryMatchWith.NSE)
    
    return EnhancedGreeksCalculator(
        spot_price=spot_price,
        future_price=future_price,
        atm_strike=atm_strike,
        atm_call_price=atm_call_data,
        atm_put_price=atm_put_data,
        expiry_datetime=expiry_datetime,
        expiry_type=expiry_enum,
        from_datetime=from_datetime,
        try_match_with=greek_match_enum
    )