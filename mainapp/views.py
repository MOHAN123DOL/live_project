from datetime import timedelta
from rest_framework.permissions import BasePermission
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count, Q
from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status
from .models import (
    AdminProfile,
    CompanyEmailOTP,
    Complaint,
    EmailOTP,
    EmployerProfile,
    JobApplication,
    JobSeekerProfile,
    Message,
    PostAJob,
    RaiseTicket,
    User,
    CompanyVerification
)
from . serializers import AdminCompanySerializer
from django.shortcuts import get_object_or_404
from .models import User
from .serializers import UserListSerializer, UserStatusUpdateSerializer



class IsAdminUserType(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and 
            request.user.user_type == 'admin'
        )



#activity monitor
'''

class DashboardView(APIView):
    #permission_classes = [IsAuthenticated, IsAdminUserType] enable in prod
    def get(self, request):
        today = timezone.now().date()
        week_start = today - timedelta(days=7)
        last_2_days = today - timedelta(days=2)
        last_month = today - timedelta(days=30)

        # ADMIN ACTIVITY
        new_users_today = User.objects.filter(date_joined__date=today).count()
        new_users_week = User.objects.filter(date_joined__date__gte=week_start).count()

        jobs_posted_today = PostAJob.objects.filter(created_at__date=today).count()
        jobs_posted_week = PostAJob.objects.filter(created_at__date__gte=week_start).count()

        applications_today = JobApplication.objects.filter(applied_date__date=today).count()
        applications_week = JobApplication.objects.filter(
            applied_date__date__gte=week_start
        ).count()

        active_employers_today = User.objects.filter(
            user_type="employer",
            last_seen__date=today,
        ).count()

        active_employers_week = User.objects.filter(
            user_type="employer",
            last_seen__date__gte=week_start,
        ).count()

        # PLATFORM ACTIVITY
        login_today = User.objects.filter(last_seen__date=today).count()
        profile_update = (
            JobSeekerProfile.objects.filter(updated_at__date=today).count()
            + EmployerProfile.objects.filter(updated_at__date=today).count()
            #+ AdminProfile.objects.filter(updated_at__date=today).count()
        )
        suspicious_activity = Complaint.objects.filter(
            status__in=[Complaint.Status.PENDING, Complaint.Status.INVESTIGATING]
        ).count()   # tonly invits

        total_application = JobApplication.objects.count()
        shortlisted = JobApplication.objects.filter(status="shortlisted").count()
        interviews = JobApplication.objects.filter(status="interview_called").count()
        rejections = JobApplication.objects.filter(status="rejected").count()

        new_employers = User.objects.filter(
            user_type="employer",
            date_joined__date=today,
        ).count()

        job_postings = PostAJob.objects.count()
        rejected_jobs = PostAJob.objects.filter(
            employer__company_verification__status__in=["Reject", "rejected"]
        ).count()

        # JOB COMMUNICATION
        job_posted = PostAJob.objects.count()
        job_approved = PostAJob.objects.filter(
            employer__company_verification__status__in=["Verified", "approved"]
        ).count()     
        expired_jobs = PostAJob.objects.filter(last_date_to_apply__lt=today).count()

        messages_sent = Message.objects.count()
        support_tickets = RaiseTicket.objects.count()
        emails_sent = EmailOTP.objects.count() + CompanyEmailOTP.objects.count() # to be confirmed

        # EMPLOYER TREND
        applications_last_2_days = JobApplication.objects.filter(
            applied_date__date__gte=last_2_days
        ).count()

        applications_last_week = applications_week

        applications_last_month = JobApplication.objects.filter(
            applied_date__date__gte=last_month
        ).count()

        return Response(
            {
                "admin_activity_monitoring": {
                    "new_user_registrations": {
                        "today": new_users_today,
                        "this_week": new_users_week,
                    },
                    "job_posted": {
                        "today": jobs_posted_today,
                        "this_week": jobs_posted_week,
                    },
                    "total_applications": {
                        "today": applications_today,
                        "this_week": applications_week,
                    },
                    "active_employers": {
                        "today": active_employers_today,
                        "this_week": active_employers_week,
                    },
                },
                "platform_activity_overview": {
                    "user_activity": {
                        "login_today": login_today,
                        "profile_update": profile_update,
                        "suspicious_activity": suspicious_activity,
                    },
                    "application_status": {
                        "total_application": total_application,
                        "shortlisted": shortlisted,
                        "interviews": interviews,
                        "rejections": rejections,
                    },
                    "employer_activity": {
                        "new_employers": new_employers,
                        "job_postings": job_postings,
                        "rejected_jobs": rejected_jobs,
                    },
                },
                "job_communication": {
                    "job_tracking": {
                        "job_posted": job_posted,
                        "job_approved": job_approved,
                        "expired_jobs": expired_jobs,
                    },
                    "communication_logs": {
                        "messages_sent": messages_sent,
                        "support_tickets": support_tickets,
                        "emails_sent": emails_sent,
                    },
                    "employer_activity": {
                        "applications_last_2_days": applications_last_2_days,
                        "applications_last_week": applications_last_week,
                        "applications_last_month": applications_last_month,
                    },
                },
            }
        )
'''

class DashboardView(APIView):

    def get(self, request):
        today = timezone.now().date()
        week_start = today - timedelta(days=7)
        last_2_days = today - timedelta(days=2)
        last_month = today - timedelta(days=30)

        
        user_stats = User.objects.aggregate(
            new_today=Count('id', filter=Q(date_joined__date=today)),
            new_week=Count('id', filter=Q(date_joined__date__gte=week_start)),

            active_today=Count('id', filter=Q(user_type="employer", last_seen__date=today)),
            active_week=Count('id', filter=Q(user_type="employer", last_seen__date__gte=week_start)),

            login_today=Count('id', filter=Q(last_seen__date=today)),

            new_employers=Count('id', filter=Q(user_type="employer", date_joined__date=today)),
        )

       
        job_stats = PostAJob.objects.aggregate(
            total=Count('id'),
            today=Count('id', filter=Q(created_at__date=today)),
            week=Count('id', filter=Q(created_at__date__gte=week_start)),

            rejected=Count('id', filter=Q(employer__company_verification__status="Reject")),
            approved=Count('id', filter=Q(employer__company_verification__status="Verified")),

            expired=Count('id', filter=Q(last_date_to_apply__lt=today)),
        )

        
        app_stats = JobApplication.objects.aggregate(
            total=Count('id'),
            today=Count('id', filter=Q(applied_date__date=today)),
            week=Count('id', filter=Q(applied_date__date__gte=week_start)),

            last_2_days=Count('id', filter=Q(applied_date__date__gte=last_2_days)),
            last_month=Count('id', filter=Q(applied_date__date__gte=last_month)),

            shortlisted=Count('id', filter=Q(status="shortlisted")),
            interviews=Count('id', filter=Q(status="interview_called")),
            rejected=Count('id', filter=Q(status="rejected")),
        )

        
        profile_update = (
            JobSeekerProfile.objects.filter(updated_at__date=today).count()
            + EmployerProfile.objects.filter(updated_at__date=today).count()
            + AdminProfile.objects.filter(updated_at__date=today).count()
        )

        suspicious_activity = Complaint.objects.filter(
    status=Complaint.Status.INVESTIGATING
).count()

        messages_sent = Message.objects.count()
        support_tickets = RaiseTicket.objects.count()
        emails_sent = EmailOTP.objects.count() + CompanyEmailOTP.objects.count()

        
        return Response({
            "admin_activity_monitoring": {
                "new_user_registrations": {
                    "today": user_stats["new_today"],
                    "this_week": user_stats["new_week"],
                },
                "job_posted": {
                    "today": job_stats["today"],
                    "this_week": job_stats["week"],
                },
                "total_applications": {
                    "today": app_stats["today"],
                    "this_week": app_stats["week"],
                },
                "active_employers": {
                    "today": user_stats["active_today"],
                    "this_week": user_stats["active_week"],
                },
            },
            "platform_activity_overview": {
                "user_activity": {
                    "login_today": user_stats["login_today"],
                    "profile_update": profile_update,
                    "suspicious_activity": suspicious_activity,
                },
                "application_status": {
                    "total_application": app_stats["total"],
                    "shortlisted": app_stats["shortlisted"],
                    "interviews": app_stats["interviews"],
                    "rejections": app_stats["rejected"],
                },
                "employer_activity": {
                    "new_employers": user_stats["new_employers"],
                    "job_postings": job_stats["total"],
                    "rejected_jobs": job_stats["rejected"],
                },
            },
            "job_communication": {
                "job_tracking": {
                    "job_posted": job_stats["total"],
                    "job_approved": job_stats["approved"],
                    "expired_jobs": job_stats["expired"],
                },
                "communication_logs": {
                    "messages_sent": messages_sent,
                    "support_tickets": support_tickets,
                    "emails_sent": emails_sent,
                },
                "employer_activity": {
                    "applications_last_2_days": app_stats["last_2_days"],
                    "applications_last_week": app_stats["week"],
                    "applications_last_month": app_stats["last_month"],
                },
            },
        })


class AdminCompanyListView(APIView):
    #permission_classes = [IsAuthenticated, IsAdminUserType] enable in prod
    def get(self, request):
        queryset = CompanyVerification.objects.select_related('employer')
        serializer = AdminCompanySerializer(queryset, many=True)
        return Response(serializer.data)
    

class UpdateCompanyStatusView(APIView):

    STATUS_TRANSITIONS = {
        "Pending": ["Verified", "Reject", "Hold"],
        "Hold": ["Verified", "Reject","Pending"],
        "Reject": ["Pending","Hold","Verified"],
        "Verified": ["Reject", "Hold","Pending"]
    }

    def patch(self, request, pk):
        try:
            obj = CompanyVerification.objects.get(id=pk)
        except CompanyVerification.DoesNotExist:
            return Response(
                {"error": "Company not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        # 🔹 Only status allowed
        if set(request.data.keys()) != {"status"}:
            return Response(
                {"error": "Only 'status' field is allowed"},
                status=status.HTTP_400_BAD_REQUEST
            )

        new_status = request.data.get("status")

        valid_values = [choice[0] for choice in CompanyVerification.STATUS_CHOICES]

        # 🔹 Validate value
        if new_status not in valid_values:
            return Response(
                {"error": f"Invalid value. Allowed: {valid_values}"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 🔥 Transition check
        allowed = self.STATUS_TRANSITIONS.get(obj.status, [])

        if new_status not in allowed:
            return Response(
                {
                    "error": f"Cannot change from {obj.status} to {new_status}",
                    "allowed": allowed
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        previous = obj.status
        obj.status = new_status
        obj.save()

        return Response({
            "message": "Updated successfully",
            "previous": previous,
            "current": obj.status
        })



#user management 


class UserListView(APIView):

    def get(self, request):
        search = request.query_params.get('search', '').strip().lower()

        # 🔹 Base queryset
        users = User.objects.exclude(
            user_type=User.UserType.ADMIN
        ).select_related(
            'jobseeker_profile',
            'employer_profile'
        ).order_by('-date_joined')

        if search:
        
            users_name = users.filter(
                Q(jobseeker_profile__full_name__icontains=search) |
                Q(employer_profile__full_name__icontains=search)
            )

            if users_name.exists():
                users = users_name

            else:
               
                users_email = users.filter(email__icontains=search)

                if users_email.exists():
                    users = users_email

                else:
                    
                    if search in ["candidate", "jobseeker"]:
                        users = users.filter(user_type=User.UserType.JOBSEEKER)

                    elif search == "employer":
                        users = users.filter(user_type=User.UserType.EMPLOYER)

                    else:
                        users = users.none()  # nothing found

        
        serializer = UserListSerializer(users, many=True)

        return Response(serializer.data, status=status.HTTP_200_OK)
    

class UserStatusUpdateView(APIView):

    #permission_classes = [IsAuthenticated, IsAdminUserType]

    def patch(self, request, pk):
        try:
            user = get_object_or_404(User, pk=pk)

            
            if 'status' not in request.data:
                return Response(
                    {"error": "Status field is required"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            serializer = UserStatusUpdateSerializer(
                user, data=request.data, partial=True
            )
          #two option only show
            if serializer.is_valid():
                serializer.save()

                return Response(
                    {
                        "message": f"User status updated to '{serializer.validated_data.get('status')}'",
                        "id": user.id,
                        "status": serializer.validated_data.get('status')
                    },
                    status=status.HTTP_200_OK
                )

            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response(
                {
                    "error": "Something went wrong",
                    "details": str(e)
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        


class UserStatsView(APIView):
    
    #permission_classes = [IsAuthenticated, IsAdminUserType]

    def get(self, request):
        all_users = User.objects.all()

        stats = all_users.aggregate(
                totalUsers=Count('id'),
                activeNow=Count('id', filter=Q(status=User.AccountStatus.ACTIVE)),
                candidates=Count('id', filter=Q(user_type=User.UserType.JOBSEEKER)),
                employers=Count('id', filter=Q(user_type=User.UserType.EMPLOYER)),
            )
        return Response(stats, status=status.HTTP_200_OK)