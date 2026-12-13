# Submission review

**Provisional verdict: suitable for an offline demonstration after tests pass.** No assignment rubric was supplied. This is a prototype review, not a grade.

## Findings and changes

- A form-only search could attach a different issuer's 10-K. Local files now require an exact issuer prefix and matching requested form. Use TICKER_year_10Q.docx or TICKER_10K.docx. Identity still depends on trustworthy file naming.
- Previously a question could become its own news sentiment evidence. The plan now reports missing news coverage. The standalone web search remains a placeholder.
- The old comparison used fixed peers. The planner now gathers each named issuer separately. Compare fiscal dates and currencies manually.
- Profile requests formerly duplicated the financial call. The second request now seeks annual income statements. Alpha Vantage covers profiles only. Rate limits and mismatched records cannot supply evidence.
- The offline summary previously echoed the prompt. It now quotes selected evidence and abstains without sources. Number validation cannot establish factual entailment.

## Release checks

1. Run the full suite with dashboard dependencies installed. Confirm the BITW dashboard shows the 10-Q and download the Markdown report.
2. Run an offline MSFT query. Expect insufficient evidence and no unrelated 10-K.
3. With authorized credentials, compare two profiles and annual records against provider originals. Check the Alpha Vantage fallback with FMP unset and verify a transcript against the requested period.
4. Review the AI assistance disclosure and map the demonstration to the actual marking rubric.

## Remaining limitations

Local DOCX ingestion reads paragraphs only and clips long filings. It does not retrieve live EDGAR records or parse tables. Memory uses lexical overlap and prior reports are excluded from factual evidence. Generic uppercase words can still be mistaken for tickers. No independent claim verification, comprehensive retry policy, or valuation model is implemented. Review model text and source dates before relying on the report.
