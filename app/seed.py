from datetime import timedelta
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Category, Summary, utc_now

DEFAULT_CATEGORIES = [
    "Macro",
    "Equities",
    "Fixed Income",
    "Commodities",
    "Crypto",
    "Real Estate",
    "Global Markets",
]


def seed_database(db: Session) -> None:
    existing_categories = db.scalar(select(Category).limit(1))
    if not existing_categories:
        db.add_all(Category(name=name) for name in DEFAULT_CATEGORIES)
        db.commit()
    else:
        for name in DEFAULT_CATEGORIES:
            existing = db.scalar(select(Category).where(Category.name == name))
            if not existing:
                db.add(Category(name=name))
                db.commit()

    existing_summary = db.scalar(select(Summary).limit(1))
    if existing_summary:
        return

    now = utc_now()

    categories = {}
    for name in DEFAULT_CATEGORIES:
        cat = db.scalar(select(Category).where(Category.name == name))
        if cat:
            categories[name] = cat

    missing = [n for n in DEFAULT_CATEGORIES if n not in categories]
    if missing:
        print(f"Warning: missing categories {missing}, skipping related summaries")

    summaries = [
        s for s in [
        Summary(
            title="Fed Signals Potential Rate Cut as Inflation Cools",
            content=(
                "Federal Reserve officials signaled openness to lowering interest rates in the coming months "
                "as inflation readings continue to trend toward the 2% target. Chair Powell emphasized a "
                "data-dependent approach, noting that labor market strength provides room for gradual easing. "
                "Markets rallied on the comments, with the S&P 500 climbing 1.2% and the 10-year Treasury yield "
                "dropping 8 basis points. Analysts expect the first cut to come in September, contingent on "
                "continued moderation in core PCE prices."
            ),
            category_id=categories["Macro"].id,
            published=True,
            published_at=now - timedelta(hours=2),
        ),
        Summary(
            title="NVIDIA Earnings Beat Expectations, Shares Surge 8%",
            content=(
                "NVIDIA reported quarterly revenue of $35.1 billion, beating consensus estimates by $2.3 billion "
                "as demand for AI accelerators continues to outpace supply. Data center revenue grew 154% "
                "year-over-year, driven by enterprise adoption of generative AI workloads. The company guided "
                "for $37.5 billion next quarter, above analyst expectations. Competitors AMD and Intel saw "
                "modest declines as investors rotated into the clear AI infrastructure winner."
            ),
            category_id=categories["Equities"].id,
            published=True,
            published_at=now - timedelta(hours=5),
        ),
        Summary(
            title="Treasury Yields Fall to Three-Month Lows on Rate Cut Bets",
            content=(
                "The 10-year Treasury yield dropped to 4.12%, its lowest level since February, as markets "
                "priced in a higher probability of Fed rate cuts. The yield curve steepened with the 2-year "
                "falling faster than the 10-year, reducing inversion. Investment-grade corporate bond spreads "
                "tightened to 95 basis points over Treasuries, reflecting improved credit conditions. High-yield "
                "issuance picked up with $4.2 billion in new deals this week."
            ),
            category_id=categories["Fixed Income"].id,
            published=True,
            published_at=now - timedelta(hours=8),
        ),
        Summary(
            title="Gold Hits Record High as Central Banks Increase Reserves",
            content=(
                "Gold prices surged past $2,450 per ounce, setting a new all-time high as central banks "
                "continued their buying spree. China's central bank added 12 tonnes in the latest month, "
                "marking the 18th consecutive month of purchases. Silver and platinum also rallied, with "
                "industrial demand supporting base metals. Analysts cite geopolitical uncertainty and "
                "de-dollarization trends as structural drivers for precious metals."
            ),
            category_id=categories["Commodities"].id,
            published=True,
            published_at=now - timedelta(hours=12),
        ),
        Summary(
            title="Bitcoin Consolidates Above $67K as ETF Inflows Resume",
            content=(
                "Bitcoin held above $67,000 after a week of strong ETF inflows totaling $1.2 billion across "
                "US-listed products. BlackRock's IBIT led with $580 million in net inflows. Ethereum "
                "outperformed with a 6% gain as spot ETH ETF approval expectations grew. On-chain metrics "
                "show exchange reserves at multi-year lows, suggesting long-term holder accumulation. "
                "Regulatory clarity from the SEC's new leadership has boosted institutional confidence."
            ),
            category_id=categories["Crypto"].id,
            published=True,
            published_at=now - timedelta(hours=18),
        ),
        Summary(
            title="Commercial Real Estate Shows Signs of Stabilization",
            content=(
                "The commercial real estate market showed tentative signs of bottoming as transaction volumes "
                "picked up 12% quarter-over-quarter. Office vacancy rates remained elevated at 19.6% nationally, "
                "but Class A properties in prime locations saw renewed interest. Industrial and data center "
                "REITs continued to outperform, benefiting from e-commerce growth and AI infrastructure demand. "
                "Cap rates compressed slightly in major markets as buyers returned."
            ),
            category_id=categories.get("Real Estate", categories["Macro"]).id,
            published=True,
            published_at=now - timedelta(hours=24),
        ),
        Summary(
            title="European Markets Rally on ECB Dovish Pivot",
            content=(
                "European equities posted their strongest weekly gain in three months after the ECB cut rates "
                "by 25 basis points and signaled further easing. The STOXX 600 rose 2.1%, led by banking and "
                "technology stocks. The euro weakened to $1.07 against the dollar. German manufacturing PMI "
                "showed unexpected improvement, rising to 45.4 from 43.2. UK markets lagged as the Bank of "
                "England maintained a more hawkish stance amid sticky services inflation."
            ),
            category_id=categories.get("Global Markets", categories["Macro"]).id,
            published=True,
            published_at=now - timedelta(hours=30),
        ),
        Summary(
            title="Oil Prices Slide on OPEC+ Production Increase Plans",
            content=(
                "Crude oil prices fell 3.2% after OPEC+ announced plans to gradually increase production "
                "starting in October. Brent crude dropped to $81.50 per barrel as markets anticipated "
                "additional supply hitting an already well-supplied market. US shale producers maintained "
                "disciplined capital spending, with rig counts flat week-over-week. Natural gas prices "
                "remained elevated on strong cooling demand and lower storage injections."
            ),
            category_id=categories["Commodities"].id,
            published=True,
            published_at=now - timedelta(hours=36),
        ),
        Summary(
            title="Small-Cap Stocks Outperform as Rate Cut Expectations Build",
            content=(
                "The Russell 2000 surged 3.8%, its best weekly performance since November, as investors "
                "rotated into rate-sensitive small-cap stocks. Lower borrowing costs would disproportionately "
                "benefit smaller companies with higher floating-rate debt exposure. Healthcare and financial "
                "small caps led the rally. The equal-weight S&P 500 also outperformed the cap-weighted index, "
                "suggesting broadening market participation beyond mega-cap tech."
            ),
            category_id=categories["Equities"].id,
            published=True,
            published_at=now - timedelta(hours=48),
        ),
        Summary(
            title="Japan's Yen Weakens Further Despite BOJ Intervention Threats",
            content=(
                "The yen fell to 158 per dollar despite verbal intervention from Japanese officials, as "
                "interest rate differentials continue to drive capital flows. The Bank of Japan maintained "
                "its cautious stance on further rate hikes, citing economic uncertainty. Japanese equities "
                "benefited from the weak yen, with the Nikkei 225 hitting new highs. Exporters like Toyota "
                "and Sony saw significant gains. Analysts expect continued volatility in USD/JPY as markets "
                "test BOJ resolve."
            ),
            category_id=categories.get("Global Markets", categories["Macro"]).id,
            published=True,
            published_at=now - timedelta(hours=54),
        ),
        Summary(
            title="Municipal Bond Market Sees Record Issuance in Q2",
            content=(
                "Municipal bond issuance reached $142 billion in Q2, the highest quarterly total on record, "
                "as states and local governments took advantage of favorable rates to fund infrastructure "
                "projects. Tax-exempt yields remained attractive for high-income investors, with the "
                "30-year GO yield at 3.85%. Credit quality remained strong overall, though some states "
                "face budget pressures from declining commercial property tax revenues."
            ),
            category_id=categories["Fixed Income"].id,
            published=True,
            published_at=now - timedelta(hours=60),
        ),
        Summary(
            title="Ethereum Ecosystem Grows as Layer 2 TVL Surpasses $40B",
            content=(
                "Total value locked across Ethereum Layer 2 networks exceeded $40 billion for the first time, "
                "driven by growing adoption of Arbitrum, Optimism, and Base networks. Transaction costs on "
                "L2s averaged $0.02, compared to $2.50 on mainnet. DeFi protocols reported record activity "
                "on L2 infrastructure. The upcoming Pectra upgrade is expected to further reduce costs and "
                "improve throughput. Institutional interest in Ethereum staking continues to grow."
            ),
            category_id=categories["Crypto"].id,
            published=True,
            published_at=now - timedelta(hours=72),
        ),
        Summary(
            title="Housing Market Shows Mixed Signals as Mortgage Rates Fluctuate",
            content=(
                "Existing home sales declined 1.8% in May while new home construction permits rose 3.2%, "
                "painting a mixed picture for the housing market. The average 30-year mortgage rate hovered "
                "near 6.9%, keeping affordability challenged for first-time buyers. However, cash purchases "
                "accounted for 32% of sales, the highest share in two years. Inventory improved slightly "
                "to 3.4 months of supply but remains below the balanced market threshold of 6 months."
            ),
            category_id=categories.get("Real Estate", categories["Macro"]).id,
            published=True,
            published_at=now - timedelta(hours=80),
        ),
        Summary(
            title="Copper Demand Surges on AI Data Center Build-Out",
            content=(
                "Copper prices jumped to $10,200 per tonne as demand from AI data center construction "
                "accelerated. Each data center requires 3-5x more copper than traditional facilities for "
                "power distribution and cooling systems. Supply constraints from mine disruptions in Chile "
                "and Peru added upward pressure. Analysts project a structural deficit of 1.2 million tonnes "
                "by 2027 if current demand trends continue. Mining stocks rallied on the outlook."
            ),
            category_id=categories["Commodities"].id,
            published=True,
            published_at=now - timedelta(hours=96),
        ),
        Summary(
            title="Emerging Markets Attract Record Capital Inflows",
            content=(
                "Emerging market equities and bonds saw $18.5 billion in inflows last week, the largest "
                "weekly total in over a year. India and Mexico led gains as investors sought alternatives "
                "to Chinese exposure amid ongoing geopolitical tensions. The MSCI Emerging Markets Index "
                "rose 3.1%, outperforming developed markets. Currency strength in EM economies provided "
                "additional tailwinds. Central banks in Brazil and Indonesia began cutting rates, "
                "supporting local asset prices."
            ),
            category_id=categories.get("Global Markets", categories["Macro"]).id,
            published=True,
            published_at=now - timedelta(hours=120),
        ),
        ] if s.category_id is not None
    ]

    db.add_all(summaries)
    db.commit()
