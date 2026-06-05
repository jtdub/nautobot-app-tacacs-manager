"""FilterSet tests for the TACACS Manager app."""

from nautobot.apps.testing import FilterTestCases

from tacacs_manager.filters import TacacsProfileFilterSet
from tacacs_manager.models import TacacsProfile


class TacacsProfileFilterTest(FilterTestCases.FilterTestCase):
    """FilterSet tests for the TacacsProfile model."""

    queryset = TacacsProfile.objects.all()
    filterset = TacacsProfileFilterSet
    generic_filter_tests = [
        ["name"],
    ]

    @classmethod
    def setUpTestData(cls):
        TacacsProfile.objects.create(name="netadmin", script="permit", description="admin profile")
        TacacsProfile.objects.create(name="netoper", script="permit", description="operator profile")
        TacacsProfile.objects.create(name="readonly", script="deny", description="read only")

    def test_search(self):
        self.assertEqual(self.filterset({"q": "oper"}, self.queryset).qs.count(), 1)
        self.assertEqual(self.filterset({"q": "net"}, self.queryset).qs.count(), 2)
