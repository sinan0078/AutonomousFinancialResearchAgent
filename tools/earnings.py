from tools.financial_api import fmp_financial_data


def earnings_transcript(args):
    if not args.get("year") or not args.get("quarter"):
        return {"ok": False, "error": "Specify a transcript period such as Q1 2025."}
    return fmp_financial_data({**args, "endpoint": "earning-call-transcript"})
