"""Zero-trust security utilities for paper-only system (enhanced v177)."""
import hashlib
import hmac
import json
import re
from datetime import datetime
from typing import Any, Dict, List, Optional
import time

class RateLimiter:
    def __init__(self, capacity: int = 40, refill_rate: float = 0.9, burst: int = 15):
        self.capacity = capacity
        self.tokens = capacity
        self.refill_rate = refill_rate
        self.burst = burst
        self.last_refill = time.time()

    def allow(self) -> bool:
        now = time.time()
        self.tokens = min(self.capacity + self.burst, self.tokens + (now - self.last_refill) * self.refill_rate)
        self.last_refill = now
        if self.tokens >= 1:
            self.tokens -= 1
            return True
        return False

class CircuitBreaker:
    def __init__(self, failure_threshold: int = 5, recovery_timeout: float = 30.0):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.failures = 0
        self.last_failure = 0.0
        self.state = "closed"  # closed, open, half-open

    def allow(self) -> bool:
        now = time.time()
        if self.state == "open":
            if now - self.last_failure > self.recovery_timeout:
                self.state = "half-open"
                return True
            return False
        return True

    def record_success(self):
        self.failures = 0
        self.state = "closed"

    def record_failure(self):
        self.failures += 1
        self.last_failure = time.time()
        if self.failures >= self.failure_threshold:
            self.state = "open"

def redact_secrets(text: str) -> str:
    patterns = [
        r'(sk-[a-zA-Z0-9_-]{20,})',
        r'(xai-[a-zA-Z0-9_-]{20,})',
        r'(api[_-]?key[=:]\s*["\']?)([a-zA-Z0-9_-]{10,})',
        r'(secret[=:]\s*["\']?)([a-zA-Z0-9_-]{8,})',
        r'(private[_-]?key[=:]\s*["\']?)([a-zA-Z0-9_-]{20,})',
        r'(0x[a-fA-F0-9]{40,})',
        r'(mnemonic|seed phrase|recovery phrase)[=:]\s*[\w\s]{20,}',
        r'(token[=:]\s*["\']?)([a-zA-Z0-9_-]{15,})',
        r'(password[=:]\s*["\']?)([^"\'\s]{6,})',
        r'(bearer\s+)([a-zA-Z0-9_.-]{20,})',
        r'(eyJ[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+)',
        r'([a-fA-F0-9]{64,})',
        r'(ssh-rsa\s+[A-Za-z0-9+/=]+)',
        r'(AKIA[0-9A-Z]{16})',
        r'(aws_secret_access_key[=:]\s*["\']?)([a-zA-Z0-9/+=]{40,})',
        r'(-----BEGIN\s+(RSA|EC|OPENSSH)\s+PRIVATE\s+KEY-----)',
        r'(ghp_[a-zA-Z0-9]{36})',
        r'(AIza[0-9A-Za-z\-_]{35})',
        r'(sk_live_[a-zA-Z0-9]{24,})',
        r'(AC[a-z0-9]{32})',
        r'(discord[._-]?bot[._-]?token[=:]\s*["\']?)([a-zA-Z0-9._-]{20,})',
        r'(azure[_-]?key[=:]\s*["\']?)([a-zA-Z0-9_-]{20,})',
        r'(slack[_-]?token[=:]\s*["\']?)([a-zA-Z0-9-]{20,})',
        r'(telegram[_-]?bot[_-]?token[=:]\s*["\']?)([0-9]{8,}:[a-zA-Z0-9_-]{30,})',
        r'(AIzaSy[0-9A-Za-z\-_]{33})',
        r'(binance[_-]?api[_-]?key[=:]\s*["\']?)([a-zA-Z0-9]{20,})',
        r'(solana[_-]?key|private[_-]?key)[=:]\s*["\']?([1-9A-HJ-NP-Za-km-z]{32,})',
        r'(okx|bybit|kucoin|gate|bitget|kraken|huobi|coinbase|gemini)[_-]?api[=:]\s*["\']?([a-zA-Z0-9_-]{16,})',
        r'(wallet[_-]?seed|phrase|mnemonic)[=:]\s*[\w\s]{12,}',
        r'(ethereum[_-]?private)[=:]\s*["\']?([a-fA-F0-9]{64})',
        r'(metamask|ledger|trezor)[_-]?(seed|phrase|key)[=:]\s*[\w\s]{10,}',
        r'(session[_-]?token[=:]\s*["\']?)([a-zA-Z0-9_-]{20,})',
    ]
    result = text
    for pat in patterns:
        result = re.sub(pat, r'\1***REDACTED***', result, flags=re.IGNORECASE)
    return result

class AuditLog:
    def __init__(self, hmac_key: Optional[bytes] = None):
        self.entries: List[Dict[str, Any]] = []
        self.hmac_key = hmac_key or b"demo-research-key-v177-enhanced"
        self.sequence = 0
        self.rotation_counter = 0

    def log(self, event: Dict[str, Any]) -> str:
        self.sequence += 1
        entry = {
            "seq": self.sequence,
            "ts": datetime.utcnow().isoformat() + "Z",
            "event": event,
            "prev_hash": self._last_hash() or "genesis",
            "key_version": self.rotation_counter
        }
        payload = json.dumps(entry, sort_keys=True, default=str).encode()
        entry["hash"] = hashlib.sha256(payload).hexdigest()
        entry["hmac"] = hmac.new(self.hmac_key, payload, hashlib.sha256).hexdigest()
        self.entries.append(entry)
        if self.sequence % 100 == 0:
            self.rotation_counter += 1
        return entry["hash"]

    def _last_hash(self) -> Optional[str]:
        return self.entries[-1]["hash"] if self.entries else None

    def merkle_root(self) -> str:
        if not self.entries:
            return "empty"
        hashes = [e["hash"] for e in self.entries]
        while len(hashes) > 1:
            if len(hashes) % 2 == 1:
                hashes.append(hashes[-1])
            hashes = [hashlib.sha256((hashes[i] + hashes[i+1]).encode()).hexdigest()
                      for i in range(0, len(hashes), 2)]
        return hashes[0]

    def verify_integrity(self) -> bool:
        if not self.entries:
            return True
        for i, e in enumerate(self.entries):
            payload = json.dumps({k: e[k] for k in e if k not in ("hash", "hmac")}, sort_keys=True, default=str).encode()
            expected_hash = hashlib.sha256(payload).hexdigest()
            expected_hmac = hmac.new(self.hmac_key, payload, hashlib.sha256).hexdigest()
            if e.get("hash") != expected_hash or e.get("hmac") != expected_hmac:
                return False
            if i > 0 and e.get("prev_hash") != self.entries[i-1]["hash"]:
                return False
            if e.get("seq") != i + 1:
                return False
        return True

    def export(self) -> str:
        """Stub for secure export of audit trail (redacted)."""
        return json.dumps([{"seq": e["seq"], "ts": e["ts"], "hash": e["hash"]} for e in self.entries], indent=2)
