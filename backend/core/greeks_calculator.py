# -*- coding: utf-8 -*-
"""
Options Greeks Calculator using Black-Scholes Model
Based on Finvasia_Core_V3_002.py implementation

Implements:
- Implied Volatility using Brent's method
- Black-Scholes option pricing
- Greeks calculation (Delta, Gamma, Theta, Vega, Rho)
- Proper error handling and validation
"""

import numpy as np
from scipy.stats import norm
from scipy.optimize import brentq
from datetime import datetime, timedelta, date
from typing import Dict, Optional, Tuple, Union
from enum import Enum
import math

# Constants
NORM_CDF = norm.cdf
NORM_PDF = norm.pdf
IV_LOWER_BOUND = 1e-11
IV_UPPER_BOUND = 10.0

class ExpiryType(Enum):
    WEEKLY = "WEEKLY"
    MONTHLY = "MONTHLY"

class DayCountType(Enum):
    CALENDARDAYS = 365
    BUSINESSDAYS = 252
    TRADINGDAYS = 250

class TryMatchWith(Enum):
    NSE = "NSE"
    SENSIBULL = "SENSIBULL"
    CUSTOM = "CUSTOM"

class GreeksCalculator:
    """
    Advanced Options Greeks Calculator using Black-Scholes Model
    
    Features:
    - Robust IV calculation using Brent's method
    - Analytic Greeks formulas
    - Mid-price calculation from bid/ask
    - Comprehensive error handling
    - Validation against market data
    """
    
    def __init__(self, 
                 spot_price: float,
                 future_price: float,
                 atm_strike: float,
                 atm_call_price: float,
                 atm_put_price: float,
                 expiry_datetime: datetime,
                 expiry_type: ExpiryType = ExpiryType.WEEKLY,
                 from_datetime: Optional[datetime] = None,
                 try_match_with: TryMatchWith = TryMatchWith.NSE,
                 day_count_type: DayCountType = DayCountType.CALENDARDAYS):
        """
        Initialize Greeks Calculator
        
        Args:
            spot_price: Current spot price
            future_price: Current future price
            atm_strike: At-the-money strike price
            atm_call_price: ATM call option price
            atm_put_price: ATM put option price
            expiry_datetime: Option expiry date and time
            expiry_type: WEEKLY or MONTHLY
            from_datetime: Calculation reference time (default: now)
            try_match_with: Market data source (NSE, SENSIBULL, CUSTOM)
            day_count_type: Day count convention
        """
        self.spot_price = float(spot_price)
        self.future_price = float(future_price)
        self.atm_strike = float(atm_strike)
        self.atm_call_price = float(atm_call_price)
        self.atm_put_price = float(atm_put_price)
        self.expiry_datetime = expiry_datetime
        self.from_datetime = from_datetime or datetime.now()
        self.expiry_type = expiry_type
        self.try_match_with = try_match_with
        self.day_count_type = day_count_type
        
        # Set risk-free rate based on market source
        self.risk_free_rate = self._get_risk_free_rate()
        
        # Calculate time to expiry in years
        self.time_to_expiry = self._calculate_time_to_expiry()
        
        # Determine underlying price for calculations
        self.underlying_price = self._get_underlying_price()
        
        # Validate inputs
        self._validate_inputs()
    
    def _get_risk_free_rate(self) -> float:
        """Get risk-free rate based on market source"""
        if self.try_match_with == TryMatchWith.NSE:
            return 0.10  # 10% for NSE
        elif self.try_match_with == TryMatchWith.SENSIBULL:
            return 0.0   # 0% for SENSIBULL
        else:
            return 0.06  # 6% default
    
    def _calculate_time_to_expiry(self) -> float:
        """Calculate time to expiry in years"""
        time_diff = self.expiry_datetime - self.from_datetime
        days_to_expiry = max(time_diff.total_seconds() / (24 * 3600), 0.001)  # Minimum 0.001 days
        
        if self.day_count_type == DayCountType.CALENDARDAYS:
            return days_to_expiry / 365.0
        elif self.day_count_type == DayCountType.BUSINESSDAYS:
            return days_to_expiry / 252.0
        else:  # TRADINGDAYS
            return days_to_expiry / 250.0
    
    def _get_underlying_price(self) -> float:
        """Determine underlying price for calculations"""
        if self.try_match_with == TryMatchWith.NSE:
            return self.spot_price
        else:
            # Use future price for SENSIBULL and other sources
            return self.future_price
    
    def _validate_inputs(self):
        """Validate input parameters"""
        if self.spot_price <= 0:
            raise ValueError(f"Spot price must be positive: {self.spot_price}")
        if self.future_price <= 0:
            raise ValueError(f"Future price must be positive: {self.future_price}")
        if self.atm_strike <= 0:
            raise ValueError(f"ATM strike must be positive: {self.atm_strike}")
        if self.atm_call_price < 0:
            raise ValueError(f"ATM call price must be non-negative: {self.atm_call_price}")
        if self.atm_put_price < 0:
            raise ValueError(f"ATM put price must be non-negative: {self.atm_put_price}")
        if self.time_to_expiry <= 0:
            raise ValueError(f"Time to expiry must be positive: {self.time_to_expiry}")
    
    def _calculate_mid_price(self, bid: Optional[float], ask: Optional[float], ltp: Optional[float]) -> float:
        """Calculate mid-price from bid/ask, fallback to LTP"""
        if bid is not None and ask is not None and bid > 0 and ask > 0:
            return (bid + ask) / 2.0
        elif ltp is not None and ltp > 0:
            return ltp
        else:
            return 0.0
    
    def _normal_cdf(self, x: float) -> float:
        """Normal cumulative distribution function"""
        return NORM_CDF(x)
    
    def _normal_pdf(self, x: float) -> float:
        """Normal probability density function"""
        return NORM_PDF(x)
    
    def _calculate_d1_d2(self, strike: float, volatility: float) -> Tuple[float, float]:
        """Calculate d1 and d2 parameters for Black-Scholes"""
        if volatility <= IV_LOWER_BOUND:
            volatility = IV_LOWER_BOUND
        
        log_ratio = np.log(self.underlying_price / strike)
        volatility_sqrt_t = volatility * np.sqrt(self.time_to_expiry)
        
        d1 = (log_ratio + (self.risk_free_rate + 0.5 * volatility * volatility) * self.time_to_expiry) / volatility_sqrt_t
        d2 = d1 - volatility_sqrt_t
        
        return d1, d2
    
    def _black_scholes_call(self, strike: float, volatility: float) -> float:
        """Black-Scholes call option price"""
        d1, d2 = self._calculate_d1_d2(strike, volatility)
        
        call_price = (self.underlying_price * self._normal_cdf(d1) - 
                     strike * np.exp(-self.risk_free_rate * self.time_to_expiry) * self._normal_cdf(d2))
        
        return max(call_price, 0.0)
    
    def _black_scholes_put(self, strike: float, volatility: float) -> float:
        """Black-Scholes put option price"""
        d1, d2 = self._calculate_d1_d2(strike, volatility)
        
        put_price = (strike * np.exp(-self.risk_free_rate * self.time_to_expiry) * self._normal_cdf(-d2) - 
                    self.underlying_price * self._normal_cdf(-d1))
        
        return max(put_price, 0.0)
    
    def _implied_volatility_brent(self, 
                                 option_price: float, 
                                 strike: float, 
                                 option_type: str,
                                 max_iterations: int = 100) -> float:
        """Calculate implied volatility using Brent's method"""
        if option_price <= 0 or strike <= 0:
            return IV_LOWER_BOUND
        
        def price_difference(volatility):
            if option_type.upper() == 'CALL':
                return self._black_scholes_call(strike, volatility) - option_price
            else:
                return self._black_scholes_put(strike, volatility) - option_price
        
        try:
            # Use Brent's method to find implied volatility
            iv = brentq(price_difference, IV_LOWER_BOUND, IV_UPPER_BOUND, maxiter=max_iterations)
            return max(iv, IV_LOWER_BOUND)
        except:
            # Fallback: return lower bound if calculation fails
            return IV_LOWER_BOUND
    
    def _calculate_greeks(self, strike: float, volatility: float) -> Dict[str, float]:
        """Calculate all Greeks for a given strike and volatility"""
        if volatility <= IV_LOWER_BOUND:
            volatility = IV_LOWER_BOUND
        
        d1, d2 = self._calculate_d1_d2(strike, volatility)
        
        # Delta
        call_delta = self._normal_cdf(d1)
        put_delta = call_delta - 1.0
        
        # Gamma
        gamma = self._normal_pdf(d1) / (self.underlying_price * volatility * np.sqrt(self.time_to_expiry))
        
        # Theta (per day)
        theta_common = -self.underlying_price * volatility * self._normal_pdf(d1) / (2 * np.sqrt(self.time_to_expiry))
        
        call_theta = (theta_common - 
                     self.risk_free_rate * strike * np.exp(-self.risk_free_rate * self.time_to_expiry) * self._normal_cdf(d2)) / 365.0
        
        put_theta = (theta_common + 
                    self.risk_free_rate * strike * np.exp(-self.risk_free_rate * self.time_to_expiry) * self._normal_cdf(-d2)) / 365.0
        
        # Vega (per 1% change in volatility)
        vega = self.underlying_price * self._normal_pdf(d1) * np.sqrt(self.time_to_expiry) / 100.0
        
        # Rho (per 1% change in interest rate)
        call_rho = (strike * self.time_to_expiry * np.exp(-self.risk_free_rate * self.time_to_expiry) * 
                   self._normal_cdf(d2)) / 1000.0
        
        put_rho = (-strike * self.time_to_expiry * np.exp(-self.risk_free_rate * self.time_to_expiry) * 
                  self._normal_cdf(-d2)) / 1000.0
        
        return {
            'call_delta': call_delta,
            'put_delta': put_delta,
            'gamma': gamma,
            'call_theta': call_theta,
            'put_theta': put_theta,
            'vega': vega,
            'call_rho': call_rho,
            'put_rho': put_rho,
            'd1': d1,
            'd2': d2
        }
    
    def calculate_option_metrics(self, 
                                strike: float, 
                                call_price: Optional[float] = None,
                                put_price: Optional[float] = None,
                                call_bid: Optional[float] = None,
                                call_ask: Optional[float] = None,
                                put_bid: Optional[float] = None,
                                put_ask: Optional[float] = None) -> Dict[str, Union[float, None]]:
        """
        Calculate IV and Greeks for a specific strike
        
        Args:
            strike: Option strike price
            call_price: Call option last traded price
            put_price: Put option last traded price
            call_bid: Call option bid price
            call_ask: Call option ask price
            put_bid: Put option bid price
            put_ask: Put option ask price
            
        Returns:
            Dictionary with IV and Greeks values
        """
        # Calculate mid-prices
        call_mid = self._calculate_mid_price(call_bid, call_ask, call_price)
        put_mid = self._calculate_mid_price(put_bid, put_ask, put_price)
        
        # Calculate implied volatilities
        call_iv = None
        put_iv = None
        
        if call_mid > 0 and strike > 0:
            call_iv = self._implied_volatility_brent(call_mid, strike, 'CALL')
        
        if put_mid > 0 and strike > 0:
            put_iv = self._implied_volatility_brent(put_mid, strike, 'PUT')
        
        # Use ATM IV if individual IV calculation fails
        if call_iv is None or call_iv <= IV_LOWER_BOUND:
            call_iv = self._implied_volatility_brent(self.atm_call_price, self.atm_strike, 'CALL')
        
        if put_iv is None or put_iv <= IV_LOWER_BOUND:
            put_iv = self._implied_volatility_brent(self.atm_put_price, self.atm_strike, 'PUT')
        
        # Determine which IV to use for Greeks calculation
        if strike >= self.atm_strike:
            strike_iv = call_iv
        else:
            strike_iv = put_iv
        
        # Calculate Greeks
        greeks = self._calculate_greeks(strike, strike_iv)
        
        # Format results according to market source
        if self.try_match_with == TryMatchWith.NSE:
            return {
                'Strike': strike,
                'CallIV': round(call_iv * 100, 2),  # Convert to percentage
                'PutIV': round(put_iv * 100, 2),    # Convert to percentage
                'ImplVol': round(strike_iv * 100, 2),
                'CallDelta': round(greeks['call_delta'], 2),
                'PutDelta': round(greeks['put_delta'], 2),
                'Gamma': round(greeks['gamma'], 4),
                'Theta': round(greeks['call_theta'], 2),  # Using call theta
                'Vega': round(greeks['vega'], 2),
                'RhoCall': round(greeks['call_rho'], 4),
                'RhoPut': round(greeks['put_rho'], 4)
            }
        else:
            return {
                'Strike': strike,
                'ImplVol': round(strike_iv * 100, 2),
                'CallDelta': round(greeks['call_delta'], 2),
                'PutDelta': round(greeks['put_delta'], 2),
                'Gamma': round(greeks['gamma'], 4),
                'Theta': round(greeks['call_theta'], 2),  # Using call theta
                'Vega': round(greeks['vega'], 2),
                'RhoCall': round(greeks['call_rho'], 4),
                'RhoPut': round(greeks['put_rho'], 4)
            }
    
    def validate_results(self, results: Dict) -> bool:
        """Validate calculated results are within reasonable ranges"""
        try:
            # Check IV range (0.1% to 200%)
            iv = results.get('ImplVol', 0) or results.get('CallIV', 0)
            if not (0.1 <= iv <= 200):
                return False
            
            # Check Delta range (-1 to 1)
            call_delta = results.get('CallDelta', 0)
            put_delta = results.get('PutDelta', 0)
            if not (-1 <= call_delta <= 1) or not (-1 <= put_delta <= 1):
                return False
            
            # Check Gamma range (0 to reasonable max)
            gamma = results.get('Gamma', 0)
            if gamma < 0 or gamma > 1:
                return False
            
            # Check Theta range (reasonable negative values)
            theta = results.get('Theta', 0)
            if theta > 0:  # Theta should generally be negative for long options
                return False
            
            return True
        except:
            return False


def create_greeks_calculator(spot_price: float,
                           future_price: float,
                           atm_strike: float,
                           atm_call_price: float,
                           atm_put_price: float,
                           expiry_date: date,
                           expiry_type: str = "WEEKLY",
                           market_source: str = "NSE") -> GreeksCalculator:
    """
    Factory function to create Greeks calculator with proper defaults
    
    Args:
        spot_price: Current spot price
        future_price: Current future price
        atm_strike: ATM strike price
        atm_call_price: ATM call price
        atm_put_price: ATM put price
        expiry_date: Option expiry date
        expiry_type: "WEEKLY" or "MONTHLY"
        market_source: "NSE", "SENSIBULL", or "CUSTOM"
    
    Returns:
        Configured GreeksCalculator instance
    """
    expiry_datetime = datetime(expiry_date.year, expiry_date.month, expiry_date.day, 15, 30, 0)
    
    expiry_type_enum = ExpiryType.WEEKLY if expiry_type.upper() == "WEEKLY" else ExpiryType.MONTHLY
    
    if market_source.upper() == "NSE":
        try_match_with = TryMatchWith.NSE
    elif market_source.upper() == "SENSIBULL":
        try_match_with = TryMatchWith.SENSIBULL
    else:
        try_match_with = TryMatchWith.CUSTOM
    
    return GreeksCalculator(
        spot_price=spot_price,
        future_price=future_price,
        atm_strike=atm_strike,
        atm_call_price=atm_call_price,
        atm_put_price=atm_put_price,
        expiry_datetime=expiry_datetime,
        expiry_type=expiry_type_enum,
        try_match_with=try_match_with,
        day_count_type=DayCountType.CALENDARDAYS
    )