# # Jobportal/jobs/admin.py

# from django.contrib import admin
# from .models import Job, SeekerProfile, Recommendation # Import SeekerProfile here

# # Register your models here.
# admin.site.register(Job)
# admin.site.register(SeekerProfile) # Register SeekerProfile
# admin.site.register(Recommendation)
# jobs/admin.py

from django.contrib import admin
from .models import (
    Job,
    SeekerProfile,
    Recommendation,
    JobApplication, # Make sure JobApplication is imported if you use it
    ServicePack,      # NEW
    UserSubscription,
    Company  # NEW
)


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ('name', 'company_industry', 'company_employees', 'company_website')
    search_fields = ('name', 'company_industry')
    list_filter = ('company_industry',)

# Registering existing models with custom Admin classes for better management
@admin.register(SeekerProfile)
class SeekerProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'mobile_number', 'full_name', 'is_fresher', 'current_city')
    search_fields = ('user__username', 'full_name', 'mobile_number')
    list_filter = ('is_fresher', 'current_city')
    # If you want to allow direct editing of user via profile admin
    # raw_id_fields = ('user',)

@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'category', 'locations', 'experience_years', 'salary_status', 'posted_at')
    list_filter = ('category', 'company', 'locations', 'experience_years')
    search_fields = ('title', 'company__name', 'locations', 'category')
 # Removed JSON fields from search_fields for simplicity, can add if needed.
    # If you had custom description/skills input, you might add formfield_overrides here.

@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ('job', 'seeker', 'applied_at')
    list_filter = ('applied_at',)
    search_fields = ('job__title', 'seeker__user__username')
    raw_id_fields = ('job', 'seeker') # Useful for many jobs/seekers

@admin.register(Recommendation)
class RecommendationAdmin(admin.ModelAdmin):
    list_display = ('job', 'seeker', 'recommended_at')
    list_filter = ('recommended_at',)
    search_fields = ('job__title', 'seeker__user__username')
    raw_id_fields = ('job', 'seeker')


# --- NEW ADMIN REGISTRATIONS FOR SERVICE PACKS AND SUBSCRIPTIONS ---

@admin.register(ServicePack)
class ServicePackAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'original_price', 'discount_percentage', 'duration_days', 'is_basic_plan_feature_summary', 'is_premium_plan_feature_summary')
    list_filter = ('name',)
    search_fields = ('name', 'description',)
    readonly_fields = ('original_price',) # original_price is calculated in save()

    # Helper methods for list_display to show features succinctly
    def is_basic_plan_feature_summary(self, obj):
        if obj.name == 'BASIC':
            features = []
            if obj.free_profile_competes_with_fewer: features.append('Fewer Comp.')
            if obj.rank_higher_search: features.append('Rank Higher')
            if obj.profile_performance_boost: features.append('3x Boost')
            if obj.highlighted_profile: features.append('Highlighted')
            if obj.sms_job_alerts: features.append('SMS Alerts')
            return ", ".join(features) if features else "No Basic Features"
        return "-"
    is_basic_plan_feature_summary.short_description = 'Basic Features'
    is_basic_plan_feature_summary.boolean = False # Not strictly boolean, so showing '-'

    def is_premium_plan_feature_summary(self, obj):
        if obj.name == 'PREMIUM':
            features = []
            if obj.priority_access_jobs: features.append('Prio Access')
            if obj.expand_job_search_company_websites: features.append('Company Sites')
            if obj.send_direct_message_recruiter: features.append('DM Recruiter')
            if obj.exclusive_access_confidential_jobs: features.append('Confid. Jobs')
            # Assuming guaranteed_jobs_interviews is generally False or an 'X' feature in your table,
            # so we typically wouldn't list it as a positive feature unless it's explicitly True.
            # if obj.guaranteed_jobs_interviews: features.append('Guaranteed Jobs')
            return ", ".join(features) if features else "No Premium Features"
        return "-"
    is_premium_plan_feature_summary.short_description = 'Premium Features'
    is_premium_plan_feature_summary.boolean = False # Not strictly boolean, so showing '-'


@admin.register(UserSubscription)
class UserSubscriptionAdmin(admin.ModelAdmin):
    list_display = ('user', 'service_pack', 'start_date', 'end_date', 'is_active', 'payment_status', 'transaction_id')
    list_filter = ('service_pack', 'payment_status', 'is_active')
    search_fields = ('user__username', 'transaction_id')
    readonly_fields = ('start_date', 'end_date', 'payment_gateway_response') # These fields are set by system
    raw_id_fields = ('user', 'service_pack',) # Useful for large numbers of users/packs