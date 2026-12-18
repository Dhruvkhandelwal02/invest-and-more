from app.schemas.stock import StockSearchItem

POPULAR_STOCKS: list[dict[str, str]] = [
    # Nifty 50 & Large Cap Leaders
    {"symbol": "RELIANCE", "name": "Reliance Industries Ltd", "sector": "Energy"},
    {"symbol": "TCS", "name": "Tata Consultancy Services Ltd", "sector": "IT"},
    {"symbol": "HDFCBANK", "name": "HDFC Bank Ltd", "sector": "Banking"},
    {"symbol": "BHARTIARTL", "name": "Bharti Airtel Ltd", "sector": "Telecom"},
    {"symbol": "ICICIBANK", "name": "ICICI Bank Ltd", "sector": "Banking"},
    {"symbol": "INFY", "name": "Infosys Ltd", "sector": "IT"},
    {"symbol": "SBIN", "name": "State Bank of India", "sector": "Banking"},
    {"symbol": "ITC", "name": "ITC Ltd", "sector": "FMCG"},
    {"symbol": "LT", "name": "Larsen & Toubro Ltd", "sector": "Infrastructure"},
    {"symbol": "HINDUNILVR", "name": "Hindustan Unilever Ltd", "sector": "FMCG"},
    {"symbol": "BAJFINANCE", "name": "Bajaj Finance Ltd", "sector": "Financials"},
    {"symbol": "BAJAJFINSV", "name": "Bajaj Finserv Ltd", "sector": "Financials"},
    {"symbol": "KOTAKBANK", "name": "Kotak Mahindra Bank Ltd", "sector": "Banking"},
    {"symbol": "AXISBANK", "name": "Axis Bank Ltd", "sector": "Banking"},
    {"symbol": "MARUTI", "name": "Maruti Suzuki India Ltd", "sector": "Automobile"},
    {"symbol": "M&M", "name": "Mahindra & Mahindra Ltd", "sector": "Automobile"},
    {"symbol": "TATAMOTORS", "name": "Tata Motors Ltd", "sector": "Automobile"},
    {"symbol": "SUNPHARMA", "name": "Sun Pharmaceutical Industries Ltd", "sector": "Pharma"},
    {"symbol": "TITAN", "name": "Titan Company Ltd", "sector": "Consumer"},
    {"symbol": "ASIANPAINT", "name": "Asian Paints Ltd", "sector": "Consumer"},
    {"symbol": "ULTRACEMCO", "name": "UltraTech Cement Ltd", "sector": "Cement"},
    {"symbol": "NTPC", "name": "NTPC Ltd", "sector": "Power"},
    {"symbol": "POWERGRID", "name": "Power Grid Corporation of India Ltd", "sector": "Power"},
    {"symbol": "ONGC", "name": "Oil and Natural Gas Corporation Ltd", "sector": "Energy"},
    {"symbol": "COALINDIA", "name": "Coal India Ltd", "sector": "Energy"},
    {"symbol": "WIPRO", "name": "Wipro Ltd", "sector": "IT"},
    {"symbol": "HCLTECH", "name": "HCL Technologies Ltd", "sector": "IT"},
    {"symbol": "TECHM", "name": "Tech Mahindra Ltd", "sector": "IT"},
    {"symbol": "TATASTEEL", "name": "Tata Steel Ltd", "sector": "Metals"},
    {"symbol": "JSWSTEEL", "name": "JSW Steel Ltd", "sector": "Metals"},
    {"symbol": "HINDALCO", "name": "Hindalco Industries Ltd", "sector": "Metals"},
    {"symbol": "ADANIENT", "name": "Adani Enterprises Ltd", "sector": "Conglomerate"},
    {"symbol": "ADANIPORTS", "name": "Adani Ports and Special Economic Zone Ltd", "sector": "Infrastructure"},
    {"symbol": "NESTLEIND", "name": "Nestle India Ltd", "sector": "FMCG"},
    {"symbol": "TATACONSUM", "name": "Tata Consumer Products Ltd", "sector": "FMCG"},
    {"symbol": "BRITANNIA", "name": "Britannia Industries Ltd", "sector": "FMCG"},
    {"symbol": "GRASIM", "name": "Grasim Industries Ltd", "sector": "Cement"},
    {"symbol": "CIPLA", "name": "Cipla Ltd", "sector": "Pharma"},
    {"symbol": "DRREDDY", "name": "Dr. Reddy's Laboratories Ltd", "sector": "Pharma"},
    {"symbol": "APOLLOHOSP", "name": "Apollo Hospitals Enterprise Ltd", "sector": "Healthcare"},
    {"symbol": "EICHERMOT", "name": "Eicher Motors Ltd", "sector": "Automobile"},
    {"symbol": "BAJAJ-AUTO", "name": "Bajaj Auto Ltd", "sector": "Automobile"},
    {"symbol": "HEROMOTOCO", "name": "Hero MotoCorp Ltd", "sector": "Automobile"},
    {"symbol": "INDUSINDBK", "name": "IndusInd Bank Ltd", "sector": "Banking"},
    {"symbol": "SBILIFE", "name": "SBI Life Insurance Company Ltd", "sector": "Insurance"},
    {"symbol": "HDFCLIFE", "name": "HDFC Life Insurance Company Ltd", "sector": "Insurance"},
    {"symbol": "TRENT", "name": "Trent Ltd", "sector": "Retail"},
    {"symbol": "BEL", "name": "Bharat Electronics Ltd", "sector": "Defence"},
    {"symbol": "SHRIRAMFIN", "name": "Shriram Finance Ltd", "sector": "Financials"},
    {"symbol": "BPCL", "name": "Bharat Petroleum Corporation Ltd", "sector": "Energy"},

    # Defence, Railways & PSU Stars
    {"symbol": "HAL", "name": "Hindustan Aeronautics Ltd", "sector": "Defence"},
    {"symbol": "MAZDOCK", "name": "Mazagon Dock Shipbuilders Ltd", "sector": "Defence"},
    {"symbol": "COCHINSHIP", "name": "Cochin Shipyard Ltd", "sector": "Defence"},
    {"symbol": "BDL", "name": "Bharat Dynamics Ltd", "sector": "Defence"},
    {"symbol": "IRCTC", "name": "Indian Railway Catering and Tourism Corp Ltd", "sector": "Railways"},
    {"symbol": "RVNL", "name": "Rail Vikas Nigam Ltd", "sector": "Railways"},
    {"symbol": "IRFC", "name": "Indian Railway Finance Corporation Ltd", "sector": "Railways"},
    {"symbol": "IREDA", "name": "Indian Renewable Energy Development Agency Ltd", "sector": "Power"},
    {"symbol": "PFC", "name": "Power Finance Corporation Ltd", "sector": "Financials"},
    {"symbol": "RECLTD", "name": "REC Ltd", "sector": "Financials"},
    {"symbol": "BHEL", "name": "Bharat Heavy Electricals Ltd", "sector": "Infrastructure"},
    {"symbol": "SAIL", "name": "Steel Authority of India Ltd", "sector": "Metals"},
    {"symbol": "GAIL", "name": "GAIL (India) Ltd", "sector": "Energy"},
    {"symbol": "IOC", "name": "Indian Oil Corporation Ltd", "sector": "Energy"},
    {"symbol": "NHPC", "name": "NHPC Ltd", "sector": "Power"},
    {"symbol": "SJVN", "name": "SJVN Ltd", "sector": "Power"},

    # Banking, Financials & Capital Markets
    {"symbol": "BANKBARODA", "name": "Bank of Baroda", "sector": "Banking"},
    {"symbol": "PNB", "name": "Punjab National Bank", "sector": "Banking"},
    {"symbol": "CANBK", "name": "Canara Bank", "sector": "Banking"},
    {"symbol": "IDFCFIRSTB", "name": "IDFC First Bank Ltd", "sector": "Banking"},
    {"symbol": "YESBANK", "name": "Yes Bank Ltd", "sector": "Banking"},
    {"symbol": "FEDERALBNK", "name": "The Federal Bank Ltd", "sector": "Banking"},
    {"symbol": "JIOFIN", "name": "Jio Financial Services Ltd", "sector": "Financials"},
    {"symbol": "CHOLAFIN", "name": "Cholamandalam Investment and Finance Co Ltd", "sector": "Financials"},
    {"symbol": "MUTHOOTFIN", "name": "Muthoot Finance Ltd", "sector": "Financials"},
    {"symbol": "ICICIPRULI", "name": "ICICI Prudential Life Insurance Co Ltd", "sector": "Insurance"},
    {"symbol": "ICICIGI", "name": "ICICI Lombard General Insurance Co Ltd", "sector": "Insurance"},
    {"symbol": "CDSL", "name": "Central Depository Services (India) Ltd", "sector": "Capital Markets"},
    {"symbol": "BSE", "name": "BSE Ltd", "sector": "Capital Markets"},
    {"symbol": "MCX", "name": "Multi Commodity Exchange of India Ltd", "sector": "Capital Markets"},
    {"symbol": "ANGELONE", "name": "Angel One Ltd", "sector": "Capital Markets"},

    # IT, Tech & Digital / New-Age
    {"symbol": "LTIM", "name": "LTIMindtree Ltd", "sector": "IT"},
    {"symbol": "PERSISTENT", "name": "Persistent Systems Ltd", "sector": "IT"},
    {"symbol": "COFORGE", "name": "Coforge Ltd", "sector": "IT"},
    {"symbol": "MPHASIS", "name": "Mphasis Ltd", "sector": "IT"},
    {"symbol": "KPITTECH", "name": "KPIT Technologies Ltd", "sector": "IT"},
    {"symbol": "TATAELXSI", "name": "Tata Elxsi Ltd", "sector": "IT"},
    {"symbol": "ETERNAL", "name": "Eternal Ltd (formerly Zomato)", "sector": "New-Age Tech"},
    {"symbol": "PAYTM", "name": "One 97 Communications Ltd (Paytm)", "sector": "New-Age Tech"},
    {"symbol": "NYKAA", "name": "FSN E-Commerce Ventures Ltd (Nykaa)", "sector": "New-Age Tech"},
    {"symbol": "POLICYBZR", "name": "PB Fintech Ltd (Policybazaar)", "sector": "New-Age Tech"},
    {"symbol": "NAUKRI", "name": "Info Edge (India) Ltd", "sector": "New-Age Tech"},
    {"symbol": "DIXON", "name": "Dixon Technologies (India) Ltd", "sector": "Electronics"},

    # Energy, Power & Renewables
    {"symbol": "TATAPOWER", "name": "Tata Power Company Ltd", "sector": "Power"},
    {"symbol": "ADANIGREEN", "name": "Adani Green Energy Ltd", "sector": "Power"},
    {"symbol": "ADANIPOWER", "name": "Adani Power Ltd", "sector": "Power"},
    {"symbol": "JSWENERGY", "name": "JSW Energy Ltd", "sector": "Power"},
    {"symbol": "SUZLON", "name": "Suzlon Energy Ltd", "sector": "Power"},

    # Pharma & Healthcare
    {"symbol": "DIVISLAB", "name": "Divi's Laboratories Ltd", "sector": "Pharma"},
    {"symbol": "LUPIN", "name": "Lupin Ltd", "sector": "Pharma"},
    {"symbol": "AUROPHARMA", "name": "Aurobindo Pharma Ltd", "sector": "Pharma"},
    {"symbol": "BIOCON", "name": "Biocon Ltd", "sector": "Pharma"},
    {"symbol": "TORNTPHARM", "name": "Torrent Pharmaceuticals Ltd", "sector": "Pharma"},
    {"symbol": "MAXHEALTH", "name": "Max Healthcare Institute Ltd", "sector": "Healthcare"},

    # Auto, Industrial & Manufacturing
    {"symbol": "TVSMOTOR", "name": "TVS Motor Company Ltd", "sector": "Automobile"},
    {"symbol": "ASHOKLEY", "name": "Ashok Leyland Ltd", "sector": "Automobile"},
    {"symbol": "MOTHERSON", "name": "Samvardhana Motherson International Ltd", "sector": "Automobile"},
    {"symbol": "SIEMENS", "name": "Siemens Ltd", "sector": "Industrials"},
    {"symbol": "ABB", "name": "ABB India Ltd", "sector": "Industrials"},
    {"symbol": "POLYCAB", "name": "Polycab India Ltd", "sector": "Industrials"},
    {"symbol": "HAVELLS", "name": "Havells India Ltd", "sector": "Consumer"},
    {"symbol": "VOLTAS", "name": "Voltas Ltd", "sector": "Consumer"},

    # Consumer, Retail, FMCG, Cement & Aviation
    {"symbol": "DMART", "name": "Avenue Supermarts Ltd", "sector": "Retail"},
    {"symbol": "VBL", "name": "Varun Beverages Ltd", "sector": "FMCG"},
    {"symbol": "DABUR", "name": "Dabur India Ltd", "sector": "FMCG"},
    {"symbol": "MARICO", "name": "Marico Ltd", "sector": "FMCG"},
    {"symbol": "GODREJCP", "name": "Godrej Consumer Products Ltd", "sector": "FMCG"},
    {"symbol": "COLPAL", "name": "Colgate-Palmolive (India) Ltd", "sector": "FMCG"},
    {"symbol": "PIDILITIND", "name": "Pidilite Industries Ltd", "sector": "Chemicals"},
    {"symbol": "AMBUJACEM", "name": "Ambuja Cements Ltd", "sector": "Cement"},
    {"symbol": "SHREECEM", "name": "Shree Cement Ltd", "sector": "Cement"},
    {"symbol": "INDIGO", "name": "InterGlobe Aviation Ltd (IndiGo)", "sector": "Aviation"},
    {"symbol": "VEDL", "name": "Vedanta Ltd", "sector": "Metals"},
    {"symbol": "JUBLFOOD", "name": "Jubilant FoodWorks Ltd", "sector": "Retail"},
]


def normalize_symbol(symbol: str) -> str:
    """Strip .NS/.BO suffixes and whitespace, returning uppercase base ticker."""
    cleaned = symbol.strip().upper()
    if cleaned.endswith(".NS") or cleaned.endswith(".BO"):
        return cleaned[:-3]
    return cleaned


def to_yahoo_ticker(symbol: str, exchange: str = "NSE") -> str:
    """Convert a base symbol and exchange (NSE/BSE) to Yahoo Finance ticker format."""
    base = normalize_symbol(symbol)
    suffix = ".BO" if exchange.upper() == "BSE" else ".NS"
    return f"{base}{suffix}"


def _is_valid_custom_symbol(symbol: str) -> bool:
    return bool(symbol) and all(ch.isalnum() or ch in "-&" for ch in symbol)


def get_catalog_sectors() -> list[str]:
    """Return sorted distinct sectors present in the curated NSE/BSE catalog."""
    return sorted({item["sector"] for item in POPULAR_STOCKS})


def search_catalog(
    query: str = "",
    sector: str | None = None,
    limit: int = 20,
) -> list[StockSearchItem]:
    """Search the curated NSE/BSE stock catalog by symbol, name, or sector."""
    pool = POPULAR_STOCKS
    if sector and sector.strip().lower() != "all":
        sec_l = sector.strip().lower()
        pool = [item for item in pool if item["sector"].lower() == sec_l]

    q = query.strip().lower()
    if not q:
        matches = pool[:limit]
    else:
        exact_or_prefix = []
        contains = []
        for item in pool:
            sym_l = item["symbol"].lower()
            name_l = item["name"].lower()
            sec_l = item["sector"].lower()
            if sym_l.startswith(q):
                exact_or_prefix.append(item)
            elif q in sym_l or q in name_l or q in sec_l:
                contains.append(item)
        matches = (exact_or_prefix + contains)[:limit]

    results = [
        StockSearchItem(
            symbol=item["symbol"],
            name=item["name"],
            sector=item["sector"],
            nse_ticker=f"{item['symbol']}.NS",
            bse_ticker=f"{item['symbol']}.BO",
        )
        for item in matches
    ]

    # Allow searching any custom NSE/BSE symbol directly even if not in curated list
    cleaned_q = normalize_symbol(query)
    if (
        cleaned_q
        and (not sector or sector.strip().lower() == "all")
        and all(r.symbol != cleaned_q for r in results)
        and _is_valid_custom_symbol(cleaned_q)
    ):
        results.append(
            StockSearchItem(
                symbol=cleaned_q,
                name=f"{cleaned_q} (Custom NSE/BSE Ticker)",
                sector="Custom",
                nse_ticker=f"{cleaned_q}.NS",
                bse_ticker=f"{cleaned_q}.BO",
            )
        )

    return results[:limit]
