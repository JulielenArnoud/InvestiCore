"""Temporary lockout after repeated failed login attempts."""

import math
import time
from collections.abc import Callable
from dataclasses import dataclass
from threading import Lock

MAX_FAILED_ATTEMPTS = 5
LOCKOUT_SECONDS = 1 * 60  # Tempo de bloqueio caso a senha seja errada 5 vezes seguidas.


@dataclass
class _AttemptState:
    failures: int = 0
    last_failure_at: float = 0.0
    locked_until: float = 0.0


class LoginRateLimiter:
    """Counts failed logins per (IP, e-mail) and blocks the pair for a while."""

    def __init__(
        self,
        max_failed_attempts: int = MAX_FAILED_ATTEMPTS,
        lockout_seconds: int = LOCKOUT_SECONDS,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._max_failed_attempts = max_failed_attempts
        self._lockout_seconds = lockout_seconds
        self._clock = clock
        self._states: dict[tuple[str, str], _AttemptState] = {}
        self._lock = Lock()

    @staticmethod
    def key_for(ip: str, email: str) -> tuple[str, str]:
        return ip, email.strip().lower()

    def retry_after(self, key: tuple[str, str]) -> int:
        """Seconds until the pair may try again (0 when it is not blocked)."""
        with self._lock:
            state = self._states.get(key)
            if state is None:
                return 0
            remaining = state.locked_until - self._clock()
            return math.ceil(remaining) if remaining > 0 else 0

    def register_failure(self, key: tuple[str, str]) -> None:
        with self._lock:
            now = self._clock()
            state = self._states.setdefault(key, _AttemptState())
            # Falhas antigas (fora da janela) não contam para o bloqueio.
            if now - state.last_failure_at > self._lockout_seconds:
                state.failures = 0
            state.failures += 1
            state.last_failure_at = now
            if state.failures >= self._max_failed_attempts:
                state.locked_until = now + self._lockout_seconds
                state.failures = 0

    def reset(self, key: tuple[str, str]) -> None:
        with self._lock:
            self._states.pop(key, None)


login_rate_limiter = LoginRateLimiter()


def get_login_rate_limiter() -> LoginRateLimiter:
    return login_rate_limiter
