# core/contracts.py

from dataclasses import dataclass, field
from typing import Optional, List, Dict


# =========================================================
# DETECTION
# =========================================================

@dataclass
class Detection:

    bbox: List[int]

    confidence: float

    class_id: int

    class_name: str


# =========================================================
# TRACK
# =========================================================

@dataclass
class Track:

    track_id: int

    bbox: List[int]

    confidence: float

    class_id: int

    last_seen_frame: int = 0

    recognized: bool = False

    identity: Optional[str] = None

    identity_confidence: float = 0.0

    spoof_detected: bool = False

    active: bool = True


# =========================================================
# FACE RESULT
# =========================================================

@dataclass
class FaceResult:

    detected: bool

    bbox: Optional[List[int]] = None

    embedding: Optional[object] = None

    confidence: float = 0.0


# =========================================================
# RECOGNITION RESULT
# =========================================================

@dataclass
class RecognitionResult:

    matched: bool

    employee_id: Optional[str] = None

    employee_name: Optional[str] = None

    confidence: float = 0.0


# =========================================================
# RULE VIOLATION
# =========================================================

@dataclass
class RuleViolation:

    rule_name: str

    severity: str

    message: str

    track_ids: List[int] = field(default_factory=list)


# =========================================================
# ALERT
# =========================================================

@dataclass
class Alert:

    alert_type: str

    severity: str

    message: str

    timestamp: str

    metadata: Dict = field(default_factory=dict)