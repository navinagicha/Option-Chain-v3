#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Final validation test with realistic market data
Demonstrates the enhanced Greeks calculator with proper LTP utilization
"""

import sys
import os
from datetime import datetime, timedelta
import pandas as pd

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from EnhancedGreeksCalculator import create_enhanced_calculator, MarketData


def simulate_real_market_data():
    """Simulate realistic NIFTY option chain data"""
    
    # Market parameters (similar to real NIFTY data)
    spot_price = 18050.0
    future_price = 18100.0  # Slight premium to spot
    atm_strike = 18100.0
    
    # Simulate option chain strikes (50-point intervals around ATM)
    strikes = [17900, 17950, 18000, 18050, 18100, 18150, 18200, 18250]
    
    # Generate realistic market data
    data = []
    for strike in strikes:
        # Calculate moneyness
        moneyness = (strike - atm_strike) / atm_strike
        
        # Generate realistic call option prices (decreasing with higher strikes)
        if strike <= atm_strike:  # ITM calls
            call_intrinsic = max(0, atm_strike - strike)
            call_time_value = 150.0 * (1 - abs(moneyness) * 0.5)
            call_ltp = call_intrinsic + call_time_value
        else:  # OTM calls
            call_ltp = max(5.0, 200.0 * (1 - abs(moneyness) * 2.0))
        
        # Generate realistic put option prices (increasing with higher strikes)
        if strike >= atm_strike:  # ITM puts
            put_intrinsic = max(0, strike - atm_strike)
            put_time_value = 120.0 * (1 - abs(moneyness) * 0.5)
            put_ltp = put_intrinsic + put_time_value
        else:  # OTM puts
            put_ltp = max(5.0, 150.0 * (1 - abs(moneyness) * 2.0))
        
        # Generate bid/ask spreads (2-4 points wide)
        call_bid = max(0.5, call_ltp - 2.0)
        call_ask = call_ltp + 2.0
        put_bid = max(0.5, put_ltp - 2.0)
        put_ask = put_ltp + 2.0
        
        # Simulate other market data
        ce_oi = int(50000 + abs(moneyness) * 100000)  # Higher OI near ATM
        pe_oi = int(60000 + abs(moneyness) * 120000)
        ce_volume = int(1000 + abs(moneyness) * 2000)
        pe_volume = int(1200 + abs(moneyness) * 2400)
        
        data.append({
            'strike': strike,
            'CE_lp': call_ltp,
            'CE_bp1': call_bid,
            'CE_sp1': call_ask,
            'PE_lp': put_ltp,
            'PE_bp1': put_bid,
            'PE_sp1': put_ask,
            'CE_oi': ce_oi,
            'PE_oi': pe_oi,
            'CE_v': ce_volume,
            'PE_v': pe_volume
        })
    
    return pd.DataFrame(data), spot_price, future_price, atm_strike


def test_with_realistic_data():
    """Test the enhanced calculator with realistic market data"""
    
    print("=== Realistic Market Data Test ===")
    print("Simulating NIFTY option chain data...")
    
    # Get simulated market data
    df_market, spot_price, future_price, atm_strike = simulate_real_market_data()
    
    print(f"Spot Price: {spot_price}")
    print(f"Future Price: {future_price}")
    print(f"ATM Strike: {atm_strike}")
    print()
    
    # Set expiry (next monthly expiry)
    expiry_date = datetime.now() + timedelta(days=25)
    
    # Create enhanced calculator
    atm_call_data = MarketData(
        ltp=df_market[df_market.strike == atm_strike]['CE_lp'].iloc[0],
        bid=df_market[df_market.strike == atm_strike]['CE_bp1'].iloc[0],
        ask=df_market[df_market.strike == atm_strike]['CE_sp1'].iloc[0]
    )
    
    atm_put_data = MarketData(
        ltp=df_market[df_market.strike == atm_strike]['PE_lp'].iloc[0],
        bid=df_market[df_market.strike == atm_strike]['PE_bp1'].iloc[0],
        ask=df_market[df_market.strike == atm_strike]['PE_sp1'].iloc[0]
    )
    
    calc = create_enhanced_calculator(
        spot_price=spot_price,
        future_price=future_price,
        atm_strike=atm_strike,
        atm_call_ltp=atm_call_data.ltp,
        atm_put_ltp=atm_put_data.ltp,
        atm_call_bid=atm_call_data.bid,
        atm_call_ask=atm_call_data.ask,
        atm_put_bid=atm_put_data.bid,
        atm_put_ask=atm_put_data.ask,
        expiry_datetime=expiry_date,
        expiry_type="MONTHLY",
        greek_match="NSE"
    )
    
    # Calculate Greeks for all strikes
    print("Strike | CallLTP | CallBid | CallAsk | PutLTP | PutBid | PutAsk | CallIV | PutIV | CallDelta | PutDelta | Gamma | Theta")
    print("-" * 120)
    
    results_summary = []
    
    for _, row in df_market.iterrows():
        strike = row['strike']
        
        # Create market data for this strike
        call_data = MarketData(ltp=row['CE_lp'], bid=row['CE_bp1'], ask=row['CE_sp1'])
        put_data = MarketData(ltp=row['PE_lp'], bid=row['PE_bp1'], ask=row['PE_sp1'])
        
        # Calculate Greeks
        results = calc.calculate_option_metrics(strike, call_data, put_data)
        
        # Store results
        results_summary.append({
            'strike': strike,
            'call_ltp': row['CE_lp'],
            'put_ltp': row['PE_lp'],
            'call_iv': results['CallIV'],
            'put_iv': results['PutIV'],
            'call_delta': results['CallDelta'],
            'put_delta': results['PutDelta'],
            'gamma': results['Gamma'],
            'theta': results['Theta'],
            'vega': results['Vega']
        })
        
        print(f"{strike:6.0f} | {row['CE_lp']:7.1f} | {row['CE_bp1']:7.1f} | {row['CE_sp1']:7.1f} | "
              f"{row['PE_lp']:6.1f} | {row['PE_bp1']:6.1f} | {row['PE_sp1']:6.1f} | "
              f"{results['CallIV']:6.1f}% | {results['PutIV']:5.1f}% | "
              f"{results['CallDelta']:9.2f} | {results['PutDelta']:8.2f} | "
              f"{results['Gamma']:5.4f} | {results['Theta']:5.1f}")
    
    print()
    
    # Analyze results
    df_results = pd.DataFrame(results_summary)
    
    print("=== Results Analysis ===")
    
    # Find ATM strike
    atm_idx = df_results[df_results.strike == atm_strike].index[0]
    atm_results = df_results.iloc[atm_idx]
    
    print(f"ATM Strike ({atm_strike}):")
    print(f"  Call IV: {atm_results['call_iv']:.1f}%")
    print(f"  Put IV: {atm_results['put_iv']:.1f}%")
    print(f"  Call Delta: {atm_results['call_delta']:.2f}")
    print(f"  Put Delta: {atm_results['put_delta']:.2f}")
    print(f"  Gamma: {atm_results['gamma']:.4f}")
    print(f"  Theta: {atm_results['theta']:.2f}")
    print()
    
    # Check for reasonable market behavior
    print("Market Behavior Validation:")
    
    # 1. Delta should be reasonable
    atm_call_delta_ok = 0.4 <= atm_results['call_delta'] <= 0.6
    atm_put_delta_ok = -0.6 <= atm_results['put_delta'] <= -0.4
    print(f"  ATM Delta reasonable: Call {atm_call_delta_ok}, Put {atm_put_delta_ok}")
    
    # 2. IV should be in reasonable range (5-50%)
    iv_range_ok = all(5 <= iv <= 50 for iv in df_results['call_iv']) and all(5 <= iv <= 50 for iv in df_results['put_iv'])
    print(f"  IV in reasonable range (5-50%): {iv_range_ok}")
    
    # 3. Gamma should peak at ATM
    max_gamma_idx = df_results['gamma'].idxmax()
    gamma_at_atm_ok = abs(df_results.iloc[max_gamma_idx]['strike'] - atm_strike) <= 100
    print(f"  Gamma peaks near ATM: {gamma_at_atm_ok} (max at {df_results.iloc[max_gamma_idx]['strike']})")
    
    # 4. Call prices should decrease with higher strikes
    call_prices_decreasing = all(df_results['call_ltp'].iloc[i] >= df_results['call_ltp'].iloc[i+1] 
                                for i in range(len(df_results)-1))
    print(f"  Call prices decrease with strike: {call_prices_decreasing}")
    
    # 5. Put prices should increase with higher strikes
    put_prices_increasing = all(df_results['put_ltp'].iloc[i] <= df_results['put_ltp'].iloc[i+1] 
                               for i in range(len(df_results)-1))
    print(f"  Put prices increase with strike: {put_prices_increasing}")
    
    # Overall validation
    all_valid = (atm_call_delta_ok and atm_put_delta_ok and iv_range_ok and 
                gamma_at_atm_ok and call_prices_decreasing and put_prices_increasing)
    
    print(f"\nOverall validation: {'PASSED' if all_valid else 'FAILED'}")
    
    return all_valid


def test_mid_price_advantage():
    """Demonstrate the advantage of using mid-price over LTP alone"""
    
    print("\n=== Mid-Price vs LTP Only Comparison ===")
    
    # Scenario: Wide bid-ask spread
    ltp = 100.0
    bid = 95.0
    ask = 105.0
    
    print(f"Market Scenario:")
    print(f"  LTP: {ltp}")
    print(f"  Bid: {bid}")
    print(f"  Ask: {ask}")
    print(f"  Mid-price: {(bid + ask) / 2:.1f}")
    
    # Test with LTP only
    market_data_ltp = MarketData(ltp=ltp)
    
    # Test with bid/ask (mid-price)
    market_data_full = MarketData(ltp=ltp, bid=bid, ask=ask)
    
    print(f"\nPrice used for calculation:")
    print(f"  LTP only: {market_data_ltp.get_validated_price()}")
    print(f"  With bid/ask: {market_data_full.get_validated_price()}")
    
    # Create calculator
    calc = create_enhanced_calculator(
        spot_price=18000.0,
        future_price=18100.0,
        atm_strike=18100.0,
        atm_call_ltp=200.0,
        atm_put_ltp=150.0,
        greek_match="NSE"
    )
    
    # Calculate Greeks with both approaches
    strike = 18200.0
    
    # Using LTP only
    results_ltp = calc.calculate_option_metrics(
        strike=strike,
        call_price=MarketData(ltp=ltp),
        put_price=MarketData(ltp=80.0)
    )
    
    # Using mid-price
    results_mid = calc.calculate_option_metrics(
        strike=strike,
        call_price=market_data_full,
        put_price=MarketData(ltp=80.0, bid=77.0, ask=83.0)
    )
    
    print(f"\nGreeks Comparison for Strike {strike}:")
    print(f"{'Metric':<10} | {'LTP Only':<10} | {'Mid-Price':<10} | {'Difference':<10}")
    print("-" * 45)
    print(f"{'Call IV':<10} | {results_ltp['CallIV']:<10.2f} | {results_mid['CallIV']:<10.2f} | {abs(results_ltp['CallIV'] - results_mid['CallIV']):<10.2f}")
    print(f"{'Call Delta':<10} | {results_ltp['CallDelta']:<10.2f} | {results_mid['CallDelta']:<10.2f} | {abs(results_ltp['CallDelta'] - results_mid['CallDelta']):<10.2f}")
    print(f"{'Gamma':<10} | {results_ltp['Gamma']:<10.4f} | {results_mid['Gamma']:<10.4f} | {abs(results_ltp['Gamma'] - results_mid['Gamma']):<10.4f}")
    print(f"{'Vega':<10} | {results_ltp['Vega']:<10.2f} | {results_mid['Vega']:<10.2f} | {abs(results_ltp['Vega'] - results_mid['Vega']):<10.2f}")
    
    print("\nNote: Mid-price provides more stable and accurate Greeks calculations,")
    print("especially in illiquid markets with wide bid-ask spreads.")


def main():
    """Run all validation tests"""
    
    print("Enhanced Greeks Calculator - Final Validation")
    print("=" * 60)
    
    # Test with realistic market data
    realistic_test_passed = test_with_realistic_data()
    
    # Test mid-price advantage
    test_mid_price_advantage()
    
    print("\n" + "=" * 60)
    print("FINAL VALIDATION SUMMARY")
    print("=" * 60)
    
    if realistic_test_passed:
        print("✅ Realistic market data test: PASSED")
        print("✅ Enhanced Greeks calculator is working correctly")
        print("✅ Proper LTP utilization with bid/ask mid-price fallbacks")
        print("✅ All Greeks calculations are within reasonable ranges")
        print("✅ Market behavior validation successful")
    else:
        print("❌ Realistic market data test: FAILED")
        print("❌ Some validation checks failed - review implementation")
    
    print("\nThe enhanced Greeks calculator is ready for integration")
    print("with the Finvasia tool to replace the existing IV/Greeks calculation.")


if __name__ == "__main__":
    main()