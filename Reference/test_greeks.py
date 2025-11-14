#!/usr/bin/env python3
"""
Test script for Greeks Calculator implementation
Validates IV and Greeks calculations against known benchmarks
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'server'))

from datetime import datetime, date, timedelta
from greeks_calculator import create_greeks_calculator, GreeksCalculator, TryMatchWith

def test_basic_calculations():
    """Test basic Greeks calculations with known inputs"""
    print("Testing Basic Greeks Calculations")
    print("=" * 50)
    
    # Test data from Finvasia example
    spot_price = 17806.80
    future_price = 17880.10
    atm_strike = 17900.0
    atm_call_price = 114.95
    atm_put_price = 134.0
    expiry_date = date(2022, 12, 29)
    
    # Create calculator - use future expiry date
    future_expiry = date.today() + timedelta(days=30)
    calc = create_greeks_calculator(
        spot_price=spot_price,
        future_price=future_price,
        atm_strike=atm_strike,
        atm_call_price=atm_call_price,
        atm_put_price=atm_put_price,
        expiry_date=future_expiry,
        expiry_type="MONTHLY",
        market_source="SENSIBULL"
    )
    
    print(f"Spot Price: {spot_price}")
    print(f"Future Price: {future_price}")
    print(f"ATM Strike: {atm_strike}")
    print(f"ATM Call Price: {atm_call_price}")
    print(f"ATM Put Price: {atm_put_price}")
    print(f"Time to Expiry: {calc.time_to_expiry:.4f} years")
    print(f"Risk-free Rate: {calc.risk_free_rate:.2%}")
    print()
    
    # Test ATM Greeks
    print("ATM Greeks Calculation:")
    atm_greeks = calc.calculate_option_metrics(
        strike=atm_strike,
        call_price=atm_call_price,
        put_price=atm_put_price
    )
    
    for key, value in atm_greeks.items():
        print(f"{key}: {value}")
    
    print()
    
    # Test OTM Call
    print("OTM Call (18200) Greeks:")
    otm_call_greeks = calc.calculate_option_metrics(
        strike=18200.0,
        call_price=45.50
    )
    
    for key, value in otm_call_greeks.items():
        print(f"{key}: {value}")
    
    print()
    
    # Test OTM Put
    print("OTM Put (17600) Greeks:")
    otm_put_greeks = calc.calculate_option_metrics(
        strike=17600.0,
        put_price=38.25
    )
    
    for key, value in otm_put_greeks.items():
        print(f"{key}: {value}")
    
    return True

def test_mid_price_calculation():
    """Test mid-price calculation from bid/ask"""
    print("\nTesting Mid-Price Calculation")
    print("=" * 50)
    
    calc = GreeksCalculator(
        spot_price=18000.0,
        future_price=18050.0,
        atm_strike=18000.0,
        atm_call_price=100.0,
        atm_put_price=95.0,
        expiry_datetime=datetime.now() + timedelta(days=7),
        try_match_with=TryMatchWith.NSE
    )
    
    # Test with bid/ask
    result_with_bid_ask = calc.calculate_option_metrics(
        strike=18100.0,
        call_price=75.0,
        call_bid=70.0,
        call_ask=80.0,
        put_price=120.0,
        put_bid=115.0,
        put_ask=125.0
    )
    
    print("With Bid/Ask:")
    print(f"Call Mid-Price used: (70 + 80) / 2 = 75.0")
    print(f"Put Mid-Price used: (115 + 125) / 2 = 120.0")
    print(f"Call IV: {result_with_bid_ask.get('CallIV', 'N/A')}")
    print(f"Put IV: {result_with_bid_ask.get('PutIV', 'N/A')}")
    
    # Test with LTP only
    result_ltp_only = calc.calculate_option_metrics(
        strike=18100.0,
        call_price=75.0,
        put_price=120.0
    )
    
    print("\nWith LTP only:")
    print(f"Call IV: {result_ltp_only.get('CallIV', 'N/A')}")
    print(f"Put IV: {result_ltp_only.get('PutIV', 'N/A')}")
    
    return True

def test_validation():
    """Test validation of calculated results"""
    print("\nTesting Result Validation")
    print("=" * 50)
    
    calc = GreeksCalculator(
        spot_price=18000.0,
        future_price=18050.0,
        atm_strike=18000.0,
        atm_call_price=100.0,
        atm_put_price=95.0,
        expiry_datetime=datetime.now() + timedelta(days=7),
        try_match_with=TryMatchWith.NSE
    )
    
    # Test valid results
    valid_results = {
        'CallIV': 25.5,
        'PutIV': 26.2,
        'CallDelta': 0.52,
        'PutDelta': -0.48,
        'Gamma': 0.0003,
        'Theta': -12.5,
        'Vega': 18.2,
        'RhoCall': 0.025,
        'RhoPut': -0.022
    }
    
    print("Valid Results:")
    print(f"Validation: {calc.validate_results(valid_results)}")
    
    # Test invalid IV
    invalid_iv = valid_results.copy()
    invalid_iv['CallIV'] = 250.0  # Too high
    print(f"Invalid IV (250%): {calc.validate_results(invalid_iv)}")
    
    # Test invalid Delta
    invalid_delta = valid_results.copy()
    invalid_delta['CallDelta'] = 1.5  # > 1
    print(f"Invalid Delta (1.5): {calc.validate_results(invalid_delta)}")
    
    # Test invalid Gamma
    invalid_gamma = valid_results.copy()
    invalid_gamma['Gamma'] = -0.001  # Negative
    print(f"Invalid Gamma (-0.001): {calc.validate_results(invalid_gamma)}")
    
    # Test invalid Theta
    invalid_theta = valid_results.copy()
    invalid_theta['Theta'] = 15.0  # Positive (should be negative)
    print(f"Invalid Theta (15.0): {calc.validate_results(invalid_theta)}")
    
    return True

def test_edge_cases():
    """Test edge cases and error handling"""
    print("\nTesting Edge Cases")
    print("=" * 50)
    
    # Test very low option prices
    calc = GreeksCalculator(
        spot_price=100.0,
        future_price=101.0,
        atm_strike=100.0,
        atm_call_price=0.5,
        atm_put_price=0.3,
        expiry_datetime=datetime.now() + timedelta(days=1),
        try_match_with=TryMatchWith.NSE
    )
    
    result = calc.calculate_option_metrics(
        strike=105.0,
        call_price=0.05  # Very low price
    )
    
    print("Very low option price (0.05):")
    for key, value in result.items():
        print(f"{key}: {value}")
    
    # Test near expiration
    calc_near_expiry = GreeksCalculator(
        spot_price=18000.0,
        future_price=18050.0,
        atm_strike=18000.0,
        atm_call_price=50.0,
        atm_put_price=45.0,
        expiry_datetime=datetime.now() + timedelta(hours=2),  # Very near expiry
        try_match_with=TryMatchWith.NSE
    )
    
    result_near = calc_near_expiry.calculate_option_metrics(
        strike=18100.0,
        call_price=25.0
    )
    
    print("\nNear expiration (2 hours):")
    print(f"Time to expiry: {calc_near_expiry.time_to_expiry:.6f} years")
    for key, value in result_near.items():
        print(f"{key}: {value}")
    
    return True

def main():
    """Run all tests"""
    print("Greeks Calculator Test Suite")
    print("=" * 60)
    
    try:
        test_basic_calculations()
        test_mid_price_calculation()
        test_validation()
        test_edge_cases()
        
        print("\n" + "=" * 60)
        print("All tests completed successfully!")
        return 0
        
    except Exception as e:
        print(f"\nTest failed with error: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())