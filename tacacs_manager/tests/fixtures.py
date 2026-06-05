"""Shared test fixtures for the TACACS Manager app."""

from django.contrib.contenttypes.models import ContentType

from nautobot.dcim.models import Device, DeviceType, Manufacturer
from nautobot.extras.models import Role, Secret, SecretsGroup, Status
from nautobot.ipam.models import IPAddress, Namespace, Prefix

from tacacs_manager.models import (
    TacacsClient,
    TacacsGroup,
    TacacsProfile,
    TacacsServer,
    TacacsUser,
)


def make_status(model, name="Active"):
    status, _ = Status.objects.get_or_create(name=name)
    status.content_types.add(ContentType.objects.get_for_model(model))
    return status


def make_server(name="tac1", **kwargs):
    sg, _ = SecretsGroup.objects.get_or_create(name=f"{name}-ssh")
    defaults = {
        "hostname": "10.0.0.5",
        "secrets_group": sg,
        "status": make_status(TacacsServer),
    }
    defaults.update(kwargs)
    return TacacsServer.objects.create(name=name, **defaults)


def make_profile(name="netadmin"):
    return TacacsProfile.objects.create(name=name, script="if (service == shell) {\n    permit\n}")


def make_group(name="admin", parent=None):
    return TacacsGroup.objects.create(name=name, parent=parent)


def make_user(username="cisco", groups=()):
    user = TacacsUser.objects.create(username=username)
    if groups:
        user.groups.set(groups)
    return user


def make_device(name="rtr1", ip="10.1.1.1/32"):
    """Create a minimal dcim.Device with a primary IPv4."""
    loc_status = make_status(Device)
    mfg, _ = Manufacturer.objects.get_or_create(name="Acme")
    dtype, _ = DeviceType.objects.get_or_create(manufacturer=mfg, model="Model-X")
    role, _ = Role.objects.get_or_create(name="router")
    role.content_types.add(ContentType.objects.get_for_model(Device))

    from nautobot.dcim.models import Location, LocationType

    lt, _ = LocationType.objects.get_or_create(name="Site")
    lt.content_types.add(ContentType.objects.get_for_model(Device))
    location, _ = Location.objects.get_or_create(
        name="HQ", location_type=lt, defaults={"status": make_status(Location)}
    )

    device = Device.objects.create(
        name=name, device_type=dtype, role=role, location=location, status=loc_status
    )

    namespace, _ = Namespace.objects.get_or_create(name="Global")
    Prefix.objects.get_or_create(
        prefix="10.1.1.0/24", namespace=namespace, defaults={"status": make_status(Prefix)}
    )
    addr = IPAddress.objects.create(address=ip, namespace=namespace, status=make_status(IPAddress))
    device.primary_ip4 = addr
    device.save()
    return device


def make_client(server=None, device=None, key="s3cr3t"):
    server = server or make_server()
    device = device or make_device()
    secret = Secret.objects.create(
        name=f"{device.name}-key",
        provider="environment-variable",
        parameters={"variable": "TACACS_KEY"},
    )
    return TacacsClient.objects.create(device=device, server=server, key_secret=secret)
