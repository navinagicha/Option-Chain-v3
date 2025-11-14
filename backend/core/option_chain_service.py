import json
import os
import time
from datetime import datetime, date, timedelta
from typing import List, Dict, Optional

import numpy as np
import pandas as pd
import requests
import pyotp
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

try:
    from NorenRestApiPy.NorenApi import NorenApi
except Exception:
    NorenApi = None

try:
    from GetIVGreeks import DayCountType, ExpType, TryMatchWith, CalcIvGreeks  # type: ignore
except Exception:
    DayCountType = ExpType = TryMatchWith = CalcIvGreeks = None

# Import our custom Greeks calculator
try:
    from .greeks_calculator import (
        GreeksCalculator, 
        create_greeks_calculator,
        ExpiryType as CustomExpiryType,
        TryMatchWith as CustomTryMatchWith,
        DayCountType as CustomDayCountType
    )
    CUSTOM_GREEKS_AVAILABLE = True
except Exception as e:
    print(f"Greeks calculator not available: {e}")
    GreeksCalculator = create_greeks_calculator = None
    CUSTOM_GREEKS_AVAILABLE = False

# Index token list (mirrors Finvasia tool constants)
INDEX_LIST = ["NIFTY", "BANKNIFTY", "FINNIFTY", "INDIAVIX", "MIDCPNIFTY", "SENSEX", "SENSEX50", "BANKEX"]
TOKEN_LIST = {
    "NIFTY": 26000,
    "MIDCPNIFTY": 26074,
    "BANKNIFTY": 26009,
    "FINNIFTY": 26037,
    "INDIAVIX": 26017,
    "SENSEX": 1,
    "SENSEX50": 47,
    "BANKEX": 12,
}


class OptionChainService:
    def __init__(self, base_dir: str):
        self.base_dir = base_dir
        self.login_path = os.path.join(base_dir, "login.json")
        self.api = None
        self.live_data: Dict[str, Dict] = {}
        self.symbol_cache: Dict[str, pd.DataFrame] = {}
        self.feed_opened = False
        self.subscribed_symbols: set = set()
        self.connected = False
        self.login_status: Optional[Dict] = None
        self._load_login()

    def _load_login(self):
        with open(self.login_path, "r", encoding="utf-8") as f:
            self.creds = json.load(f)

    def _login(self):
        if NorenApi is not None:
            try:
                class ShoonyaApi(NorenApi):
                    def __init__(self):
                        NorenApi.__init__(self, host='https://api.shoonya.com/NorenWClientTP/', websocket='wss://api.shoonya.com/NorenWSTP/', eodhost='https://api.shoonya.com/chartApi/getdata/')
                self.api = ShoonyaApi()
            except Exception:
                class ShoonyaApi(NorenApi):
                    def __init__(self):
                        NorenApi.__init__(self, host='https://api.shoonya.com/NorenWClientTP/', websocket='wss://api.shoonya.com/NorenWSTP/')
                self.api = ShoonyaApi()
        method = self.creds.get("login_method", "New_Session")
        if method == "New_Session":
            totp_secret = self.creds.get("totp_secret")
            pin = pyotp.TOTP(totp_secret).now()
            twofa = f"{int(pin):06d}" if len(pin) <= 5 else pin
            if self.api is not None:
                login_status = self.api.login(
                    userid=self.creds["user_id"],
                    password=str(self.creds["password"]),
                    twoFA=str(twofa),
                    vendor_code=self.creds["vendor_code"],
                    api_secret=self.creds["api_secret"],
                    imei="abcd1234",
                )
            else:
                payload = {
                    "uid": self.creds["user_id"],
                    "pwd": self.creds["password"],
                    "factor2": str(twofa),
                    "apk": "SHOONYA",
                    "imei": "123456789012345",
                    "source": "API",
                    "vc": self.creds["vendor_code"],
                    "appkey": self.creds["api_secret"],
                    "ipaddr": "127.0.0.1",
                    "session": ""
                }
                resp = requests.post("https://api.shoonya.com/NorenWClientTP/QuickAuth", data={"jData": json.dumps(payload)}, timeout=30)
                login_status = resp.json() if resp.headers.get("content-type","" ).startswith("application/json") else {"stat": "Not_Ok", "emsg": f"HTTP {resp.status_code}"}
            if login_status.get("stat") != "Ok":
                raise HTTPException(status_code=500, detail="Shoonya login failed")
            self.login_status = login_status
            self.connected = True
        else:
            raise HTTPException(status_code=400, detail="Unsupported login_method")

    def _load_instruments(self, exchanges: List[str]):
        if 'NFO' in exchanges:
            zip_file = "NFO_symbols.txt.zip"
            url = f"https://api.shoonya.com/{zip_file}"
            r = requests.get(url, allow_redirects=True)
            open(zip_file, "wb").write(r.content)
            df = pd.read_csv(zip_file, usecols=["Exchange", "Token", "LotSize", "TradingSymbol", "Expiry", "Instrument", "OptionType", "StrikePrice", "TickSize"])
            roots = df['TradingSymbol'].str.extract(r'(.*?)(?:\d)', expand=False)
            roots = roots.fillna(df['TradingSymbol'])
            df.insert(3, "Symbol", roots)
            df['Expiry'] = pd.to_datetime(df['Expiry']).apply(lambda x: x.date())
            df = df.sort_values(by=['Expiry','Symbol','StrikePrice'], ascending=[True,True,True])
            df = df.astype({"StrikePrice": str})
            os.remove(zip_file)
            self.symbol_cache['NFO'] = df
        if 'BFO' in exchanges:
            zip_file = "BFO_symbols.txt.zip"
            url = f"https://api.shoonya.com/{zip_file}"
            r = requests.get(url, allow_redirects=True)
            open(zip_file, "wb").write(r.content)
            df = pd.read_csv(zip_file, usecols=["Exchange", "Token", "LotSize", "TradingSymbol", "Expiry", "Instrument", "OptionType", "StrikePrice", "TickSize"])
            bfo_symbols = np.where(
                df['TradingSymbol'].str.contains('SENSEX50', regex=False), 'SENSEX50',
                df['TradingSymbol'].str.extract(r'(.*?)(?:\d)', expand=False)
            )
            df.insert(3, "Symbol", bfo_symbols)
            df['Expiry'] = pd.to_datetime(df['Expiry']).apply(lambda x: x.date())
            df = df.sort_values(by=['Expiry','Symbol','StrikePrice'], ascending=[True,True,True])
            df = df.astype({"StrikePrice": str})
            os.remove(zip_file)
            self.symbol_cache['BFO'] = df

    def _quote_handler(self, inmessage: Dict):
        fields = ["ts","lp","pc","c","o","h","l","v","ltq","ltp","bp1","sp1","ap","oi","ap","poi","toi"]
        message = {field: inmessage.get(field) for field in fields if field in inmessage}
        key = inmessage["e"] + "|" + inmessage["tk"]
        self.live_data[key] = {**self.live_data.get(key, {}), **message}

    def _open_callback(self):
        self.feed_opened = True
        self.subscribed_symbols = set()

    def _socket_closed(self):
        self.feed_opened = False

    def _start_feed(self):
        self.api.start_websocket(
            order_update_callback=lambda _: None,
            subscribe_callback=self._quote_handler,
            socket_open_callback=self._open_callback,
            socket_close_callback=lambda: self._socket_closed(),
        )
        while not self.feed_opened:
            time.sleep(0.1)

    def login_and_start(self):
        self._login()
        self._load_instruments(["NFO", "BFO"]) 
        if self.api is not None:
            self._start_feed()

    def user_info(self) -> Dict:
        info = {
            "user_id": self.creds.get("user_id"),
            "user_name": None,
            "email": None,
        }
        if self.login_status:
            info["user_name"] = self.login_status.get("uname")
            info["email"] = self.login_status.get("email") or self.login_status.get("uemail")
        return info

    def _subscribe_token(self, exchange: str, token: str):
        self.api.subscribe([f"{exchange}|{token}"])

    def _get_future_token(self, exchange: str, symbol: str) -> Optional[str]:
        df = self.symbol_cache.get(exchange)
        if df is None:
            return None
        df_ins_temp = df[(df.Symbol == symbol) & (df['Instrument'].isin(['FUTIDX','FUTSTK']))]
        if len(df_ins_temp) == 0:
            return None
        df_ins_temp = df_ins_temp.sort_values(by='Expiry')
        return str(df_ins_temp.iloc[0]['Token'])

    def _get_spot_token(self, spot_exchange: str, tradingsymbol: str) -> Optional[str]:
        try:
            values = self.api.searchscrip(exchange=spot_exchange, searchtext=tradingsymbol).get("values")
            if values:
                return values[0].get("token")
            return None
        except Exception:
            return None

    def _get_spot_token_index(self, spot_exchange: str, symbol: str) -> Optional[str]:
        if symbol.upper() in INDEX_LIST:
            return str(TOKEN_LIST.get(symbol.upper()))
        return None

    def symbols(self, exchange: str) -> List[str]:
        df = self.symbol_cache.get(exchange)
        if df is None:
            return []
        df_temp = df[df['OptionType'].isin(['CE','PE'])]
        return sorted(list(df_temp.drop_duplicates("Symbol", keep='first')["Symbol"]))

    def instrument_expiries(self, exchange: str, symbol: str) -> List[date]:
        df = self.symbol_cache.get(exchange)
        if df is None:
            return []
        df_temp = df[(df.Symbol == symbol) & (df['OptionType'].isin(['CE','PE']))]
        return sorted(list(df_temp.drop_duplicates("Expiry", keep='first')["Expiry"]))

    def _last_weekday_of_month(self, year: int, month: int, weekday: int) -> date:
        d = date(year, month, 1)
        while d.month == month:
            d += timedelta(days=1)
        d -= timedelta(days=1)
        while d.weekday() != weekday:
            d -= timedelta(days=1)
        return d

    def compute_expiries(self, exchange: str, symbol: str) -> List[date]:
        today = date.today()
        inst_exp = self.instrument_expiries(exchange, symbol)
        target_weekday = None
        monthly_weekday = None
        if exchange == 'NFO' and symbol.upper() == 'NIFTY':
            target_weekday = 1
            monthly_weekday = 1
        elif exchange == 'BFO' and symbol.upper() == 'SENSEX':
            target_weekday = 3
            monthly_weekday = 3
        elif exchange == 'NFO' and symbol.upper() == 'BANKNIFTY':
            target_weekday = None
            monthly_weekday = 1
        elif exchange == 'NFO' and symbol.upper() in ['FINNIFTY','MIDCPNIFTY','NIFTYNXT50']:
            target_weekday = None
            monthly_weekday = 3
        elif exchange == 'BFO' and symbol.upper() in ['BANKEX','SENSEX50']:
            target_weekday = None
            monthly_weekday = 3
        else:
            target_weekday = None
            monthly_weekday = 3
        weekly = []
        if target_weekday is not None:
            d = today + timedelta(days=1)
            while len(weekly) < 2:
                if d.weekday() == target_weekday:
                    weekly.append(d)
                d += timedelta(days=1)
        monthly = []
        m = today.month
        y = today.year
        for k in range(2):
            mm = m + k
            yy = y + (mm - 1) // 12
            mm = ((mm - 1) % 12) + 1
            monthly.append(self._last_weekday_of_month(yy, mm, monthly_weekday))
        desired = weekly + monthly
        res = [d for d in desired if d in inst_exp]
        if len(res) == 0:
            res = inst_exp[:4]
        return res

    def option_chain(self, exchange: str, symbol: str, expiry: date, limit_strikes: int = 50) -> Dict:
        df = self.symbol_cache.get(exchange)
        if df is None:
            raise HTTPException(status_code=404, detail="Exchange not loaded")
        df_temp = df[(df.Symbol == symbol) & (df['OptionType'].isin(['CE','PE']))]
        df_exp = df_temp[df_temp.Expiry == expiry]
        if len(df_exp) == 0:
            raise HTTPException(status_code=404, detail="Expiry not available")
        lot_size = int(df_exp.iloc[0]["LotSize"])
        strikes = df_exp["StrikePrice"].unique()
        tokens = []
        for s in strikes:
            pe_row = df_exp[(df_exp.StrikePrice == str(s)) & (df_exp.OptionType == 'PE')]
            ce_row = df_exp[(df_exp.StrikePrice == str(s)) & (df_exp.OptionType == 'CE')]
            pe_token = str(pe_row.iloc[0]["Token"]) if len(pe_row) > 0 else "NA"
            ce_token = str(ce_row.iloc[0]["Token"]) if len(ce_row) > 0 else "NA"
            tokens.append((float(s), pe_token, ce_token))
        for _, pe, ce in tokens:
            if pe != "NA":
                self._subscribe_token(exchange, pe)
            if ce != "NA":
                self._subscribe_token(exchange, ce)
        # Resolve future token prefer matching expiry month
        fut_token = None
        df_fut = self.symbol_cache.get(exchange)
        if df_fut is not None:
            df_fut_sel = df_fut[(df_fut.Symbol == symbol) & (df_fut['Instrument'].isin(['FUTIDX','FUTSTK']))]
            if len(df_fut_sel) > 0:
                same_month = df_fut_sel[pd.to_datetime(df_fut_sel['Expiry']).dt.month == expiry.month]
                target = same_month if len(same_month) > 0 else df_fut_sel.sort_values(by='Expiry')
                fut_token = str(target.iloc[0]['Token'])
        if fut_token is None:
            fut_token = self._get_future_token(exchange, symbol)
        future_ltp = None
        if fut_token:
            q = self.api.get_quotes(exchange, str(fut_token))
            future_ltp = float(q.get("lp", 0)) if q else 0.0
        spot_ltp = None
        if exchange == 'NFO':
            spot_token = self._get_spot_token_index('NSE', symbol)
            if spot_token is None:
                spot_token = self._get_spot_token('NSE', symbol)
            if spot_token:
                q = self.api.get_quotes('NSE', str(spot_token))
                spot_ltp = float(q.get("lp", 0)) if q else None
        elif exchange == 'BFO':
            spot_token = self._get_spot_token_index('BSE', symbol)
            if spot_token is None:
                spot_token = self._get_spot_token('BSE', symbol)
            if spot_token:
                q = self.api.get_quotes('BSE', str(spot_token))
                spot_ltp = float(q.get("lp", 0)) if q else None
        rows = []
        for strike, pe_token, ce_token in tokens:
            ce_key = f"{exchange}|{ce_token}"
            pe_key = f"{exchange}|{pe_token}"
            ce = self.live_data.get(ce_key, {}) if ce_token != "NA" else {}
            pe = self.live_data.get(pe_key, {}) if pe_token != "NA" else {}
            ce_oi = int(ce.get("oi", 0))
            ce_poi = int(ce.get("poi", 0))
            pe_oi = int(pe.get("oi", 0))
            pe_poi = int(pe.get("poi", 0))
            ce_coi = ce_oi - ce_poi
            pe_coi = pe_oi - pe_poi
            ce_v = int(ce.get("v", 0))
            pe_v = int(pe.get("v", 0))
            rows.append({
                "strike": strike,
                "CE_lp": float(ce.get("lp", 0) or 0),
                "CE_pc": ce.get("pc", "-") or "-",
                "CE_bq1": ce.get("bq1", "-") or "-",
                "CE_bp1": ce.get("bp1", "-") or "-",
                "CE_sq1": ce.get("sq1", "-") or "-",
                "CE_sp1": ce.get("sp1", "-") or "-",
                "CE_oi": ce_oi // lot_size,
                "CE_poi": ce_poi // lot_size,
                "CE_coi": ce_coi // lot_size,
                "CE_v": ce_v // lot_size,
                "CE_IV": None,
                "CE_Delta": None,
                "CE_Gamma": None,
                "CE_Theta": None,
                "CE_Vega": None,
                "CE_Rho": None,
                "PE_lp": float(pe.get("lp", 0) or 0),
                "PE_pc": pe.get("pc", "-") or "-",
                "PE_bq1": pe.get("bq1", "-") or "-",
                "PE_bp1": pe.get("bp1", "-") or "-",
                "PE_sq1": pe.get("sq1", "-") or "-",
                "PE_sp1": pe.get("sp1", "-") or "-",
                "PE_oi": pe_oi // lot_size,
                "PE_poi": pe_poi // lot_size,
                "PE_coi": pe_coi // lot_size,
                "PE_v": pe_v // lot_size,
                "PE_IV": None,
                "PE_Delta": None,
                "PE_Gamma": None,
                "PE_Theta": None,
                "PE_Vega": None,
                "PE_Rho": None,
            })
        df_oc = pd.DataFrame(rows)
        df_oc = df_oc.sort_values(by="strike")
        atm_strike = None
        if spot_ltp:
            df_oc["strike_diff"] = (df_oc["strike"] - float(spot_ltp)).abs()
            atm_strike = float(df_oc.iloc[df_oc["strike_diff"].argmin()]["strike"]) if len(df_oc) > 0 else None
        if atm_strike is not None and limit_strikes * 2 < len(df_oc):
            pos = df_oc.index[df_oc["strike"] == atm_strike]
            if len(pos) > 0:
                idx = pos[0]
                start = max(0, df_oc.index.get_loc(idx) - limit_strikes)
                end = min(len(df_oc), df_oc.index.get_loc(idx) + limit_strikes + 1)
                df_oc = df_oc.iloc[start:end]
        # Attempt Greeks/IV calculation if module is available
        if CUSTOM_GREEKS_AVAILABLE and spot_ltp is not None and future_ltp is not None and len(df_oc) > 0:
            try:
                # Find ATM strike
                AtmStrike = float(df_oc.iloc[(df_oc['strike'] - float(spot_ltp)).abs().argmin()]['strike'])
                AtmStrikeCallPrice = float(df_oc[df_oc['strike'] == AtmStrike].iloc[0]['CE_lp'])
                AtmStrikePutPrice = float(df_oc[df_oc['strike'] == AtmStrike].iloc[0]['PE_lp'])
                
                # Create Greeks calculator
                greeks_calc = create_greeks_calculator(
                    spot_price=float(spot_ltp),
                    future_price=float(future_ltp),
                    atm_strike=AtmStrike,
                    atm_call_price=AtmStrikeCallPrice,
                    atm_put_price=AtmStrikePutPrice,
                    expiry_date=expiry,
                    expiry_type="WEEKLY",
                    market_source="NSE"
                )
                
                # Calculate Greeks for each strike
                for idx in df_oc.index:
                    try:
                        StrikePrice = float(df_oc.loc[idx, 'strike'])
                        
                        # Extract prices with proper fallback to LTP
                        StrikeCallPrice = float(df_oc.loc[idx, 'CE_lp'] or 0)
                        StrikePutPrice = float(df_oc.loc[idx, 'PE_lp'] or 0)
                        
                        # Extract bid/ask if available
                        call_bid = float(df_oc.loc[idx, 'CE_bp1']) if df_oc.loc[idx, 'CE_bp1'] != "-" else None
                        call_ask = float(df_oc.loc[idx, 'CE_sp1']) if df_oc.loc[idx, 'CE_sp1'] != "-" else None
                        put_bid = float(df_oc.loc[idx, 'PE_bp1']) if df_oc.loc[idx, 'PE_bp1'] != "-" else None
                        put_ask = float(df_oc.loc[idx, 'PE_sp1']) if df_oc.loc[idx, 'PE_sp1'] != "-" else None
                        
                        # Calculate option metrics with mid-price calculation
                        Greeks = greeks_calc.calculate_option_metrics(
                            strike=StrikePrice,
                            call_price=StrikeCallPrice,
                            put_price=StrikePutPrice,
                            call_bid=call_bid,
                            call_ask=call_ask,
                            put_bid=put_bid,
                            put_ask=put_ask
                        )
                        
                        # Validate results before applying
                        if greeks_calc.validate_results(Greeks):
                            df_oc.loc[idx, 'CE_Delta'] = Greeks.get('CallDelta', 0)
                            df_oc.loc[idx, 'CE_Gamma'] = Greeks.get('Gamma', 0)
                            df_oc.loc[idx, 'CE_Theta'] = Greeks.get('Theta', 0)
                            df_oc.loc[idx, 'CE_Vega'] = Greeks.get('Vega', 0)
                            df_oc.loc[idx, 'CE_Rho'] = Greeks.get('RhoCall', 0)
                            df_oc.loc[idx, 'PE_Delta'] = Greeks.get('PutDelta', 0)
                            df_oc.loc[idx, 'PE_Gamma'] = Greeks.get('Gamma', 0)
                            df_oc.loc[idx, 'PE_Theta'] = Greeks.get('Theta', 0)
                            df_oc.loc[idx, 'PE_Vega'] = Greeks.get('Vega', 0)
                            df_oc.loc[idx, 'PE_Rho'] = Greeks.get('RhoPut', 0)
                            
                            # Handle IV based on market source
                            if 'CallIV' in Greeks:
                                df_oc.loc[idx, 'CE_IV'] = Greeks.get('CallIV', 0)
                                df_oc.loc[idx, 'PE_IV'] = Greeks.get('PutIV', 0)
                            else:
                                df_oc.loc[idx, 'CE_IV'] = Greeks.get('ImplVol', 0)
                                df_oc.loc[idx, 'PE_IV'] = Greeks.get('ImplVol', 0)
                    except Exception as e:
                        print(f"Error calculating Greeks for strike {StrikePrice}: {e}")
                        continue
                        
            except Exception as e:
                print(f"Error in Greeks calculation: {e}")
                # Fallback to original GetIVGreeks if available
                if CalcIvGreeks is not None:
                    try:
                        AtmStrike = float(df_oc.iloc[(df_oc['strike'] - float(spot_ltp)).abs().argmin()]['strike'])
                        AtmStrikeCallPrice = float(df_oc[df_oc['strike'] == AtmStrike].iloc[0]['CE_lp'])
                        AtmStrikePutPrice = float(df_oc[df_oc['strike'] == AtmStrike].iloc[0]['PE_lp'])
                        ExpiryDateTime = datetime(expiry.year, expiry.month, expiry.day, 0, 0, 0)
                        ExpiryDateType = ExpType.WEEKLY if ExpType is not None else None
                        FromDateTime = datetime.now()
                        tryMatchWith = TryMatchWith.NSE if TryMatchWith is not None else None
                        dayCountType = DayCountType.CALENDARDAYS if DayCountType is not None else None
                        IvGreeks = CalcIvGreeks(
                            SpotPrice=float(spot_ltp),
                            FuturePrice=float(future_ltp),
                            AtmStrike=AtmStrike,
                            AtmStrikeCallPrice=AtmStrikeCallPrice,
                            AtmStrikePutPrice=AtmStrikePutPrice,
                            ExpiryDateTime=ExpiryDateTime,
                            ExpiryDateType=ExpiryDateType,
                            FromDateTime=FromDateTime,
                            tryMatchWith=tryMatchWith,
                            dayCountType=dayCountType,
                        )
                        for idx in df_oc.index:
                            StrikePrice = float(df_oc.loc[idx, 'strike'])
                            StrikeCallPrice = float(df_oc.loc[idx, 'CE_lp'])
                            StrikePutPrice = float(df_oc.loc[idx, 'PE_lp'])
                            Greeks = IvGreeks.GetImpVolAndGreeks(StrikePrice=StrikePrice, StrikeCallPrice=StrikeCallPrice, StrikePutPrice=StrikePutPrice)
                            df_oc.loc[idx, 'CE_Delta'] = round(Greeks.get('CallDelta', 0), 2)
                            df_oc.loc[idx, 'CE_Gamma'] = round(Greeks.get('Gamma', 0), 4)
                            df_oc.loc[idx, 'CE_Theta'] = round(Greeks.get('Theta', 0), 2)
                            df_oc.loc[idx, 'CE_Vega'] = round(Greeks.get('Vega', 0), 2)
                            df_oc.loc[idx, 'CE_Rho'] = round(Greeks.get('RhoCall', 0), 4)
                            df_oc.loc[idx, 'PE_Delta'] = round(Greeks.get('PutDelta', 0), 2)
                            df_oc.loc[idx, 'PE_Gamma'] = round(Greeks.get('Gamma', 0), 4)
                            df_oc.loc[idx, 'PE_Theta'] = round(Greeks.get('Theta', 0), 2)
                            df_oc.loc[idx, 'PE_Vega'] = round(Greeks.get('Vega', 0), 2)
                            df_oc.loc[idx, 'PE_Rho'] = round(Greeks.get('RhoPut', 0), 4)
                            impl_vol = Greeks.get('ImplVol')
                            call_iv = Greeks.get('CallIV', impl_vol)
                            put_iv = Greeks.get('PutIV', impl_vol)
                            df_oc.loc[idx, 'CE_IV'] = round(call_iv if call_iv is not None else 0, 2)
                            df_oc.loc[idx, 'PE_IV'] = round(put_iv if put_iv is not None else 0, 2)
                    except Exception:
                        pass

        # Reindex to match Pro format exactly
        desired_cols = ['CE_Delta','CE_Gamma','CE_Theta','CE_Vega','CE_Rho','CE_oi','CE_coi','CE_v','CE_IV','CE_lp','CE_pc','CE_bq1','CE_bp1','CE_sp1','CE_sq1','CE_interpretation','strike','PE_interpretation','PE_bq1','PE_bp1','PE_sp1','PE_sq1','PE_pc','PE_lp','PE_IV','PE_v','PE_coi','PE_oi','PE_Rho','PE_Vega','PE_Theta','PE_Gamma','PE_Delta']
        for c in desired_cols:
            if c not in df_oc.columns:
                df_oc[c] = None
        df_oc = df_oc.reindex(desired_cols, axis=1)

        # Calculate interpretations for each strike
        def compute_interpretation(price_change, oi_change):
            try:
                price_up = float(price_change or 0) > 0
                oi_up = float(oi_change or 0) > 0
                if price_up and oi_up:
                    return 'Long Buildup'
                if price_up and not oi_up:
                    return 'Short Covering'
                if (not price_up) and oi_up:
                    return 'Short Buildup'
                return 'Long Liquidation'
            except:
                return None
        
        # Add interpretation columns
        df_oc['CE_interpretation'] = df_oc.apply(
            lambda row: compute_interpretation(row['CE_pc'], row['CE_coi']), axis=1
        )
        df_oc['PE_interpretation'] = df_oc.apply(
            lambda row: compute_interpretation(row['PE_pc'], row['PE_coi']), axis=1
        )
        
        summary = {
            "Future_LTP": future_ltp,
            "Spot_LTP": spot_ltp,
            "Total_OI_CE": int(df_oc["CE_oi"].sum()) if len(df_oc) else 0,
            "Total_OI_PE": int(df_oc["PE_oi"].sum()) if len(df_oc) else 0,
        }
        return {"data": df_oc.to_dict(orient="records"), "summary": summary}


app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

service: Optional[OptionChainService] = None


base_dir = os.path.dirname(os.path.dirname(__file__))
service = OptionChainService(base_dir)
app.state.service = service


@app.get("/symbols")
def get_symbols(exchange: str):
    srv = app.state.service
    return {"symbols": srv.symbols(exchange)}


@app.get("/expiries")
def get_expiries(exchange: str, symbol: str):
    srv = app.state.service
    dates = srv.compute_expiries(exchange, symbol)
    return {"expiries": [d.isoformat() for d in dates]}


@app.get("/option-chain")
def get_option_chain(exchange: str, symbol: str, expiry: str, limitStrikes: int = 50):
    try:
        d = datetime.fromisoformat(expiry).date()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid expiry format")
    srv = app.state.service
    return srv.option_chain(exchange, symbol, d, limitStrikes)
@app.post("/login")
def login():
    srv = app.state.service
    srv.login_and_start()
    return {"connected": True, "user": srv.user_info()}

@app.get("/status")
def status():
    srv = app.state.service
    res = {"connected": bool(srv.connected)}
    if srv.connected:
        res["user"] = srv.user_info()
    return res
