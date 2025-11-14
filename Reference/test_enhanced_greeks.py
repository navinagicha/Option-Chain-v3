#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Comprehensive test suite for EnhancedGreeksCalculator
Tests LTP utilization, bid/ask mid-price calculation, and validation systems
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from datetime import datetime, timedelta
from EnhancedGreeksCalculator import create_enhanced_calculator, MarketData
import numpy as np


def test_basic_calculation():
    """Test basic Greeks calculation with LTP data"""
    print("=== Test 1: Basic Calculation with LTP ===")
    
    # Market data
    spot_price = 18000.0
    future_price = 18100.0
    atm_strike = 18100.0
    atm_call_ltp = 200.0
    atm_put_ltp = 150.0
    
    # Create calculator
    calc = create_enhanced_calculator(
        spot_price=spot_price,
        future_price=future_price,
        atm_strike=atm_strike,
        atm_call_ltp=atm_call_ltp,
        atm_put_ltp=atm_put_ltp,
        expiry_type="MONTHLY",
        greek_match="NSE"
    )
    
    # Create market data for test strikes
    call_data = MarketData(ltp=180.0)
    put_data = MarketData(ltp=120.0)
    
    # Calculate Greeks
    results = calc.calculate_option_metrics(
        strike=18200.0,
        call_price=call_data,
        put_price=put_data
    )
    
    print(f"Strike: {results['Strike']}")
    print(f"Call IV: {results['CallIV']}%")
    print(f"Put IV: {results['PutIV']}%")
    print(f"Strike IV: {results['ImplVol']}%")
    print(f"Call Delta: {results['CallDelta']}")
    print(f"Put Delta: {results['PutDelta']}")
    print(f"Gamma: {results['Gamma']}")
    print(f"Theta: {results['Theta']}")
    print(f"Vega: {results['Vega']}")
    print(f"Validation: {'PASSED' if calc.validate_greeks(results) else 'FAILED'}")
    print()


def test_mid_price_calculation():
    """Test bid/ask mid-price calculation with LTP fallback"""
    print("=== Test 2: Mid-Price Calculation ===")
    
    # Test case 1: Both bid and ask available
    market_data1 = MarketData(ltp=100.0, bid=98.0, ask=102.0)
    print(f"LTP: {market_data1.ltp}, Bid: {market_data1.bid}, Ask: {market_data1.ask}")
    print(f"Mid-price: {market_data1.get_mid_price()}")
    print(f"Validated price: {market_data1.get_validated_price()}")
    
    # Test case 2: Only bid available (ask is None)
    market_data2 = MarketData(ltp=100.0, bid=98.0, ask=None)
    print(f"LTP: {market_data2.ltp}, Bid: {market_data2.bid}, Ask: {market_data2.ask}")
    print(f"Mid-price: {market_data2.get_mid_price()}")
    
    # Test case 3: Only ask available (bid is None)
    market_data3 = MarketData(ltp=100.0, bid=None, ask=102.0)
    print(f"LTP: {market_data3.ltp}, Bid: {market_data3.bid}, Ask: {market_data3.ask}")
    print(f"Mid-price: {market_data3.get_mid_price()}")
    
    # Test case 4: Bid/ask with zero values (should fallback to LTP)
    market_data4 = MarketData(ltp=100.0, bid=0.0, ask=0.0)
    print(f"LTP: {market_data4.ltp}, Bid: {market_data4.bid}, Ask: {market_data4.ask}")
    print(f"Mid-price: {market_data4.get_mid_price()}")
    
    # Test case 5: Negative price validation
    market_data5 = MarketData(ltp=-10.0)
    print(f"LTP: {market_data5.ltp}")
    print(f"Validated price: {market_data5.get_validated_price()}")
    print()


def test_validation_system():
    """Test the validation system for reasonable value ranges"""
    print("=== Test 3: Validation System ===")
    
    calc = create_enhanced_calculator(
        spot_price=18000.0,
        future_price=18100.0,
        atm_strike=18100.0,
        atm_call_ltp=200.0,
        atm_put_ltp=150.0,
        greek_match="NSE"
    )
    
    # Test valid Greeks
    valid_greeks = {
        'CallDelta': 0.5,
        'PutDelta': -0.5,
        'Gamma': 0.0001,
        'Theta': -2.5,
        'Vega': 15.0,
        'ImplVol': 25.0
    }
    print(f"Valid Greeks validation: {calc.validate_greeks(valid_greeks)}")
    
    # Test invalid Delta (out of range)
    invalid_delta = valid_greeks.copy()
    invalid_delta['CallDelta'] = 1.5
    print(f"Invalid Delta validation: {calc.validate_greeks(invalid_delta)}")
    
    # Test invalid Gamma (negative)
    invalid_gamma = valid_greeks.copy()
    invalid_gamma['Gamma'] = -0.0001
    print(f"Invalid Gamma validation: {calc.validate_greeks(invalid_gamma)}")
    
    # Test invalid IV (too high)
    invalid_iv = valid_greeks.copy()
    invalid_iv['ImplVol'] = 250.0
    print(f"Invalid IV validation: {calc.validate_greeks(invalid_iv)}")
    print()


def test_edge_cases():
    """Test edge cases and error handling"""
    print("=== Test 4: Edge Cases ===")
    
    # Test with zero prices
    calc = create_enhanced_calculator(
        spot_price=18000.0,
        future_price=18100.0,
        atm_strike=18100.0,
        atm_call_ltp=0.0,
        atm_put_ltp=0.0,
        greek_match="NSE"
    )
    
    call_data = MarketData(ltp=0.0)
    put_data = MarketData(ltp=0.0)
    
    results = calc.calculate_option_metrics(
        strike=18200.0,
        call_price=call_data,
        put_price=put_data
    )
    
    print(f"Zero price results - IV: {results['ImplVol']}%, CallDelta: {results['CallDelta']}")
    
    # Test with very high volatility
    calc_high_vol = create_enhanced_calculator(
        spot_price=18000.0,
        future_price=18100.0,
        atm_strike=18100.0,
        atm_call_ltp=2000.0,  # Very high price
        atm_put_ltp=1500.0,
        greek_match="NSE"
    )
    
    results_high = calc_high_vol.calculate_option_metrics(
        strike=18200.0,
        call_price=MarketData(ltp=1800.0),
        put_price=MarketData(ltp=1200.0)
    )
    
    print(f"High volatility results - IV: {results_high['ImplVol']}%, CallDelta: {results_high['CallDelta']}")
    
    # Test with very low time to expiry
    near_expiry = datetime.now() + timedelta(hours=1)
    calc_near_expiry = create_enhanced_calculator(
        spot_price=18000.0,
        future_price=18100.0,
        atm_strike=18100.0,
        atm_call_ltp=200.0,
        atm_put_ltp=150.0,
        expiry_datetime=near_expiry,
        greek_match="NSE"
    )
    
    results_near = calc_near_expiry.calculate_option_metrics(
        strike=18200.0,
        call_price=MarketData(ltp=180.0),
        put_price=MarketData(ltp=120.0)
    )
    
    print(f"Near expiry results - IV: {results_near['ImplVol']}%, CallDelta: {results_near['CallDelta']}")
    print()


def test_integration_with_finvasia_format():
    """Test integration with existing Finvasia data format"""
    print("=== Test 5: Finvasia Integration ===")
    
    # Simulate Finvasia option chain data
    spot_price = 18000.0
    future_price = 18100.0
    atm_strike = 18100.0
    
    # Simulate market data with bid/ask (as would come from Finvasia)
    strikes = [17800, 17900, 18000, 18100, 18200, 18300, 18400]
    
    calc = create_enhanced_calculator(
        spot_price=spot_price,
        future_price=future_price,
        atm_strike=atm_strike,
        atm_call_ltp=250.0,
        atm_put_ltp=180.0,
        atm_call_bid=248.0,
        atm_call_ask=252.0,
        atm_put_bid=178.0,
        atm_put_ask=182.0,
        greek_match="NSE"
    )
    
    print("Strike | CallLTP | CallBid | CallAsk | CallIV | CallDelta | PutIV | PutDelta | Gamma")
    print("-" * 85)
    
    for strike in strikes:
        # Simulate different market data for each strike
        call_ltp = max(10.0, atm_strike - strike + 200.0)  # Rough approximation
        put_ltp = max(10.0, strike - atm_strike + 150.0)
        call_bid = call_ltp - 2.0
        call_ask = call_ltp + 2.0
        put_bid = put_ltp - 2.0
        put_ask = put_ltp + 2.0
        
        call_data = MarketData(ltp=call_ltp, bid=call_bid, ask=call_ask)
        put_data = MarketData(ltp=put_ltp, bid=put_bid, ask=put_ask)
        
        results = calc.calculate_option_metrics(strike, call_data, put_data)
        
        print(f"{strike:6d} | {call_ltp:7.1f} | {call_bid:7.1f} | {call_ask:7.1f} | "
              f"{results['CallIV']:6.1f}% | {results['CallDelta']:9.2f} | "
              f"{results['PutIV']:5.1f}% | {results['PutDelta']:8.2f} | {results['Gamma']:5.4f}")
    
    print()


def test_comparison_with_original():
    """Compare results with original GetIVGreeks implementation"""
    print("=== Test 6: Comparison with Original ===")
    
    try:
        from GetIVGreeks import CalcIvGreeks, DayCountType, ExpType, TryMatchWith
        
        # Test parameters
        spot_price = 18000.0
        future_price = 18100.0
        atm_strike = 18100.0
        atm_call_price = 200.0
        atm_put_price = 150.0
        
        # Original calculator
        expiry = datetime.now() + timedelta(days=30)
        original_calc = CalcIvGreeks(
            SpotPrice=spot_price,
            FuturePrice=future_price,
            AtmStrike=atm_strike,
            AtmStrikeCallPrice=atm_call_price,
            AtmStrikePutPrice=atm_put_price,
            ExpiryDateTime=expiry,
            ExpiryDateType=ExpType.MONTHLY,
            FromDateTime=datetime.now(),
            tryMatchWith=TryMatchWith.NSE,
            dayCountType=DayCountType.CALENDARDAYS
        )
        
        # Enhanced calculator
        enhanced_calc = create_enhanced_calculator(
            spot_price=spot_price,
            future_price=future_price,
            atm_strike=atm_strike,
            atm_call_ltp=atm_call_price,
            atm_put_ltp=atm_put_price,
            greek_match="NSE"
        )
        
        # Test strike
        test_strike = 18200.0
        test_call_price = 180.0
        test_put_price = 120.0
        
        # Original results
        original_results = original_calc.GetImpVolAndGreeks(
            StrikePrice=test_strike,
            StrikeCallPrice=test_call_price,
            StrikePutPrice=test_put_price
        )
        
        # Enhanced results
        enhanced_results = enhanced_calc.calculate_option_metrics(
            strike=test_strike,
            call_price=MarketData(ltp=test_call_price),
            put_price=MarketData(ltp=test_put_price)
        )
        
        print("Metric      | Original | Enhanced | Difference")
        print("-" * 45)
        print(f"{'ImplVol':11s} | {original_results['ImplVol']:8.2f} | {enhanced_results['ImplVol']:8.2f} | {abs(original_results['ImplVol'] - enhanced_results['ImplVol']):8.2f}")
        print(f"{'CallDelta':11s} | {original_results['CallDelta']:8.2f} | {enhanced_results['CallDelta']:8.2f} | {abs(original_results['CallDelta'] - enhanced_results['CallDelta']):8.2f}")
        print(f"{'PutDelta':11s} | {original_results['PutDelta']:8.2f} | {enhanced_results['PutDelta']:8.2f} | {abs(original_results['PutDelta'] - enhanced_results['PutDelta']):8.2f}")
        print(f"{'Gamma':11s} | {original_results['Gamma']:8.4f} | {enhanced_results['Gamma']:8.4f} | {abs(original_results['Gamma'] - enhanced_results['Gamma']):8.4f}")
        print(f"{'Theta':11s} | {original_results['Theta']:8.2f} | {enhanced_results['Theta']:8.2f} | {abs(original_results['Theta'] - enhanced_results['Theta']):8.2f}")
        print(f"{'Vega':11s} | {original_results['Vega']:8.2f} | {enhanced_results['Vega']:8.2f} | {abs(original_results['Vega'] - enhanced_results['Vega']):8.2f}")
        
    except ImportError as e:
        print(f"Could not import original GetIVGreeks: {e}")
        print("Skipping comparison test")
    
    print()


def main():
    """Run all tests"""
    print("Enhanced Greeks Calculator Test Suite")
    print("=" * 50)
    
    test_basic_calculation()
    test_mid_price_calculation()
    test_validation_system()
    test_edge_cases()
    test_integration_with_finvasia_format()
    test_comparison_with_original()
    
    print("Test suite completed!")


if __name__ == "__main__":
    main()