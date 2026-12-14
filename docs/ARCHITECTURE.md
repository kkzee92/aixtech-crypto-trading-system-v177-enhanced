# Architecture Overview - v177 Enhanced

## High-Level Design
Modular, paper-only cryptocurrency trading information system emphasizing:

1. **Data Layer**: Synthetic OHLCV generation (default) or future real market data via CCXT (public endpoints). Asset-class aware volatility and characteristics. Slightly refined realism.
2. **Strategy Layer**: Multi-factor adaptive signal generation with per-asset-class weighting, multi-window regime detection with adaptive thresholds, and extensive technical indicators (including refined TSI, Coppock Curve proxy, **OBV proxy**, **Williams %R**, volume confirmation, entropy anomaly, multi-horizon elements).
3. **Security Layer**: Zero-trust utilities - secret redaction (further expanded for exchanges, clouds, wallets, tokens), HMAC-signed Merkle audit logs with integrity verification, sequence checks, and export stub, rate limiting, circuit breakers, input validation (OHLC sanity), encryption stubs, basic secret scanner, key rotation stubs.
4. **CLI / Orchestration**: Simple command-line interface for demo runs, integrating all layers with audit trails.

## Asset Classes Supported
- major, mid_alt, small_alt, large_alt, defi, stable, high_vol, perp, yield, options_proxy, meme, layer1, layer2

## Security Principles
- No live order execution or withdrawal scopes
- Secrets only via environment (never hardcoded)
- Comprehensive redaction of API keys, tokens, private keys, addresses, JWTs, cloud credentials, Discord bots, Azure, Telegram, GCP, Solana, additional exchanges, wallets, hardware seed references, etc.
- Audit every significant action with chain of hashes, HMACs, and sequence integrity
- Circuit breakers and rate limits to prevent abuse in research settings
- Synthetic data for safe CI and agent development (inspired by AI coding-agent harness patterns from zeekiankok92)

## Extensibility
- Add new indicators in strategies.py
- Plug in real data collectors
- Expand anomaly detection and regime models
- Integrate notifications or backtesting frameworks

## References
Builds upon prior versions (v176 and earlier) and modular patterns from AI agent harness examples.
