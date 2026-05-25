from django.contrib.auth import authenticate
from rest_framework import serializers

from .models import Membership, Organization, User


class OrganizationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = ("id", "name", "slug")


class MembershipSerializer(serializers.ModelSerializer):
    organization = OrganizationSerializer(read_only=True)

    class Meta:
        model = Membership
        fields = ("id", "organization", "role")


class UserSerializer(serializers.ModelSerializer):
    memberships = MembershipSerializer(many=True, read_only=True)
    active_organization = OrganizationSerializer(read_only=True)

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "active_organization",
            "memberships",
        )


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)
    organization_id = serializers.IntegerField(required=False, allow_null=True)

    def validate(self, attrs):
        user = authenticate(
            username=attrs["username"], password=attrs["password"]
        )
        if not user:
            raise serializers.ValidationError("Invalid credentials.")
        attrs["user"] = user
        org_id = attrs.get("organization_id")
        if org_id:
            if not user.memberships.filter(organization_id=org_id).exists():
                raise serializers.ValidationError(
                    "You are not a member of that organization."
                )
            attrs["organization_id"] = org_id
        elif user.memberships.count() == 1:
            attrs["organization_id"] = user.memberships.first().organization_id
        return attrs


class SetActiveOrgSerializer(serializers.Serializer):
    organization_id = serializers.IntegerField()
