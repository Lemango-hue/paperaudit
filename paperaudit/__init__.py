"""paperaudit: review a scientific paper and trace every finding back to its evidence."""

from .model import Document, Sentence, Claim, Evidence, Verdict, AuditReport
from .pipeline import audit

__all__ = ["Document", "Sentence", "Claim", "Evidence", "Verdict", "AuditReport", "audit"]
__version__ = "0.1.0"
