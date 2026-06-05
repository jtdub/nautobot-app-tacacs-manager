"""REST API tests for the TACACS Manager app."""

from nautobot.apps.testing import APIViewTestCases

from tacacs_manager.models import TacacsProfile


class TacacsProfileAPITest(APIViewTestCases.APIViewTestCase):
    """REST API tests for the TacacsProfile model."""

    model = TacacsProfile
    create_data = [
        {"name": "api-profile-1", "script": "permit"},
        {"name": "api-profile-2", "script": "deny"},
    ]
    bulk_update_data = {"description": "bulk-updated"}

    @classmethod
    def setUpTestData(cls):
        TacacsProfile.objects.create(name="seed-1", script="permit")
        TacacsProfile.objects.create(name="seed-2", script="permit")
        TacacsProfile.objects.create(name="seed-3", script="permit")
