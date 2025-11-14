# Enhanced Greeks Calculator Integration for Finvasia Tool
# Integration script to replace existing IV/Greeks calculation with enhanced version

import sys
import os
from datetime import datetime

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def integrate_enhanced_greeks():
    """
    Integration function to modify Finvasia_Core_V3_002.py to use enhanced Greeks calculator
    """
    
    # Read the original file
    original_file = "d:/2 Stock/Backtesting/V2/Option Chain v3/finvasia tool/Finvasia_Core_V3_002.py"
    
    with open(original_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Find the sections where Greeks are calculated and replace with enhanced version
    # This is a simplified integration - in practice, you'd need to modify the actual calculation sections
    
    # Add import for enhanced calculator
    import_section = """try:
    from EnhancedGreeksCalculator import create_enhanced_calculator, MarketData
    ENHANCED_GREEKS_AVAILABLE = True
except ImportError:
    ENHANCED_GREEKS_AVAILABLE = False
"""
    
    # Find the import section and add our enhanced calculator
    if "from GetIVGreeks import" in content:
        # Add after existing GetIVGreeks import
        content = content.replace(
            "from GetIVGreeks import DayCountType, ExpType, TryMatchWith, CalcIvGreeks",
            "from GetIVGreeks import DayCountType, ExpType, TryMatchWith, CalcIvGreeks\n" + import_section
        )
    
    # Create a modified version that uses enhanced calculator
    enhanced_integration_code = '''
# Enhanced Greeks calculation function
def calculate_enhanced_greeks(df_oc_pro, SpotPrice, FuturePrice, AtmStrike, AtmStrikeCallPrice, AtmStrikePutPrice, 
                             ExpiryDateTime, ExpiryDateType, FromDateTime, GreekMatch):
    """
    Enhanced Greeks calculation with proper LTP utilization and bid/ask mid-price fallbacks
    """
    try:
        # Determine Greek match type
        if GreekMatch == "SENSIBULL":
            tryMatchWith = TryMatchWith.SENSIBULL
        else:
            tryMatchWith = TryMatchWith.NSE
        
        dayCountType = DayCountType.CALENDARDAYS
        
        # Extract bid/ask data where available
        atm_call_bid = None
        atm_call_ask = None
        atm_put_bid = None
        atm_put_ask = None
        
        # Try to get bid/ask data for ATM strike
        try:
            atm_row = df_oc_pro[df_oc_pro.strike == AtmStrike].iloc[0]
            if 'CE_bp1' in atm_row and str(atm_row['CE_bp1']) != "-":
                atm_call_bid = float(atm_row['CE_bp1'])
            if 'CE_sp1' in atm_row and str(atm_row['CE_sp1']) != "-":
                atm_call_ask = float(atm_row['CE_sp1'])
            if 'PE_bp1' in atm_row and str(atm_row['PE_bp1']) != "-":
                atm_put_bid = float(atm_row['PE_bp1'])
            if 'PE_sp1' in atm_row and str(atm_row['PE_sp1']) != "-":
                atm_put_ask = float(atm_row['PE_sp1'])
        except:
            pass  # Use None values if bid/ask data not available
        
        # Create enhanced calculator
        calc = create_enhanced_calculator(
            spot_price=SpotPrice,
            future_price=FuturePrice,
            atm_strike=AtmStrike,
            atm_call_ltp=AtmStrikeCallPrice,
            atm_put_ltp=AtmStrikePutPrice,
            atm_call_bid=atm_call_bid,
            atm_call_ask=atm_call_ask,
            atm_put_bid=atm_put_bid,
            atm_put_ask=atm_put_ask,
            expiry_datetime=ExpiryDateTime,
            expiry_type=ExpiryDateType.name,
            from_datetime=FromDateTime,
            greek_match=GreekMatch
        )
        
        # Calculate Greeks for each strike
        for ind in df_oc_pro.index:
            StrikePrice = convert_to_float(df_oc_pro['strike'][ind])
            
            # Get LTP data
            StrikeCallPrice = convert_to_float(df_oc_pro['CE_lp'][ind])
            StrikePutPrice = convert_to_float(df_oc_pro['PE_lp'][ind])
            
            # Get bid/ask data if available
            call_bid = None
            call_ask = None
            put_bid = None
            put_ask = None
            
            try:
                if 'CE_bp1' in df_oc_pro.columns and str(df_oc_pro.loc[ind, 'CE_bp1']) != "-":
                    call_bid = float(df_oc_pro.loc[ind, 'CE_bp1'])
                if 'CE_sp1' in df_oc_pro.columns and str(df_oc_pro.loc[ind, 'CE_sp1']) != "-":
                    call_ask = float(df_oc_pro.loc[ind, 'CE_sp1'])
                if 'PE_bp1' in df_oc_pro.columns and str(df_oc_pro.loc[ind, 'PE_bp1']) != "-":
                    put_bid = float(df_oc_pro.loc[ind, 'PE_bp1'])
                if 'PE_sp1' in df_oc_pro.columns and str(df_oc_pro.loc[ind, 'PE_sp1']) != "-":
                    put_ask = float(df_oc_pro.loc[ind, 'PE_sp1'])
            except:
                pass
            
            # Create market data objects
            call_data = MarketData(ltp=StrikeCallPrice, bid=call_bid, ask=call_ask)
            put_data = MarketData(ltp=StrikePutPrice, bid=put_bid, ask=put_ask)
            
            # Calculate enhanced Greeks
            Greeks = calc.calculate_option_metrics(
                strike=StrikePrice,
                call_price=call_data,
                put_price=put_data
            )
            
            # Apply results to dataframe
            df_oc_pro.loc[ind, 'CE_Delta'] = round(Greeks['CallDelta'], 2)
            df_oc_pro.loc[ind, 'CE_Gamma'] = round(Greeks['Gamma'], 4)
            df_oc_pro.loc[ind, 'CE_Theta'] = round(Greeks['Theta'], 2)
            df_oc_pro.loc[ind, 'CE_Vega'] = round(Greeks['Vega'], 2)
            df_oc_pro.loc[ind, 'CE_Rho'] = round(Greeks['RhoCall'], 4)
            
            df_oc_pro.loc[ind, 'PE_Delta'] = round(Greeks['PutDelta'], 2)
            df_oc_pro.loc[ind, 'PE_Gamma'] = round(Greeks['Gamma'], 4)
            df_oc_pro.loc[ind, 'PE_Theta'] = round(Greeks['Theta'], 2)
            df_oc_pro.loc[ind, 'PE_Vega'] = round(Greeks['Vega'], 2)
            df_oc_pro.loc[ind, 'PE_Rho'] = round(Greeks['RhoPut'], 4)
            
            # Set IV values based on Greek match type
            if GreekMatch == "NSE":
                df_oc_pro.loc[ind, 'CE_IV'] = round(Greeks['CallIV'], 2)
                df_oc_pro.loc[ind, 'PE_IV'] = round(Greeks['PutIV'], 2)
            else:
                df_oc_pro.loc[ind, 'CE_IV'] = round(Greeks['ImplVol'], 2)
                df_oc_pro.loc[ind, 'PE_IV'] = round(Greeks['ImplVol'], 2)
            
            # Add validation warning if needed
            if 'ValidationWarning' in Greeks:
                print(f"Warning: Greeks validation failed for strike {StrikePrice}: {Greeks['ValidationWarning']}")
        
        return True, df_oc_pro
        
    except Exception as e:
        print(f"Enhanced Greeks calculation failed: {e}")
        return False, None
'''
    
    return enhanced_integration_code


def create_integration_example():
    """
    Create an example showing how to integrate the enhanced calculator
    """
    
    example_code = '''
# Example integration for Finvasia_Core_V3_002.py

def enhanced_greeks_calculation_example(df_oc_pro, SpotPrice, FuturePrice, AtmStrike, 
                                        AtmStrikeCallPrice, AtmStrikePutPrice, 
                                        ExpiryDateTime, ExpiryDateType, FromDateTime, 
                                        GreekMatch, tryMatchWith, dayCountType):
    """
    Example of how to integrate enhanced Greeks calculator into existing code
    """
    
    # Try enhanced calculator first
    if ENHANCED_GREEKS_AVAILABLE:
        success, enhanced_results = calculate_enhanced_greeks(
            df_oc_pro=df_oc_pro,
            SpotPrice=SpotPrice,
            FuturePrice=FuturePrice,
            AtmStrike=AtmStrike,
            AtmStrikeCallPrice=AtmStrikeCallPrice,
            AtmStrikePutPrice=AtmStrikePutPrice,
            ExpiryDateTime=ExpiryDateTime,
            ExpiryDateType=ExpiryDateType,
            FromDateTime=FromDateTime,
            GreekMatch=GreekMatch
        )
        
        if success:
            print("Using enhanced Greeks calculator with proper LTP utilization")
            return enhanced_results
        else:
            print("Enhanced calculator failed, falling back to original")
    
    # Fallback to original implementation
    print("Using original GetIVGreeks implementation")
    
    # Original implementation code here...
    IvGreeks = CalcIvGreeks(
        SpotPrice=SpotPrice,
        FuturePrice=FuturePrice,
        AtmStrike=AtmStrike,
        AtmStrikeCallPrice=AtmStrikeCallPrice,
        AtmStrikePutPrice=AtmStrikePutPrice,
        ExpiryDateTime=ExpiryDateTime,
        ExpiryDateType=ExpiryDateType,
        FromDateTime=FromDateTime,
        tryMatchWith=tryMatchWith,
        dayCountType=dayCountType
    )
    
    # ... rest of original implementation
    return df_oc_pro
'''
    
    return example_code


if __name__ == "__main__":
    print("Enhanced Greeks Calculator Integration for Finvasia Tool")
    print("=" * 60)
    
    # Generate integration code
    integration_code = integrate_enhanced_greeks()
    example_code = create_integration_example()
    
    # Save integration code
    with open("d:/2 Stock/Backtesting/V2/Option Chain v3/Finvasia_Integration_Code.py", "w") as f:
        f.write(integration_code)
        f.write("\n\n")
        f.write(example_code)
    
    print("Integration code generated successfully!")
    print("Files created:")
    print("- EnhancedGreeksCalculator.py: Enhanced calculator implementation")
    print("- test_enhanced_greeks.py: Comprehensive test suite")
    print("- Finvasia_Integration_Code.py: Integration code and examples")
    print()
    print("To integrate with Finvasia_Core_V3_002.py:")
    print("1. Add the import statement for EnhancedGreeksCalculator")
    print("2. Replace the Greeks calculation sections with the enhanced version")
    print("3. Ensure bid/ask data is properly extracted and passed to the calculator")
    print("4. Test with real market data to validate results")