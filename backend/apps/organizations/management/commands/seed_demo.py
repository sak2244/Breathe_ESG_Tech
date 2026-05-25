import os
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from apps.ingestion.models import IngestionBatch, SourceType
from apps.ingestion.services.pipeline import run_ingestion_pipeline
from apps.organizations.models import Membership, MembershipRole, Organization

User = get_user_model()
SAMPLE_DIR = Path(__file__).resolve().parents[4] / "sample_data"


def _ensure_user(username, email, password, org, role, is_superuser=False):
    user, created = User.objects.get_or_create(
        username=username,
        defaults={
            "email": email,
            "is_staff": True,
            "is_superuser": is_superuser,
        },
    )
    if created:
        user.set_password(password)
        user.save()
    else:
        user.set_password(password)
        user.save(update_fields=["password"])
    user.active_organization = org
    user.save(update_fields=["active_organization"])
    Membership.objects.get_or_create(
        user=user,
        organization=org,
        defaults={"role": role},
    )
    return user


class Command(BaseCommand):
    help = "Seed demo organizations, users, and optionally ingest sample CSVs."

    def add_arguments(self, parser):
        parser.add_argument(
            "--ingest-samples",
            action="store_true",
            help="Run ingestion pipeline on bundled sample CSV files.",
        )

    def handle(self, *args, **options):
        password = os.environ.get("SEED_DEMO_PASSWORD", "").strip()
        if not password:
            raise CommandError(
                "Set SEED_DEMO_PASSWORD in backend/.env before running seed_demo. "
                "Do not commit real passwords to the repository."
            )

        acme, _ = Organization.objects.get_or_create(
            slug="acme-corp",
            defaults={"name": "ACME Corporation"},
        )
        globex, _ = Organization.objects.get_or_create(
            slug="globex-ind",
            defaults={"name": "Globex Industries"},
        )

        acme_analyst = _ensure_user(
            "analyst", "analyst@acme.example", password, acme, MembershipRole.ANALYST
        )
        _ensure_user(
            "admin", "admin@acme.example", password, acme, MembershipRole.ADMIN, True
        )
        globex_analyst = _ensure_user(
            "globex_analyst",
            "analyst@globex.example",
            password,
            globex,
            MembershipRole.ANALYST,
        )

        self.stdout.write(self.style.SUCCESS(
            "Demo tenants ready (usernames: analyst, admin, globex_analyst). "
            "Password is SEED_DEMO_PASSWORD from your .env — not printed here."
        ))

        if not options["ingest_samples"]:
            return

        acme_samples = [
            ("sap_procurement_messy.csv", SourceType.SAP_PROCUREMENT),
            ("sap_procurement_german_headers.csv", SourceType.SAP_PROCUREMENT),
            ("utility_green_button_style.csv", SourceType.UTILITY_ELECTRICITY),
            ("concur_travel_export.csv", SourceType.TRAVEL_EXPENSE),
        ]
        for filename, source_type in acme_samples:
            self._ingest_file(acme, acme_analyst, filename, source_type)

        globex_samples = [
            ("sap_procurement_messy.csv", SourceType.SAP_PROCUREMENT),
        ]
        for filename, source_type in globex_samples:
            self._ingest_file(globex, globex_analyst, filename, source_type)

    def _ingest_file(self, org, user, filename, source_type):
        path = SAMPLE_DIR / filename
        if not path.exists():
            self.stdout.write(self.style.WARNING(f"Missing {path}, skipping."))
            return
        batch = IngestionBatch.objects.create(
            organization=org,
            source_type=source_type,
            file_name=filename,
            uploaded_by=user,
        )
        run_ingestion_pipeline(batch, path.read_bytes(), user)
        self.stdout.write(self.style.SUCCESS(
            f"[{org.slug}] {filename}: {batch.row_count} rows "
            f"({batch.suspicious_count} suspicious, {batch.failed_count} failed)"
        ))
