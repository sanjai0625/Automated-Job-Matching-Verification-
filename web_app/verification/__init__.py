from abc import ABC, abstractmethod


class VerificationAdapter(ABC):
    """Abstract adapter interface to integrate with external verification providers.

    Implementations MUST NOT request or persist Aadhaar numbers directly — they
    should call authorized provider APIs and return a safe boolean result (match/no-match)
    and minimal metadata for logging.
    """

    @abstractmethod
    def verify_aadhaar_phone_match(self, user_identifier: str, phone_number: str) -> dict:
        """Check if the given phone_number matches the phone linked to the user's Aadhaar record.

        Args:
          user_identifier: a local stable identifier (email or user id) used only to correlate the operation in logs.
          phone_number: the phone number to check.

        Returns:
          dict with keys: { 'match': bool, 'provider': str, 'details': str }
        """
        raise NotImplementedError()


class MockAadhaarAdapter(VerificationAdapter):
    """Mock adapter for local/dev/testing only.

    This simulates calling an authorized verification channel: it will return match=True
    if the phone number ends with the digits '000' (deterministic stub), else False.
    """

    def verify_aadhaar_phone_match(self, user_identifier: str, phone_number: str) -> dict:
        # NOTE: This is a test mock — in production integrate with an authorized channel
        cleaned = (phone_number or '').strip()
        match = cleaned.endswith('000')
        return {
            'match': match,
            'provider': 'mock-aadhaar',
            'details': f"Mock check {'matched' if match else 'did not match'} for {cleaned}"
        }
