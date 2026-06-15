TOOL_SCHEMAS = {
    "company_profile": {"required": ["ticker"]},
    "financial_data_api": {"required": ["ticker"]},
    "alpha_vantage_data": {"required": ["ticker"]},
    "sec_filing_search": {"required": ["ticker"]},
    "web_search": {"required": ["query"]},
    "news_sentiment": {"required": []},
    "earnings_transcript": {"required": ["ticker"]},
    "peer_comparison": {"required": ["ticker"]},
    "calculation_engine": {"required": ["calculation_type", "inputs"]},
    "fact_checker": {"required": ["claim"]},
    "report_generator": {"required": ["sections"]},
    "vector_db_search": {"required": ["query"]},
    "vector_db_store": {"required": ["text"]},
}

