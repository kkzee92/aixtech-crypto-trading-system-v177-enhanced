# AIxTech Crypto Trading System v177-Enhanced

> Enhanced paper-only automated cryptocurrency trading information system with advanced multi-factor adaptive strategies per asset class (incl. refined TSI & Coppock proxies, **OBV proxy**, **Williams %R**, enhanced volume confirmation, multi-horizon elements, improved entropy anomaly), advanced anomaly detection, and strengthened zero-trust cyber and data security architecture. Research and educational purposes only. Builds on v176 and prior + agent harness patterns from zeekiankok92.

**Disclaimer:** No live order execution, no withdrawal permissions, no financial advice. Cryptocurrency trading involves substantial risk of loss. This is a paper-only information and signal system.

## Overview
Further enhancements over v176:

- Refined asset-class strategies with improved adaptive weighting based on regime and volume confirmation
- Added OBV proxy and Williams %R for momentum/volume confluence alongside enhanced TSI/Coppock
- Stronger volume confirmation in scoring and anomaly gates
- Enhanced multi-horizon elements and regime detection
- Advanced risk gates with expanded anomaly vetoes (OBV divergence-like, Williams extremes, entropy, TSI/Coppock)
- Strengthened zero-trust security: further expanded secret redaction (additional wallet, exchange, cloud, and token patterns), improved HMAC-signed Merkle audit logs with export stub and sequence integrity, basic circuit breaker
- Support for asset classes: major, mid_alt, small_alt, large_alt, defi, stable, high_vol, perp, yield, options_proxy, meme, layer1, layer2
- Synthetic data mode by default for CI and safe development

## Quick Start
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
PYTHONPATH=src python -m crypto_trading demo
PYTHONPATH=src python -m crypto_trading demo --asset-class defi
PYTHONPATH=src python -m crypto_trading demo --asset-class perp
PYTHONPATH=src python -m crypto_trading demo --asset-class layer2
PYTHONPATH=src python -m crypto_trading demo --asset-class meme
```

## Architecture
See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Strategies
See [docs/trading-strategies.md](docs/trading-strategies.md).

## Security
See [SECURITY.md](SECURITY.md).

## Licence
MIT
