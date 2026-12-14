"""CLI for demo runs (v177)."""
import argparse
from .data import generate_synthetic_data
from .strategies import generate_signals
from .security import AuditLog, redact_secrets, CircuitBreaker

def main():
    parser = argparse.ArgumentParser(description="AIxTech Crypto Trading Info System v177")
    parser.add_argument("command", choices=["demo"])
    parser.add_argument("--asset-class", default="major")
    args = parser.parse_args()
    audit = AuditLog()
    cb = CircuitBreaker()
    if args.command == "demo":
        if not cb.allow():
            print("Circuit breaker open - skipping")
            return
        df = generate_synthetic_data(asset_class=args.asset_class)
        signals = generate_signals(df, args.asset_class)
        print(f"Generated {len(signals)} signals for {args.asset_class}")
        if signals:
            print(redact_secrets(str(signals[-1])))
        audit.log({"action": "demo_run", "asset_class": args.asset_class, "signals": len(signals), "version": "177-enhanced"})
        print(f"Audit Merkle root: {audit.merkle_root()}")
        print(f"Integrity verified: {audit.verify_integrity()}")
        print(f"Audit export stub available (length: {len(audit.export())})")

if __name__ == "__main__":
    main()
