from datetime import timedelta

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from .models import (
    AdminProfile,
    CompanyEmailOTP,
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


class AdminDashboardApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.now = timezone.now()
        self.today = self.now.date()

        self.admin_user = self._create_user(
            email="admin@example.com",
            username="admin_user",
            user_type=User.UserType.ADMIN,
            date_joined=self.now,
            last_seen=self.now,
        )
        self.employer_verified = self._create_user(
            email="verified.employer@example.com",
            username="verified_employer",
            user_type=User.UserType.EMPLOYER,
            date_joined=self.now,
            last_seen=self.now,
        )
        self.employer_rejected = self._create_user(
            email="rejected.employer@example.com",
            username="rejected_employer",
            user_type=User.UserType.EMPLOYER,
            date_joined=self.now - timedelta(days=3),
            last_seen=self.now - timedelta(days=1),
        )
        self.seeker_one = self._create_user(
            email="seeker.one@example.com",
            username="seeker_one",
            user_type=User.UserType.JOBSEEKER,
            date_joined=self.now,
            last_seen=self.now,
        )
        self.seeker_two = self._create_user(
            email="seeker.two@example.com",
            username="seeker_two",
            user_type=User.UserType.JOBSEEKER,
            date_joined=self.now - timedelta(days=10),
            last_seen=self.now - timedelta(days=10),
        )
        self.seeker_three = self._create_user(
            email="seeker.three@example.com",
            username="seeker_three",
            user_type=User.UserType.JOBSEEKER,
            date_joined=self.now - timedelta(days=40),
            last_seen=self.now - timedelta(days=40),
        )

        AdminProfile.objects.create(user=self.admin_user, department="Ops")
        EmployerProfile.objects.create(
            user=self.employer_verified,
            full_name="Verified Employer",
            employee_id="EMP-001",
        )
        JobSeekerProfile.objects.create(user=self.seeker_one, full_name="Seeker One")

        self.company_verified = self._create_company_verification(
            employer=self.employer_verified,
            legal_name="Verified Corp Pvt Ltd",
            status="Verified",
        )
        self.company_reject = self._create_company_verification(
            employer=self.employer_rejected,
            legal_name="Rejected Corp Pvt Ltd",
            status="Reject",
        )

        self.job_verified = self._create_job(
            employer=self.employer_verified,
            job_title="Backend Developer",
            created_at=self.now,
            last_date_to_apply=self.today + timedelta(days=10),
        )
        self.job_rejected = self._create_job(
            employer=self.employer_rejected,
            job_title="Frontend Developer",
            created_at=self.now - timedelta(days=3),
            last_date_to_apply=self.today - timedelta(days=1),
        )

        self._create_application(
            user=self.seeker_one,
            job=self.job_verified,
            application_status=JobApplication.Status.SHORTLISTED,
            applied_date=self.now,
        )
        self._create_application(
            user=self.seeker_two,
            job=self.job_verified,
            application_status=JobApplication.Status.INTERVIEW_CALLED,
            applied_date=self.now - timedelta(days=1),
        )
        self._create_application(
            user=self.seeker_three,
            job=self.job_rejected,
            application_status=JobApplication.Status.REJECTED,
            applied_date=self.now - timedelta(days=20),
        )
        self._create_application(
            user=self.seeker_one,
            job=self.job_rejected,
            application_status=JobApplication.Status.APPLIED,
            applied_date=self.now - timedelta(days=40),
        )

        Complaint.objects.create(
            user=self.seeker_one,
            reported_job=self.job_verified,
            first_name="Seeker",
            last_name="One",
            mobile="9000000001",
            email=self.seeker_one.email,
            reason="Suspicious listing",
            explanation="Looks suspicious",
            status=Complaint.Status.PENDING,
        )
        Complaint.objects.create(
            user=self.seeker_two,
            reported_job=self.job_rejected,
            first_name="Seeker",
            last_name="Two",
            mobile="9000000002",
            email=self.seeker_two.email,
            reason="Fake company",
            explanation="Not enough details",
            status=Complaint.Status.INVESTIGATING,
        )

        conversation = Conversation.objects.create(initiated_by=self.employer_verified)
        conversation.participants.add(self.employer_verified, self.seeker_one)
        Message.objects.create(
            conversation=conversation,
            sender=self.employer_verified,
            receiver=self.seeker_one,
            content="Hello there",
        )

        RaiseTicket.objects.create(
            category="Employer",
            subject="Others",
            name="Support User",
            email="support@example.com",
            phone="9888877766",
            message="Need help",
        )

        expires_at = self.now + timedelta(minutes=20)
        EmailOTP.objects.create(
            email=self.seeker_one.email,
            user=self.seeker_one,
            otp="123456",
            purpose="signup",
            expires_at=expires_at,
        )
        CompanyEmailOTP.objects.create(
            company_name="Verified Corp Pvt Ltd",
            email="company@example.com",
            otp="654321",
            purpose="company_verification",
            expires_at=expires_at,
        )

    def _create_user(self, email, username, user_type, date_joined, last_seen):
        user = User.objects.create(
            email=email,
            username=username,
            user_type=user_type,
            password="Test@1234",
        )
        User.objects.filter(pk=user.pk).update(
            date_joined=date_joined,
            last_seen=last_seen,
        )
        user.refresh_from_db()
        return user

    def _create_company_verification(self, employer, legal_name, status):
        certificate = SimpleUploadedFile(
            name=f"{legal_name.replace(' ', '_').lower()}.pdf",
            content=b"sample-certificate",
            content_type="application/pdf",
        )
        return CompanyVerification.objects.create(
            employer=employer,
            legal_name=legal_name,
            registration_number=f"REG-{employer.id}",
            tax_id=f"TAX-{employer.id}",
            website_url="https://example.com",
            official_email=f"legal+{employer.id}@example.com",
            phone_number="9998887776",
            incorporation_certificate=certificate,
            status=status,
        )

    def _create_job(self, employer, job_title, created_at, last_date_to_apply):
        job = PostAJob.objects.create(
            employer=employer,
            job_title=job_title,
            industry_type=["IT-Software"],
            department=["Engineering"],
            work_type=PostAJob.WorkType.REMOTE,
            shift=PostAJob.Shift.GENERAL,
            work_duration="Full-time",
            salary=1200000,
            experience="2-4 years",
            location=["Bengaluru"],
            openings=2,
            job_category="Software Development",
            education=["B.Tech"],
            key_skills=["Python", "Django"],
            job_highlights=["Growth", "Flexible timing"],
            job_description="Build backend APIs.",
            responsibilities=["Develop APIs"],
            last_date_to_apply=last_date_to_apply,
            is_published=True,
        )
        PostAJob.objects.filter(pk=job.pk).update(created_at=created_at)
        job.refresh_from_db()
        return job

    def _create_application(self, user, job, application_status, applied_date):
        application = JobApplication.objects.create(
            user=user,
            job=job,
            status=application_status,
            cover_letter="Sample application",
        )
        JobApplication.objects.filter(pk=application.pk).update(applied_date=applied_date)
        return application

    def test_dashboard_view_returns_expected_counts(self):
        response = self.client.get("/dashboard/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()

        self.assertEqual(
            data["admin_activity_monitoring"]["new_user_registrations"],
            {"today": 3, "this_week": 4},
        )
        self.assertEqual(
            data["admin_activity_monitoring"]["job_posted"],
            {"today": 1, "this_week": 2},
        )
        self.assertEqual(
            data["admin_activity_monitoring"]["total_applications"],
            {"today": 1, "this_week": 2},
        )
        self.assertEqual(
            data["admin_activity_monitoring"]["active_employers"],
            {"today": 1, "this_week": 2},
        )

        self.assertEqual(
            data["platform_activity_overview"]["user_activity"],
            {"login_today": 3, "profile_update": 3, "suspicious_activity": 1},
        )
        self.assertEqual(
            data["platform_activity_overview"]["application_status"],
            {
                "total_application": 4,
                "shortlisted": 1,
                "interviews": 1,
                "rejections": 1,
            },
        )
        self.assertEqual(
            data["platform_activity_overview"]["employer_activity"],
            {"new_employers": 1, "job_postings": 2, "rejected_jobs": 1},
        )

        self.assertEqual(
            data["job_communication"]["job_tracking"],
            {"job_posted": 2, "job_approved": 1, "expired_jobs": 1},
        )
        self.assertEqual(
            data["job_communication"]["communication_logs"],
            {"messages_sent": 1, "support_tickets": 1, "emails_sent": 2},
        )
        self.assertEqual(
            data["job_communication"]["employer_activity"],
            {
                "applications_last_2_days": 2,
                "applications_last_week": 2,
                "applications_last_month": 3,
            },
        )

    def test_admin_company_list_view_returns_serializer_data(self):
        response = self.client.get("/company/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()

        self.assertEqual(len(data), 2)
        first = data[0]
        self.assertEqual(
            sorted(first.keys()),
            sorted(["id", "name", "user", "date", "certificate", "verification"]),
        )

        company_by_name = {item["name"]: item for item in data}
        verified_data = company_by_name["Verified Corp Pvt Ltd"]
        reject_data = company_by_name["Rejected Corp Pvt Ltd"]

        self.assertEqual(verified_data["user"], self.employer_verified.username)
        self.assertEqual(verified_data["verification"], "Verified")
        self.assertEqual(verified_data["certificate"], "Yes")
        self.assertEqual(
            verified_data["date"],
            self.company_verified.created_at.strftime("%d %B %Y"),
        )

        self.assertEqual(reject_data["user"], self.employer_rejected.username)
        self.assertEqual(reject_data["verification"], "Reject")
        self.assertEqual(reject_data["certificate"], "Yes")

    def test_update_company_status_view_updates_status(self):
        response = self.client.patch(
            f"/company/{self.company_reject.id}/status/",
            {"status": "Hold"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.company_reject.refresh_from_db()
        self.assertEqual(self.company_reject.status, "Hold")
        self.assertEqual(response.json()["message"], "Updated successfully")
        self.assertEqual(response.json()["previous"], "Reject")
        self.assertEqual(response.json()["verification"], "Hold")

    def test_update_company_status_rejects_extra_fields(self):
        response = self.client.patch(
            f"/company/{self.company_verified.id}/status/",
            {"status": "Verified", "legal_name": "Changed"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            response.json()["error"],
            "Only 'status' field is allowed",
        )

    def test_update_company_status_rejects_invalid_value(self):
        response = self.client.patch(
            f"/company/{self.company_verified.id}/status/",
            {"status": "Approved"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Invalid value", response.json()["error"])

    def test_update_company_status_returns_not_found_for_invalid_id(self):
        response = self.client.patch(
            "/company/999999/status/",
            {"status": "Hold"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.json()["error"], "Company not found")


class UserManagementApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.now = timezone.now()

        self.admin_user = self._create_user(
            email="admin.user@example.com",
            username="admin_user",
            user_type=User.UserType.ADMIN,
            account_status=User.AccountStatus.ACTIVE,
            joined_at=self.now,
        )
        self.employer_active = self._create_user(
            email="employer.active@example.com",
            username="employer_active",
            user_type=User.UserType.EMPLOYER,
            account_status=User.AccountStatus.ACTIVE,
            joined_at=self.now - timedelta(days=2),
        )
        self.employer_hold = self._create_user(
            email="employer.hold@example.com",
            username="employer_hold",
            user_type=User.UserType.EMPLOYER,
            account_status=User.AccountStatus.HOLD,
            joined_at=self.now - timedelta(days=1),
        )
        self.candidate_active = self._create_user(
            email="candidate.active@example.com",
            username="candidate_active",
            user_type=User.UserType.JOBSEEKER,
            account_status=User.AccountStatus.ACTIVE,
            joined_at=self.now,
        )
        self.candidate_deactivated = self._create_user(
            email="candidate.deactivated@example.com",
            username="candidate_deactivated",
            user_type=User.UserType.JOBSEEKER,
            account_status=User.AccountStatus.DEACTIVATED,
            joined_at=self.now - timedelta(days=3),
        )

        EmployerProfile.objects.create(
            user=self.employer_active,
            full_name="Active Employer",
            employee_id="EMP-ACT-001",
        )
        EmployerProfile.objects.create(
            user=self.employer_hold,
            full_name="Hold Employer",
            employee_id="EMP-HOLD-001",
        )
        JobSeekerProfile.objects.create(
            user=self.candidate_active,
            full_name="Active Candidate",
            city="Bengaluru",
        )
        JobSeekerProfile.objects.create(
            user=self.candidate_deactivated,
            full_name="Deactivated Candidate",
            city="Chennai",
        )

    def _create_user(self, email, username, user_type, account_status, joined_at):
        user = User.objects.create(
            email=email,
            username=username,
            user_type=user_type,
            status=account_status,
            password="Test@1234",
        )
        User.objects.filter(pk=user.pk).update(date_joined=joined_at)
        user.refresh_from_db()
        return user

    def test_user_list_view_returns_non_admin_users(self):
        response = self.client.get("/api/users/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        data = response.json()
        self.assertEqual(len(data), 4)

        # Confirm ordering by most recent join date (descending)
        self.assertEqual(data[0]["id"], self.candidate_active.id)
        self.assertEqual(data[1]["id"], self.employer_hold.id)
        self.assertEqual(data[2]["id"], self.employer_active.id)
        self.assertEqual(data[3]["id"], self.candidate_deactivated.id)

        user_by_id = {item["id"]: item for item in data}

        active_candidate_payload = user_by_id[self.candidate_active.id]
        self.assertEqual(active_candidate_payload["role"], "candidate")
        self.assertEqual(active_candidate_payload["status"], "Active")
        self.assertEqual(active_candidate_payload["profile"]["fullName"], "Active Candidate")
        self.assertEqual(
            active_candidate_payload["contact"]["email"],
            self.candidate_active.email,
        )
        self.assertEqual(
            active_candidate_payload["joinDate"],
            self.candidate_active.date_joined.strftime("%b %d, %Y"),
        )

        hold_employer_payload = user_by_id[self.employer_hold.id]
        self.assertEqual(hold_employer_payload["role"], "employer")
        self.assertEqual(hold_employer_payload["status"], "Hold")
        self.assertEqual(hold_employer_payload["profile"]["fullName"], "Hold Employer")

    def test_user_list_view_search_by_role_keywords(self):
        candidate_response = self.client.get("/api/users/?search=ca")
        self.assertEqual(candidate_response.status_code, status.HTTP_200_OK)
        candidate_data = candidate_response.json()
        self.assertEqual(len(candidate_data), 2)
        self.assertTrue(all(item["role"] == "candidate" for item in candidate_data))

        employer_response = self.client.get("/api/users/?search=emp")
        self.assertEqual(employer_response.status_code, status.HTTP_200_OK)
        employer_data = employer_response.json()
        self.assertEqual(len(employer_data), 2)
        self.assertTrue(all(item["role"] == "employer" for item in employer_data))

    def test_user_list_view_search_by_name_or_email(self):
        response = self.client.get("/api/users/?search=hold")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()

        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["id"], self.employer_hold.id)
        self.assertEqual(data[0]["profile"]["fullName"], "Hold Employer")

    def test_user_status_update_view_updates_status(self):
        response = self.client.patch(
            f"/api/users/{self.employer_active.id}/status/",
            {"status": "Hold"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.employer_active.refresh_from_db()
        self.assertEqual(self.employer_active.status, "Hold")
        self.assertEqual(
            response.json()["message"],
            "User status updated to 'Hold'",
        )
        self.assertEqual(response.json()["id"], self.employer_active.id)
        self.assertEqual(response.json()["status"], "Hold")

    def test_user_status_update_view_requires_status_field(self):
        response = self.client.patch(
            f"/api/users/{self.employer_active.id}/status/",
            {},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.json()["error"], "Status field is required")

    def test_user_status_update_view_rejects_invalid_status(self):
        response = self.client.patch(
            f"/api/users/{self.employer_active.id}/status/",
            {"status": "Blocked"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("status", response.json())
        self.assertTrue(
            "Invalid status" in response.json()["status"][0]
            or "not a valid choice" in response.json()["status"][0]
        )

    def test_user_status_update_view_returns_500_for_unknown_user(self):
        response = self.client.patch(
            "/api/users/999999/status/",
            {"status": "Hold"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        self.assertEqual(response.json()["error"], "Something went wrong")

    def test_user_stats_view_returns_expected_aggregates(self):
        response = self.client.get("/api/users/status/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()

        self.assertEqual(
            data,
            {
                "totalUsers": 5,
                "activeNow": 3,
                "candidates": 2,
                "employers": 2,
            },
        )
