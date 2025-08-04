# jobs/models.py

from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
from django.conf import settings
from django.core.exceptions import ValidationError
from decimal import Decimal

# ✅ Step 1: Add the Company model at the top level
class Company(models.Model):
    name = models.CharField(max_length=255)
    company_about = models.TextField(blank=True)
    company_industry = models.CharField(max_length=100, blank=True)
    company_employees = models.CharField(max_length=50, blank=True)
    company_website = models.URLField(blank=True)

    def __str__(self):
        return self.name

# ✅ Step 2: SeekerProfile model
class SeekerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='seekerprofile')
    mobile_number = models.CharField(max_length=15, blank=True, null=True)
    full_name = models.CharField(max_length=255, blank=True, null=True)
    is_fresher = models.BooleanField(default=True)
    current_city = models.CharField(max_length=100, blank=True, null=True)
    total_experience_years = models.DecimalField(max_digits=4, decimal_places=1, blank=True, null=True)
    current_salary_lpa = models.DecimalField(max_digits=6, decimal_places=2, blank=True, null=True)
    resume = models.FileField(upload_to='resumes/', blank=True, null=True)

    def __str__(self):
        return self.user.username

# ✅ Step 3: Job model with FK to Company
# class Job(models.Model):
#     title = models.CharField(max_length=255)
#     company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='jobs')  # Fixed FK
#     CATEGORY_CHOICES = [
#         ("IT/Software", "IT/Software"),
#         ("Marketing Job", "Marketing Job"),
#         ("Sales Job", "Sales Job"),
#         ("HR Job", "HR Job"),
#         ("Testing & QA", "Testing & QA"),
#         ("Cloud & DevOps", "Cloud & DevOps"),
#         ("Sales Executive", "Sales Executive"),
#         ("Software Development", "Software Development"),
#     ]
#     experience_years = models.CharField(max_length=50)
#     salary_status = models.CharField(max_length=50, default="Not disclosed")
#     locations = models.CharField(max_length=255)
#     posted_at = models.DateTimeField(default=timezone.now)
#     apply_deadline = models.DateField(null=True, blank=True)
#     applicants = models.ManyToManyField(User, through='JobApplication', related_name='applied_jobs')

#     description_points_json = models.JSONField(default=list, blank=True)
#     key_skills_json = models.JSONField(default=list, blank=True)

#     recruiter_name = models.CharField(max_length=100, blank=True, null=True)
#     recruiter_title = models.CharField(max_length=100, blank=True, null=True)
#     recruiter_linkedin_text = models.TextField(blank=True, null=True)

#     interested_users = models.ManyToManyField(User, related_name='interested_companies', blank=True)

#     def apply(self, user, resume_file=None):
#         if self.applications.filter(seeker=user).exists():
#             raise ValidationError("You have already applied to this job.")
#         if self.apply_deadline and timezone.now().date() > self.apply_deadline:
#             raise ValidationError("The application deadline has passed.")
#         seeker_profile = getattr(user, 'seekerprofile', None)
#         if not seeker_profile:
#             raise ValidationError("Your seeker profile is incomplete.")
#         final_resume = resume_file or seeker_profile.resume
#         if not final_resume:
#             raise ValidationError("No resume found. Please upload a resume before applying.")
#         return JobApplication.objects.create(job=self, seeker=user, resume=final_resume)

#     def has_applied(self, user):
#         return self.applications.filter(seeker=user).exists()

#     def __str__(self):
#         return f"{self.title} at {self.company}"

#     def get_description_points(self):
#         return self.description_points_json

#     def get_key_skills(self):
#         return self.key_skills_json

#     class Meta:
#         ordering = ['-posted_at']
#         verbose_name = "Job Listing"
#         verbose_name_plural = "Job Listings"
class Job(models.Model):
    CATEGORY_CHOICES = [
        ("IT/Software", "IT/Software"),
        ("Marketing Job", "Marketing Job"),
        ("Sales Job", "Sales Job"),
        ("HR Job", "HR Job"),
        ("Testing & QA", "Testing & QA"),
        ("Cloud & DevOps", "Cloud & DevOps"),
        ("Sales Executive", "Sales Executive"),
        ("Software Development", "Software Development"),
    ]

    title = models.CharField(max_length=255)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='jobs')
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default="IT/Software")

    experience_years = models.CharField(max_length=50)
    salary_status = models.CharField(max_length=50, default="Not disclosed")
    locations = models.CharField(max_length=255)
    posted_at = models.DateTimeField(default=timezone.now)
    apply_deadline = models.DateField(null=True, blank=True)
    applicants = models.ManyToManyField(User, through='JobApplication', related_name='applied_jobs')

    description_points_json = models.JSONField(default=list, blank=True)
    key_skills_json = models.JSONField(default=list, blank=True)

    recruiter_name = models.CharField(max_length=100, blank=True, null=True)
    recruiter_title = models.CharField(max_length=100, blank=True, null=True)
    recruiter_linkedin_text = models.TextField(blank=True, null=True)

    interested_users = models.ManyToManyField(User, related_name='interested_companies', blank=True)

    def apply(self, user, resume_file=None):
        if self.applications.filter(seeker=user).exists():
            raise ValidationError("You have already applied to this job.")
        if self.apply_deadline and timezone.now().date() > self.apply_deadline:
            raise ValidationError("The application deadline has passed.")
        seeker_profile = getattr(user, 'seekerprofile', None)
        if not seeker_profile:
            raise ValidationError("Your seeker profile is incomplete.")
        final_resume = resume_file or seeker_profile.resume
        if not final_resume:
            raise ValidationError("No resume found. Please upload a resume before applying.")
        return JobApplication.objects.create(job=self, seeker=user, resume=final_resume)

    def has_applied(self, user):
        return self.applications.filter(seeker=user).exists()

    def __str__(self):
        return f"{self.title} at {self.company}"

    def get_description_points(self):
        return self.description_points_json

    def get_key_skills(self):
        return self.key_skills_json

    class Meta:
        ordering = ['-posted_at']
        verbose_name = "Job Listing"
        verbose_name_plural = "Job Listings"

# ✅ Step 4: JobApplication model
class JobApplication(models.Model):
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='applications')
    seeker = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applications')
    resume = models.FileField(upload_to='resumes/', null=True, blank=True)
    applied_at = models.DateTimeField(default=timezone.now)

    class Meta:
        unique_together = ('job', 'seeker')

    def __str__(self):
        return f"{self.seeker.username} applied to {self.job.title}"

# ✅ Step 5: Recommendation model
class Recommendation(models.Model):
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='recommendations')
    seeker = models.ForeignKey(SeekerProfile, on_delete=models.CASCADE, related_name='job_recommendations')
    recommended_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Recommended: {self.job.title} to {self.seeker.user.username}"

    class Meta:
        unique_together = ('job', 'seeker')
        ordering = ['-recommended_at']
        verbose_name = "Job Recommendation"
        verbose_name_plural = "Job Recommendations"

# ✅ Step 6: ServicePack model
class ServicePack(models.Model):
    PLAN_CHOICES = [
        ('BASIC', 'Basic Plan'),
        ('PREMIUM', 'Premium Plan'),
    ]
    name = models.CharField(max_length=50, choices=PLAN_CHOICES, unique=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    duration_days = models.IntegerField()
    discount_percentage = models.IntegerField(default=0)
    original_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    description = models.TextField(blank=True)

    # Features
    free_profile_competes_with_fewer = models.BooleanField(default=False)
    rank_higher_search = models.BooleanField(default=False)
    profile_performance_boost = models.BooleanField(default=False)
    highlighted_profile = models.BooleanField(default=False)
    priority_access_jobs = models.BooleanField(default=False)
    sms_job_alerts = models.BooleanField(default=False)
    expand_job_search_company_websites = models.BooleanField(default=False)
    send_direct_message_recruiter = models.BooleanField(default=False)
    exclusive_access_confidential_jobs = models.BooleanField(default=False)
    guaranteed_jobs_interviews = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        discount_decimal = Decimal(self.discount_percentage)
        if discount_decimal > 0:
            divisor = Decimal('1') - (discount_decimal / Decimal('100'))
            self.original_price = self.price if divisor <= 0 else self.price / divisor
        else:
            self.original_price = self.price
        super().save(*args, **kwargs)

    def __str__(self):
        return self.get_name_display()

# ✅ Step 7: UserSubscription model
class UserSubscription(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='subscriptions')
    service_pack = models.ForeignKey(ServicePack, on_delete=models.PROTECT)
    start_date = models.DateTimeField(auto_now_add=True)
    end_date = models.DateTimeField(blank=True, null=True)
    is_active = models.BooleanField(default=False)
    payment_status = models.CharField(max_length=20, default='PENDING', choices=[
        ('PENDING', 'Pending'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
        ('REFUNDED', 'Refunded'),
        ('CANCELLED', 'Cancelled'),
    ])
    transaction_id = models.CharField(max_length=100, blank=True, null=True, unique=True)
    payment_gateway_response = models.JSONField(blank=True, null=True)

    def save(self, *args, **kwargs):
        if not self.id and self.service_pack and not self.end_date:
            self.end_date = timezone.now() + timezone.timedelta(days=self.service_pack.duration_days)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user.username}'s {self.service_pack.name} Subscription"

    def is_expired(self):
        return self.end_date and timezone.now() > self.end_date

    def get_remaining_days(self):
        if self.is_active and not self.is_expired():
            return (self.end_date - timezone.now()).days
        return 0

    class Meta:
        ordering = ['-start_date']
        verbose_name_plural = "User Subscriptions"


