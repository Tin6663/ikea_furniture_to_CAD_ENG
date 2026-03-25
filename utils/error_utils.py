"""
Error handling tool module
"""

import logging
import traceback
from typing import Optional

logger = logging.getLogger(__name__)


class PipelineError(Exception):
    """Pipeline business exception base class"""
    def __init__(self, message: str, stage: str = "", suggestion: str = ""):
        super().__init__(message)
        self.stage = stage
        self.suggestion = suggestion


class InputError(PipelineError):
    """User input exception：Required parameters are missing or illegal."""
    pass


class PartMatchError(PipelineError):
    """Parts match abnormally：No matching IKEA parts"""
    pass


class ValidationError(PipelineError):
    """Project verification exception：The plan does not pass the verification"""
    pass


class CADGenerationError(PipelineError):
    """CADgenerate exception"""
    pass


def format_error_for_user(e: Exception) -> str:
    """
    Convert exceptions into user-friendly prompt text
    """
    if isinstance(e, InputError):
        return f"⚠️ **Input parameter problem**\n\n{str(e)}\n\nPlease revise and resubmit。"
    elif isinstance(e, PartMatchError):
        return f"🔍 **Part matching failed**\n\n{str(e)}"
    elif isinstance(e, ValidationError):
        return f"❌ **Project verification failed**\n\n{str(e)}"
    elif isinstance(e, CADGenerationError):
        return f"⚙️ **CADBuild failed**\n\n{str(e)}\n\nPlease check the input parameters and try again。"
    elif isinstance(e, ValueError):
        return f"⚠️ **Parameter problem**\n\n{str(e)}"
    elif isinstance(e, RuntimeError):
        return f"⚙️ **System error**\n\n{str(e)}"
    else:
        logger.error(f"Unexpected exception: {traceback.format_exc()}")
        return f"❌ **An unexpected error occurred in the system**\n\n{str(e)}\n\nPlease contact your system administrator。"
