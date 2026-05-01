from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from mainapp.models import (
    AdminProfile,
    CompanyEmailOTP,
    CompanyProfile,
    CompanyVerification,
    Complaint,
    Conversation,
    EmailOTP,
    EmployerProfile,
    JobApplication,
    JobSeekerProfile,
    Message,
    PostAJob,
    RaiseTicket,
    User,
)


class Command(BaseCommand):
    help = "Seed sample data for DashboardView so dashboardlist returns non-zero metrics."

    def handle(self, *args, **options):
        now = timezone.now()
        expires_at = now + timedelta(minutes=30)
        yesterday = now.date() - timedelta(days=1)
        next_week = now.date() + timedelta(days=7)

        with transaction.atomic():
            admin_user = self._upsert_user(
                email="seed.admin@example.com",
                username="seed_admin",
                user_type=User.UserType.ADMIN,
                first_name="Seed",
                last_name="Admin",
                now=now,
            )
            AdminProfile.objects.get_or_create(
                user=admin_user,
                defaults={"department": "Operations", "bio": "Seed admin profile"},
            )

            approved_employer = self._upsert_user(
                email="seed.employer.approved@example.com",
                username="seed_employer_approved",
                user_type=User.UserType.EMPLOYER,
                first_name="Approved",
                last_name="Employer",
                now=now,
            )
            approved_profile, _ = EmployerProfile.objects.get_or_create(
                user=approved_employer,
                defaults={"full_name": "Approved Employer", "employee_id": "EMP-SEED-APP-001"},
            )

            company_profile, _ = CompanyProfile.objects.get_or_create(
                company_name="Seed Approved Pvt Ltd",
                defaults={
                    "company_moto": "We build reliable software",
                    "contact_person": "Approved Employer",
                    "contact_number": "9876543210",
                    "company_email": "hr@seedapproved.example.com",
                    "website": "https://example.com",
                    "company_size": "51-200",
                    "address1": "MG Road, Bengaluru",
                    "about": "Seed company profile for dashboard data.",
                    "company_logo": "company_logos/seed_logo.png",
                    "created_by": approved_employer,
                },
            )
            if approved_profile.company_id != company_profile.id:
                approved_profile.company = company_profile
                approved_profile.save(update_fields=["company", "updated_at"])

            approved_verification, _ = CompanyVerification.objects.get_or_create(
                employer=approved_employer,
                defaults={
                    "legal_name": company_profile.company_name,
                    "registration_number": "REG-SEED-APPROVED-001",
                    "tax_id": "TAX-SEED-APPROVED-001",
                    "website_url": "https://example.com",
                    "official_email": "legal@seedapproved.example.com",
                    "phone_number": "9876543210",
                    "incorporation_certificate": "company_certificates/seed_approved_certificate.pdf",
                    "status": "approved",
                },
            )
            if approved_verification.status != "approved":
                approved_verification.status = "approved"
                approved_verification.legal_name = company_profile.company_name
                approved_verification.website_url = "https://example.com"
                approved_verification.official_email = "legal@seedapproved.example.com"
                approved_verification.phone_number = "9876543210"
                approved_verification.incorporation_certificate = (
                    "company_certificates/seed_approved_certificate.pdf"
                )
                approved_verification.save()

            rejected_employer = self._upsert_user(
                email="seed.employer.rejected@example.com",
                username="seed_employer_rejected",
                user_type=User.UserType.EMPLOYER,
                first_name="Rejected",
                last_name="Employer",
                now=now,
            )
            EmployerProfile.objects.get_or_create(
                user=rejected_employer,
                defaults={"full_name": "Rejected Employer", "employee_id": "EMP-SEED-REJ-001"},
            )
            rejected_verification, _ = CompanyVerification.objects.get_or_create(
                employer=rejected_employer,
                defaults={
                    "legal_name": "Seed Rejected LLP",
                    "registration_number": "REG-SEED-REJECTED-001",
                    "tax_id": "TAX-SEED-REJECTED-001",
                    "website_url": "https://example.org",
                    "official_email": "legal@seedrejected.example.org",
                    "phone_number": "9123456789",
                    "incorporation_certificate": "company_certificates/seed_rejected_certificate.pdf",
                    "status": "rejected",
                },
            )
            if rejected_verification.status != "rejected":
                rejected_verification.status = "rejected"
                rejected_verification.save()

            seeker_one = self._upsert_user(
                email="seed.jobseeker.one@example.com",
                username="seed_jobseeker_one",
                user_type=User.UserType.JOBSEEKER,
                first_name="Job",
                last_name="SeekerOne",
                now=now,
            )
            seeker_two = self._upsert_user(
                email="seed.jobseeker.two@example.com",
                username="seed_jobseeker_two",
                user_type=User.UserType.JOBSEEKER,
                first_name="Job",
                last_name="SeekerTwo",
                now=now,
            )
            seeker_three = self._upsert_user(
                email="seed.jobseeker.three@example.com",
                username="seed_jobseeker_three",
                user_type=User.UserType.JOBSEEKER,
                first_name="Job",
                last_name="SeekerThree",
                now=now,
            )

            JobSeekerProfile.objects.get_or_create(
                user=seeker_one,
                defaults={"full_name": "Seed Job Seeker One", "city": "Bengaluru"},
            )
            JobSeekerProfile.objects.get_or_create(
                user=seeker_two,
                defaults={"full_name": "Seed Job Seeker Two", "city": "Hyderabad"},
            )
            JobSeekerProfile.objects.get_or_create(
                user=seeker_three,
                defaults={"full_name": "Seed Job Seeker Three", "city": "Chennai"},
            )

            approved_job = self._upsert_job(
                employer=approved_employer,
                job_title="Seed Backend Developer",
                last_date_to_apply=next_week,
            )
            expired_job = self._upsert_job(
                employer=approved_employer,
                job_title="Seed Expired QA Engineer",
                last_date_to_apply=yesterday,
            )
            rejected_job = self._upsert_job(
                employer=rejected_employer,
                job_title="Seed Rejected Frontend Role",
                last_date_to_apply=next_week,
            )

            JobApplication.objects.get_or_create(
                user=seeker_one,
                job=approved_job,
                status=JobApplication.Status.SHORTLISTED,
                defaults={"cover_letter": "Sample shortlisted application"},
            )
            JobApplication.objects.get_or_create(
                user=seeker_two,
                job=approved_job,
                status=JobApplication.Status.INTERVIEW_CALLED,
                defaults={"cover_letter": "Sample interview application"},
            )
            JobApplication.objects.get_or_create(
                user=seeker_three,
                job=rejected_job,
                status=JobApplication.Status.REJECTED,
                defaults={"cover_letter": "Sample rejected application"},
            )
            JobApplication.objects.get_or_create(
                user=seeker_one,
                job=expired_job,
                status=JobApplication.Status.APPLIED,
                defaults={"cover_letter": "Sample applied application"},
            )

            conversation = Conversation.objects.filter(initiated_by=approved_employer).first()
            if conversation is None:
                conversation = Conversation.objects.create(initiated_by=approved_employer)
            conversation.participants.add(approved_employer, seeker_one)
            Message.objects.get_or_create(
                conversation=conversation,
                sender=approved_employer,
                receiver=seeker_one,
                content="Hello, this is a sample employer message.",
            )

            RaiseTicket.objects.get_or_create(
                email="seed.ticket@example.com",
                subject="Broken Job Alerts & Notifications",
                defaults={
                    "category": "Jobseeker",
                    "name": "Seed Ticket User",
                    "phone": "9988776655",
                    "message": "Sample support ticket for dashboard seed.",
                },
            )

            EmailOTP.objects.get_or_create(
                email=seeker_one.email,
                purpose="signup",
                defaults={
                    "user": seeker_one,
                    "otp": "123456",
                    "expires_at": expires_at,
                    "is_verified": False,
                },
            )
            CompanyEmailOTP.objects.get_or_create(
                email="company.seed@example.com",
                purpose="company_verification",
                defaults={
                    "company_name": "Seed Approved Pvt Ltd",
                    "otp": "654321",
                    "expires_at": expires_at,
                    "is_verified": False,
                },
            )

            Complaint.objects.get_or_create(
                user=seeker_one,
                reported_job=rejected_job,
                defaults={
                    "first_name": "Job",
                    "last_name": "SeekerOne",
                    "mobile": "9000000001",
                    "email": seeker_one.email,
                    "reason": "Suspicious listing",
                    "explanation": "Seed pending complaint for dashboard.",
                    "status": Complaint.Status.PENDING,
                },
            )
            Complaint.objects.get_or_create(
                user=seeker_two,
                reported_job=approved_job,
                defaults={
                    "first_name": "Job",
                    "last_name": "SeekerTwo",
                    "mobile": "9000000002",
                    "email": seeker_two.email,
                    "reason": "Potential mismatch",
                    "explanation": "Seed investigating complaint for dashboard.",
                    "status": Complaint.Status.INVESTIGATING,
                },
            )

        self.stdout.write(
            self.style.SUCCESS(
                "Seeded dashboard sample data. Call /dashboardlist/ to see non-zero metrics."
            )
        )

    @staticmethod
    def _upsert_user(email, username, user_type, first_name, last_name, now):
        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                "username": username,
                "user_type": user_type,
                "first_name": first_name,
                "last_name": last_name,
            },
        )
        user.username = username
        user.user_type = user_type
        user.first_name = first_name
        user.last_name = last_name
        user.date_joined = now
        user.last_seen = now
        if created:
            user.set_password("SeedPass@123")
        user.save()
        return user

    @staticmethod
    def _upsert_job(employer, job_title, last_date_to_apply):
        job, _ = PostAJob.objects.get_or_create(
            employer=employer,
            job_title=job_title,
            defaults={
                "industry_type": ["IT-Software"],
                "department": ["Engineering"],
                "work_type": PostAJob.WorkType.REMOTE,
                "shift": PostAJob.Shift.GENERAL,
                "work_duration": "Full-time",
                "salary": 800000,
                "experience": "2-5 years",
                "location": ["Bengaluru"],
                "openings": 2,
                "job_category": "Software Development",
                "education": ["B.Tech"],
                "key_skills": ["Python", "Django", "REST"],
                "job_highlights": ["Hybrid options", "Growth path"],
                "job_description": "Sample seeded job for dashboard metrics.",
                "responsibilities": ["Build APIs", "Write tests"],
                "last_date_to_apply": last_date_to_apply,
                "is_published": True,
            },
        )
        job.last_date_to_apply = last_date_to_apply
        job.is_published = True
        job.save()
        return job
